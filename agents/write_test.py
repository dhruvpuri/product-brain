# What it does: produces one runnable browser test for a feature. The program fetches the feature's facts from
# the brain and gives them to a model session (capped at the stated dollar budget), which writes and dry-runs a check with "try". The program then
# wraps the final snippet into generated_tests/test_<feature>.py (a unittest with a header listing each asserted
# fact) and runs that file once.
# Reads: agents/test_author.md, "python -m brain context", the running app. Writes: the generated test file and
# work/runs/test_author/<feature>.json (result, output tokens and cost against the stated budget).
# Usage: python -m agents.write_test "<feature name>" [--budget N]
import argparse
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path
from typing import Any

from agents import run_agent
from agents.budget import over_budget

ROOT = Path(__file__).resolve().parent.parent
PROMPT = ROOT / "agents" / "test_author.md"
TESTS_DIR = ROOT / "generated_tests"
RUNS = ROOT / "work" / "runs" / "test_author"
PREFIXES = ["python -m brain try", "python -m brain search"]
SESSION_SECONDS = 600
RUN_SECONDS = 300
OUTPUT_TOKEN_BUDGET = 12000  # stated budget for one test: output tokens ...
COST_BUDGET_USD = 0.15  # ... and reported cost
REPLY = re.compile(r"FACTS:\s*([\d,\s]+)\n```(?:python)?\n(.*?)\n```", re.S)

HEADER = '# Generated browser test for the feature "@FEATURE@".\n# It asserts these facts from the product brain (id, statement, evidence):\n@FACTS@\n' \
         "# Needs the app in sources/live-app.json to be running. Run it with: python generated_tests/@FILE@\n"
BODY = '''import json
import re
import sys
import time
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from brain import live_child  # noqa: E402

APP = json.loads((ROOT / "sources" / "live-app.json").read_text())


class @CLASS@(unittest.TestCase):
    def test_@SLUG@(self) -> None:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                page = browser.new_page()
                api = pw.request.new_context(base_url=APP["base_url"], extra_http_headers=dict(Authorization="token " + APP["token"]))
                live_child.login(page, APP)
                base_url = APP["base_url"]
                org = live_child.make_org(api)
                repo = live_child.make_repo(api, org)
                observe = lambda name, value: None
@SNIPPET@
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
'''


def slug(feature: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", feature.lower()).strip("_")


def parse_reply(text: str) -> tuple[list[int], str]:
    """The fact ids and the snippet from the session's final reply."""
    match = REPLY.search(text)
    if not match:
        raise ValueError("the reply is not a FACTS line followed by a python block")
    return [int(n) for n in re.findall(r"\d+", match[1])], match[2]


def wrap_test(feature: str, snippet: str, asserted: list[dict[str, Any]]) -> str:
    """The text of a standalone unittest file around the snippet."""
    name = slug(feature)
    facts = "\n".join(f"#   fact {f['id']}: {f['statement']} (evidence: {f['locator']})".replace("\n", " ") for f in asserted)
    header = HEADER.replace("@FEATURE@", feature).replace("@FACTS@", facts).replace("@FILE@", f"test_{name}.py")
    body = BODY.replace("@CLASS@", "Test" + name.title().replace("_", "")).replace("@SLUG@", name)
    return header + "\n" + body.replace("@SNIPPET@", textwrap.indent(snippet, " " * 16))


def fetch_context(feature: str, budget: int) -> list[dict[str, Any]]:
    done = subprocess.run([sys.executable, "-m", "brain", "context", feature, "--budget", str(budget)], capture_output=True,
                          text=True, encoding="utf-8", cwd=ROOT, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"brain context failed: {done.stdout}{done.stderr}")
    return [f for f in json.loads(done.stdout)["facts"] if f["predicate"] == "says"]  # statements only, no link facts


def write_test(feature: str, budget: int) -> dict[str, Any]:
    context = fetch_context(feature, budget)
    message = f"Feature: {feature}\nFacts (your only product knowledge):\n{json.dumps(context, indent=1)}"
    log = run_agent.session(PROMPT.read_text(encoding="utf-8"), message, PREFIXES, SESSION_SECONDS, COST_BUDGET_USD)
    usage = log.get("usage") or {}
    record: dict[str, Any] = {"feature": feature, "facts_given": [f["id"] for f in context], "turns": log["turns"],
                              "output_tokens": usage.get("output_tokens"), "cost_usd": log["cost_usd"], "seconds": log["seconds"],
                              "budget": {"output_tokens": OUTPUT_TOKEN_BUDGET, "cost_usd": COST_BUDGET_USD}}
    record["over_budget"] = over_budget(record, OUTPUT_TOKEN_BUDGET, COST_BUDGET_USD)
    try:
        ids, snippet = parse_reply(log["final_text"])
    except ValueError as err:  # e.g. the spending cap stopped the session before it finished
        return {**record, "passed": False, "file": None, "error": str(err), "final_text": log["final_text"][-500:]}
    by_id = {f["id"]: f for f in context}
    unknown = [i for i in ids if i not in by_id]
    if unknown:
        raise ValueError(f"the test asserts facts that were not given: {unknown}")
    path = TESTS_DIR / f"test_{slug(feature)}.py"
    TESTS_DIR.mkdir(exist_ok=True)
    path.write_text(wrap_test(feature, snippet, [by_id[i] for i in ids]), encoding="utf-8")
    done = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, encoding="utf-8", cwd=ROOT,
                          timeout=RUN_SECONDS, check=False)
    record.update(file=path.relative_to(ROOT).as_posix(), facts_asserted=ids, passed=done.returncode == 0, output=(done.stdout + done.stderr)[-1500:])
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("feature")
    parser.add_argument("--budget", type=int, default=3000, help="token budget of the facts fetched (link facts are then dropped)")
    args = parser.parse_args()
    record = write_test(args.feature, args.budget)
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"{slug(args.feature)}.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"{record['file']}: {'PASS' if record['passed'] else 'FAIL'} {record.get('error', '')}, output tokens {record['output_tokens']}, "
          f"cost {record['cost_usd']}, over budget: {record['over_budget']}")


if __name__ == "__main__":
    main()

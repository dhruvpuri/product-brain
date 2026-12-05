# What it does: gives each bug report to a model session (same allowed commands as the answerer) and records a
# verdict: duplicate, regression or expected. Works on a private copy of a notebook snapshot.
# Reads: the bugs file (number, title, body; nothing else), the snapshot, agents/triager.md.
# Writes: work/runs/<name>/brain.db (the copy) and work/runs/<name>/<number>.json (verdict, duplicate_of, the
# accepted answer, route, token breakdown, cost, over_budget). Reports that already have a file are skipped.
# The verdict is read from the answer text, which must start "duplicate of #N:", "regression:" or "expected:".
# Usage: python -m agents.triage --bugs FILE --name NAME --db-from SNAPSHOT
import argparse
import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

from agents import ask, run_agent
from agents.budget import over_budget

ROOT = Path(__file__).resolve().parent.parent
TRIAGER = ROOT / "agents" / "triager.md"
RUNS = ROOT / "work" / "runs"
OUTPUT_TOKEN_BUDGET = 15000  # stated budget for one report
COST_BUDGET_USD = 0.15
BODY_CHARS = 6000
VERDICT = re.compile(r"^(?:duplicate of #(\d+):|(regression):|(expected):)")


def parse_verdict(answer_text: str) -> tuple[str | None, int | None]:
    """(verdict, duplicate_of) from the answer text's exact prefix; (None, None) when there is no prefix."""
    match = VERDICT.match(answer_text.strip())
    if not match:
        return None, None
    if match[1]:
        return "duplicate", int(match[1])
    return (match[2] or match[3]), None


def check_duplicate(number: int, verdict: str | None, duplicate_of: int | None) -> tuple[str | None, int | None, str | None]:
    """A duplicate must name an earlier (smaller) report; otherwise there is no verdict. Returns the note too."""
    if verdict == "duplicate" and (duplicate_of or 0) >= number:
        return None, None, f"refused: #{duplicate_of} is not an earlier report than #{number}"
    return verdict, duplicate_of, None


def report_message(bug: dict[str, Any]) -> str:
    return f"Bug report #{bug['number']}: {bug['title']}\n\n{(bug.get('body') or '')[:BODY_CHARS]}"


def triage_one(bug: dict[str, Any]) -> dict[str, Any]:
    message = report_message(bug)
    log = run_agent.session(TRIAGER.read_text(encoding="utf-8"), message, ask.PREFIXES, ask.TIMEOUT_SECONDS, COST_BUDGET_USD)
    summary = ask.summarize(message, log)
    del summary["question"]
    answer = summary["answer"]
    verdict, duplicate_of = parse_verdict(str(answer.get("answer", ""))) if answer else (None, None)
    verdict, duplicate_of, note = check_duplicate(bug["number"], verdict, duplicate_of)
    return {"number": bug["number"], "verdict": verdict, "duplicate_of": duplicate_of, "note": note, **summary,
            "over_budget": over_budget(summary, OUTPUT_TOKEN_BUDGET, COST_BUDGET_USD),
            "budget": {"output_tokens": OUTPUT_TOKEN_BUDGET, "cost_usd": COST_BUDGET_USD}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--bugs", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--db-from", type=Path, required=True)
    args = parser.parse_args()
    folder = RUNS / args.name
    folder.mkdir(parents=True, exist_ok=True)
    copy = folder / "brain.db"
    if not copy.exists():
        shutil.copyfile(args.db_from, copy)
    os.environ["BRAIN_DB"] = str(copy)
    os.environ.pop("BRAIN_OFF", None)
    for bug in json.loads(args.bugs.read_text(encoding="utf-8")):
        path = folder / f"{bug['number']}.json"
        if path.exists():
            continue
        run = triage_one(bug)
        path.write_text(json.dumps(run, indent=2), encoding="utf-8")
        print(f"#{bug['number']}: {run['verdict']} {run['duplicate_of'] or ''}, {run['turns']} turns, out {run['output_tokens']}, "
              f"${run['cost_usd']}, over budget: {run['over_budget']}", flush=True)


if __name__ == "__main__":
    main()

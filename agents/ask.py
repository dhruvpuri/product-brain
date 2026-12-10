# What it does: asks one question to a model session that may only use the brain's commands and the source
# checkout, and records what happened. "python -m agents.ask "<question>"" prints the path of the run file.
# Reads: agents/answerer.md, the question. Writes: runs/ask-<time>.json (question, accepted answer, route,
# turns, tokens, seconds). A session that never gets an answer accepted is recorded as run_status "failed".
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

from agents import run_agent
from brain import answer_text

ROOT = Path(__file__).resolve().parent.parent
ANSWERER = ROOT / "agents" / "answerer.md"
RUNS = ROOT / "runs"
TIMEOUT_SECONDS = 600
PREFIXES = ["python -m brain", "codegraph node", "codegraph callers", "codegraph query", "git -C sources/gitea grep",
            "git -C sources/gitea show", "git -C sources/gitea diff", "git -C sources/gitea log"]
# The answer key must stay out of reach. "eval/" rather than "eval", which would also match page.evaluate in a snippet.
FORBIDDEN = ("eval/", "eval\\", "--no-index")
SHORT = 200
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\s*\1\b", re.S)


def payload_from_command(command: str) -> dict[str, Any] | None:
    """What the session fed to "python -m brain answer" as a heredoc, read the way the command reads it."""
    heredoc = HEREDOC.search(command)
    try:
        return answer_text.parse(heredoc[2]) if heredoc else None
    except ValueError:
        return None


def last_accepted_answer(commands: list[dict[str, Any]]) -> dict[str, Any] | None:
    accepted = None
    for step in commands:
        if "python -m brain answer" in step["command"] and '"accepted": true' in step["output"]:
            accepted = payload_from_command(step["command"]) or accepted
    return accepted


def answer_checks(commands: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """What "python -m brain answer" said to each submission: accepted or not, the reasons and the notes."""
    checks = []
    for step in commands:
        if "python -m brain answer" in step["command"]:
            try:
                said = json.loads(step["output"])
            except ValueError:
                said = {}
            checks.append({"accepted": said.get("accepted"), "reasons": said.get("reasons", []), "notes": said.get("notes", [])})
    return checks


def summarize(question: str, log: dict[str, Any]) -> dict[str, Any]:
    answer = last_accepted_answer(log["commands"])
    usage = log.get("usage") or {}
    return {"question": question, "run_status": "ok" if answer else "failed", "answer": answer,
            "timed_out": log["timed_out"], "answer_checks": answer_checks(log["commands"]),
            "route": [{"command": " ".join(s["command"].split())[:SHORT], "failed": s["error"],
                       "forbidden": any(word in s["command"] for word in FORBIDDEN)} for s in log["commands"]],
            "turns": log["turns"], "input_tokens": usage.get("input_tokens"), "output_tokens": usage.get("output_tokens"),
            "cache_read_tokens": usage.get("cache_read_input_tokens"), "cache_write_tokens": usage.get("cache_creation_input_tokens"),
            "cost_usd": log["cost_usd"], "seconds": log["seconds"]}


def ask(question: str) -> dict[str, Any]:
    log = run_agent.session(ANSWERER.read_text(encoding="utf-8"), question, PREFIXES, TIMEOUT_SECONDS)
    return summarize(question, log)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit('usage: python -m agents.ask "<question>"')
    RUNS.mkdir(exist_ok=True)
    path = RUNS / f"ask-{time.strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps(ask(sys.argv[1]), indent=2))
    print(path)


if __name__ == "__main__":
    main()

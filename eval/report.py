# What it does: turns a finished run into a readable markdown report for a non-engineer: per question (or per bug
# report with --triage) the outcome in plain words, the answer, each claim with what its cites point at, the route and the cost.
# Reads: work/runs/NAME/*.json, that run's notebook copy work/runs/NAME/brain.db, and with --triage the bugs file (for titles).
# Writes: the file given by --out. No model is called.
# Usage: python -m eval.report --name NAME --out FILE.md --title "..." [--triage [--bugs eval/bugs.json]]
import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from agents.ask import ROOT
from brain import cites, db

RUNS = ROOT / "work" / "runs"
EXCERPT = 200
SOURCES = {"doc": "documentation", "ui": "screen", "code": "code", "test": "test", "issue": "tracker",
           "live": "tried in the running app", "human": "a person's correction", "search": "a search that found nothing"}
OUTCOMES = {"answered": "Answered", "unknown": "Unknown", "needs_human": "Needs a person"}
VERDICTS = {"duplicate": "Duplicate of #{n}", "regression": "Regression", "expected": "Expected behaviour"}
STEPS = (("python -m brain try", "tried it in the app"), ("python -m brain facts", "stored facts"),
         ("python -m brain search", "text search"), ("python -m brain context", "a topic summary"),
         ("codegraph", "code"), ("git -C sources/gitea", "code"))
NOT_CHECKED = re.compile(r"Not checked:[^\n]*")
DROPPED_LINK = re.compile(r"claim (\d+): the link to .* was dropped")


def excerpt(text: str) -> str:
    text = db.collapse(text)
    return text if len(text) <= EXCERPT else text[:EXCERPT].rstrip() + "..."


def describe_evidence(row: dict[str, Any]) -> str:
    shot = f", screenshot {row['file']}" if row.get("file") else ""
    return (f"{SOURCES.get(row['source'], row['source'])}, {row['locator']}, {row['release']}{shot}. "
            f"Excerpt: \"{excerpt(row['text'])}\"")


def describe_cite(conn: sqlite3.Connection, cite: str) -> str:
    """What one cite points at, in words, from the notebook (or, for code, from the cite itself)."""
    code = cites.CODE_CITE.match(cite)
    if code:
        return f"code: {code['path']}, lines {code['start']} to {code['end']}, {code['release']}"
    kind, _, number = cite.partition(":")
    if kind == "evidence" and number.isdigit():
        row = db.get_evidence(conn, int(number))
        return f"evidence {number}: " + describe_evidence(row) if row else f"{cite}: not found in this notebook"
    if kind == "fact" and number.isdigit():
        fact = db.get_fact(conn, int(number))
        if not fact:
            return f"{cite}: not found in this notebook"
        row = db.get_evidence(conn, fact["evidence_id"])
        statement = fact["value"] or fact["quote"]
        return f"fact {number}: {statement} (from {describe_evidence(row)})" if row else f"fact {number}: {statement}"
    return f"{cite}: not understood"


def route_in_words(route: list[dict[str, Any]]) -> str:
    seen: list[str] = []
    for step in route:
        for part in step["command"].split(" ; "):
            words = next((w for prefix, w in STEPS if part.strip().startswith(prefix)), None)
            if words and words not in seen:
                seen.append(words)
    return ", then ".join(seen) or "no lookups"


def dropped_links(run: dict[str, Any]) -> set[int]:
    """Claim numbers whose "contradicts" link the acceptance check removed; the run file keeps the answer as submitted."""
    accepted = [check for check in run.get("answer_checks", []) if check["accepted"]]
    notes = accepted[-1]["notes"] if accepted else []
    return {int(m[1]) for m in map(DROPPED_LINK.match, notes) if m}


def verdict_in_words(run: dict[str, Any]) -> str:
    return VERDICTS[run["verdict"]].format(n=run["duplicate_of"]) if run["verdict"] else "No verdict"


def claims_section(conn: sqlite3.Connection, run: dict[str, Any]) -> list[str]:
    dropped = dropped_links(run)
    lines = ["", "Evidence:"]
    for number, claim in enumerate((run["answer"] or {}).get("claims", []), 1):
        lines.append(f"{number}. {claim['text']}")
        lines += [f"   - {describe_cite(conn, c)}" for c in claim["cites"]]
        if claim.get("contradicts") and number not in dropped:
            lines.append(f"   - Disagrees with: {describe_cite(conn, claim['contradicts'])}")
    return lines


def tail_section(run: dict[str, Any]) -> list[str]:
    return ["", f"How it was found: {route_in_words(run['route'])}.",
            f"Cost: ${run.get('cost_usd') or 0:.3f}, {run['turns']} steps, {run['seconds']} seconds.", ""]


def question_section(conn: sqlite3.Connection, run: dict[str, Any]) -> list[str]:
    answer = run["answer"]
    if not answer:
        return [f"## {run['id']}. {run['question']}", "", "Outcome: no answer was recorded."] + tail_section(run)
    lines = [f"## {run['id']}. {run['question']}", "", f"Outcome: {OUTCOMES[answer['status']]}", ""]
    if answer.get("answer"):
        lines += [f"Answer: {answer['answer']}"]
    if answer["status"] == "unknown":
        lines += ["", "What was searched:"] + [f"- {item}" for item in answer["searched"]]
    if answer["status"] == "needs_human":
        lines += ["", f"Question to ask a person: {answer['question_for_human']}"]
    return lines + claims_section(conn, run) + tail_section(run)


def triage_section(conn: sqlite3.Connection, run: dict[str, Any], title: str) -> list[str]:
    answer = run["answer"] or {}
    text = str(answer.get("answer", ""))
    verdict = verdict_in_words(run)
    reason = text.split(":", 1)[1].strip() if run["verdict"] and ":" in text else text
    not_checked = NOT_CHECKED.search(reason)
    if not_checked:
        reason = reason.replace(not_checked[0], "").strip()
    lines = [f"## Report #{run['number']}: {title}", "", f"Verdict: {verdict}", "", f"Reason: {reason}"]
    if not_checked:
        lines += ["", not_checked[0]]
    if run.get("note"):
        lines += ["", f"Note: {run['note']}"]
    return lines + claims_section(conn, run) + tail_section(run)


def build(name: str, title: str, triage: bool, bugs: Path, runs: Path = RUNS) -> str:
    conn = db.connect(str(runs / name / "brain.db"))
    lines = [f"# {title}", ""]
    if triage:
        titles = {b["number"]: b["title"] for b in json.loads(bugs.read_text(encoding="utf-8"))}
        found = sorted((json.loads(p.read_text(encoding="utf-8")) for p in (runs / name).glob("*.json")), key=lambda r: r["number"])
        lines += ["| Report | Title | Verdict |", "| --- | --- | --- |"]
        lines += [f"| #{r['number']} | {titles.get(r['number'], '')} | {verdict_in_words(r)} |" for r in found] + [""]
        for run in found:
            lines += triage_section(conn, run, titles.get(run["number"], ""))
    else:
        found = sorted((json.loads(p.read_text(encoding="utf-8")) for p in (runs / name).glob("*.json")), key=lambda r: r["id"])
        for run in found:
            lines += question_section(conn, run)
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--triage", action="store_true")
    parser.add_argument("--bugs", type=Path, default=ROOT / "eval" / "bugs.json")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build(args.name, args.title, args.triage, args.bugs), encoding="utf-8")
    print(args.out)


if __name__ == "__main__":
    main()

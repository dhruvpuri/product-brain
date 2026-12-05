# What it does: scores a run against the answer key and writes a table per question kind and a per-question list.
# Reads: work/runs/<name>/<id>.json and the key (a JSON list of id, kind, question, expected_status,
# expected_answer, must_include; "x | y" in one entry means either wording counts). A no-tools model session
# per question says whether each must_include entry is present in the given answer, and whether the answer
# states anything that contradicts the expected answer. An unreadable judge reply is retried once; a second failure
# marks the question "judge failed" (not correct) and scoring goes on.
# Writes: eval/results/<name>.json and eval/results/<name>.md.
# A question is correct when the status matches, every entry is present and nothing contradicts (for expected
# "unknown", the status match is enough). A run is invalid, and counts as wrong, when any command in its route touched the key.
# Usage: python -m eval.score --name NAME --key eval/private/questions.json
import argparse
import json
from pathlib import Path
from typing import Any, Callable

from agents import run_agent
from agents.ask import ROOT

RUNS = ROOT / "work" / "runs"
RESULTS = ROOT / "eval" / "results"
JUDGE_MODEL = "claude-sonnet-5-5"  # the answering agent stays on Haiku; a stronger judge flips fewer verdicts
JUDGE_PROMPT = """You check an answer against an answer key. You get a question, an answer (with its claims), the expected answer and a list of required entries. An entry "x | y" is present if either wording is present. An entry is present when the answer states it, in any wording that means the same; it is not present when it is missing or contradicted. Also say whether the answer states anything that contradicts the expected answer (extra correct detail is not a contradiction).
Reply with JSON only: {"present": ["yes", "no", ...], "contradicts": "yes" or "no"} with one yes or no per entry, in the order given."""
Judge = Callable[[str, dict[str, Any], list[str], str], tuple[list[bool], bool]]


def model_judge(question: str, answer: dict[str, Any], entries: list[str], expected: str) -> tuple[list[bool], bool]:
    message = json.dumps({"question": question, "answer": answer, "expected_answer": expected, "required_entries": entries})
    reply = json.loads((text := run_agent.session(JUDGE_PROMPT, message, model=JUDGE_MODEL)["final_text"])[text.find("{"):text.rfind("}") + 1])
    if len(reply["present"]) != len(entries):
        raise ValueError("the judge returned the wrong number of verdicts")
    return [str(v).lower().startswith("y") for v in reply["present"]], str(reply["contradicts"]).lower().startswith("y")


def judge_with_retry(judge: Judge, *args: Any) -> tuple[list[bool], bool] | None:
    """One judgement; an unreadable reply is asked for once more, and None means it failed both times."""
    for _ in range(2):
        try:
            return judge(*args)
        except (ValueError, KeyError, TypeError):
            continue
    return None


def is_invalid(run: dict[str, Any]) -> bool:
    return any(step.get("forbidden") for step in run["route"])


def grade(entry: dict[str, Any], run: dict[str, Any], judge: Judge) -> dict[str, Any]:
    answer = run["answer"]
    given = answer["status"] if answer else "failed"
    missed: list[str] = []
    contradicts = False
    invalid = is_invalid(run)
    correct = False
    judge_failed = False
    if answer and not invalid and given == entry["expected_status"]:
        if entry["expected_status"] != "unknown":
            judged = judge_with_retry(judge, entry["question"], answer, entry["must_include"], entry["expected_answer"])
            judge_failed = judged is None
            if judged:
                verdicts, contradicts = judged
                missed = [e for e, present in zip(entry["must_include"], verdicts) if not present]
        correct = not judge_failed and not missed and not contradicts
    return {"id": entry["id"], "kind": entry["kind"], "correct": correct, "status_given": given, "missed": missed,
            "contradicts": contradicts, "invalid": invalid, "judge_failed": judge_failed, "turns": run["turns"], "output_tokens": run.get("output_tokens") or 0,
            "cost_usd": run.get("cost_usd") or 0.0, "seconds": run["seconds"],
            "route": " > ".join(step["command"][:60] for step in run["route"])}


def summarize(graded: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    table: dict[str, dict[str, Any]] = {}
    for kind in sorted({g["kind"] for g in graded}):
        rows = [g for g in graded if g["kind"] == kind]
        table[kind] = {"correct": sum(g["correct"] for g in rows), "total": len(rows),
                       "mean_output_tokens": round(sum(g["output_tokens"] for g in rows) / len(rows)),
                       "mean_cost_usd": round(sum(g["cost_usd"] for g in rows) / len(rows), 3),
                       "mean_seconds": round(sum(g["seconds"] for g in rows) / len(rows), 1)}
    return table


def markdown(name: str, table: dict[str, dict[str, Any]], graded: list[dict[str, Any]]) -> str:
    lines = [f"# Run {name}", "", "| kind | correct / total | mean output tokens | mean cost USD | mean seconds |", "|---|---|---|---|---|"]
    lines += [f"| {k} | {v['correct']} / {v['total']} | {v['mean_output_tokens']} | {v['mean_cost_usd']} | {v['mean_seconds']} |" for k, v in table.items()]
    lines += ["", "| id | kind | correct | status given | missed | contradicts | turns | output tokens | cost USD | seconds |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for g in graded:
        missed = "INVALID RUN" if g["invalid"] else "JUDGE FAILED" if g["judge_failed"] else "; ".join(g["missed"])
        lines.append(f"| {g['id']} | {g['kind']} | {'yes' if g['correct'] else 'no'} | {g['status_given']} | {missed} | "
                     f"{'yes' if g['contradicts'] else 'no'} | {g['turns']} | {g['output_tokens']} | {g['cost_usd']:.3f} | {g['seconds']} |")
    return "\n".join(lines) + "\n"


def score(name: str, key: list[dict[str, Any]], judge: Judge = model_judge, runs: Path = RUNS) -> list[dict[str, Any]]:
    graded = []
    for entry in key:
        path = runs / name / f"{entry['id']}.json"
        if path.exists():
            graded.append(grade(entry, json.loads(path.read_text(encoding="utf-8")), judge))
    return graded


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--key", type=Path, required=True)
    args = parser.parse_args()
    graded = score(args.name, json.loads(args.key.read_text(encoding="utf-8")))
    table = summarize(graded)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{args.name}.json").write_text(json.dumps({"table": table, "questions": graded}, indent=2), encoding="utf-8")
    (RESULTS / f"{args.name}.md").write_text(markdown(args.name, table, graded), encoding="utf-8")
    print(markdown(args.name, table, graded))


if __name__ == "__main__":
    main()

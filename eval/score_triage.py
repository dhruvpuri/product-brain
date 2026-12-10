# What it does: scores a triage run against the key. No model judging.
# Reads: work/runs/<name>/<number>.json and the key (a JSON list of number, verdict, duplicate_of).
# Writes: eval/results/<name>.json and eval/results/<name>.md.
# A report is correct when the verdict matches and, for duplicates, the duplicate number matches too.
# Usage: python -m eval.score_triage --name NAME --key eval/private/bugs.json
import argparse
import json
from pathlib import Path
from typing import Any

from agents.triage import RUNS, ROOT

RESULTS = ROOT / "eval" / "results"


def grade(entry: dict[str, Any], run: dict[str, Any]) -> dict[str, Any]:
    correct = run["verdict"] == entry["verdict"] and (entry["verdict"] != "duplicate" or run["duplicate_of"] == entry["duplicate_of"])
    return {"number": entry["number"], "expected": entry["verdict"], "expected_duplicate_of": entry.get("duplicate_of"),
            "given": run["verdict"], "given_duplicate_of": run["duplicate_of"], "correct": correct,
            "output_tokens": run.get("output_tokens") or 0, "cost_usd": run.get("cost_usd") or 0.0, "over_budget": run.get("over_budget", False)}


def summarize(graded: list[dict[str, Any]]) -> dict[str, Any]:
    per_verdict: dict[str, dict[str, int]] = {}
    for verdict in sorted({g["expected"] for g in graded}):
        rows = [g for g in graded if g["expected"] == verdict]
        per_verdict[verdict] = {"correct": sum(g["correct"] for g in rows), "total": len(rows)}
    count = len(graded) or 1
    return {"per_verdict": per_verdict, "correct": sum(g["correct"] for g in graded), "total": len(graded),
            "mean_output_tokens": round(sum(g["output_tokens"] for g in graded) / count),
            "mean_cost_usd": round(sum(g["cost_usd"] for g in graded) / count, 3), "over_budget": sum(g["over_budget"] for g in graded)}


def describe(verdict: str | None, duplicate_of: int | None) -> str:
    return f"{verdict}" + (f" of #{duplicate_of}" if duplicate_of else "")


def markdown(name: str, summary: dict[str, Any], graded: list[dict[str, Any]]) -> str:
    lines = [f"# Triage run {name}", "", f"Correct {summary['correct']} / {summary['total']}; mean output tokens {summary['mean_output_tokens']}; "
             f"mean cost {summary['mean_cost_usd']} USD; runs over budget {summary['over_budget']}", "",
             "| verdict | correct / total |", "|---|---|"]
    lines += [f"| {v} | {c['correct']} / {c['total']} |" for v, c in summary["per_verdict"].items()]
    lines += ["", "Misses (given versus expected):", ""]
    lines += [f"- #{g['number']}: {describe(g['given'], g['given_duplicate_of'])} versus "
              f"{describe(g['expected'], g['expected_duplicate_of'])}" for g in graded if not g["correct"]]
    return "\n".join(lines) + "\n"


def score(name: str, key: list[dict[str, Any]], runs: Path = RUNS) -> list[dict[str, Any]]:
    graded = []
    for entry in key:
        path = runs / name / f"{entry['number']}.json"
        if path.exists():
            graded.append(grade(entry, json.loads(path.read_text(encoding="utf-8"))))
    return graded


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--key", type=Path, required=True)
    args = parser.parse_args()
    graded = score(args.name, json.loads(args.key.read_text(encoding="utf-8")))
    summary = summarize(graded)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"{args.name}.json").write_text(json.dumps({"summary": summary, "reports": graded}, indent=2), encoding="utf-8")
    (RESULTS / f"{args.name}.md").write_text(markdown(args.name, summary, graded), encoding="utf-8")
    print(markdown(args.name, summary, graded))


if __name__ == "__main__":
    main()

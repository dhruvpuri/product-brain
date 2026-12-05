# What it does: puts several scored runs side by side in markdown: correct / total per question kind (with totals
# and mean cost) and one yes/no row per question. No judging; it only reads the scoring files.
# Reads: eval/results/NAME.json for each name. Writes: the file given by --out.
# Usage: python -m eval.compare --names A B C D --out FILE.md
import argparse
import json
from pathlib import Path
from typing import Any

from agents.ask import ROOT

RESULTS = ROOT / "eval" / "results"


def tables(results: dict[str, dict[str, Any]]) -> str:
    names = list(results)
    kinds = sorted({k for r in results.values() for k in r["table"]})
    lines = ["| kind | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for kind in kinds:
        cells = [f"{r['table'][kind]['correct']} / {r['table'][kind]['total']}" if kind in r["table"] else "-" for r in results.values()]
        lines.append(f"| {kind} | " + " | ".join(cells) + " |")
    totals = [(sum(v["correct"] for v in r["table"].values()), sum(v["total"] for v in r["table"].values())) for r in results.values()]
    lines.append("| **Total** | " + " | ".join(f"{c} / {t}" for c, t in totals) + " |")
    costs = [round(sum(q["cost_usd"] for q in r["questions"]) / len(r["questions"]), 3) if r["questions"] else 0 for r in results.values()]
    lines.append("| Mean cost USD | " + " | ".join(str(c) for c in costs) + " |")
    ids = sorted({q["id"]: q["kind"] for r in results.values() for q in r["questions"]}.items())
    lines += ["", "| question | kind | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for qid, kind in ids:
        cells = []
        for r in results.values():
            match = next((q for q in r["questions"] if q["id"] == qid), None)
            cells.append("-" if match is None else "yes" if match["correct"] else "no")
        lines.append(f"| {qid} | {kind} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--names", nargs="+", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    results = {n: json.loads((RESULTS / f"{n}.json").read_text(encoding="utf-8")) for n in args.names}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(tables(results), encoding="utf-8")
    print(args.out)


if __name__ == "__main__":
    main()

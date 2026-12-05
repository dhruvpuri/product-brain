# What it does: asks a list of questions, one after another, through the answering agent, on a private copy
# of a notebook snapshot, saving one run file per question.
# Reads: the questions file (id, kind, question; other fields are ignored and never shown to the session) and
# the snapshot. Writes: work/runs/<name>/brain.db (the copy) and work/runs/<name>/<id>.json.
# Questions that already have a run file are skipped, so a stopped run can continue.
# --off graph or live sets BRAIN_OFF. --off memory sets nothing: the snapshot is copied afresh before every question, so
# nothing learned from one question is there for the next (the copy then holds only the last question's learning).
# Usage: python -m eval.run --questions FILE --name NAME --db-from SNAPSHOT [--off graph|live|memory]
import argparse
import json
import os
import shutil
from pathlib import Path

from agents import ask
from brain import switches

ROOT = Path(__file__).resolve().parent.parent
MEMORY = "memory"
RUNS = ROOT / "work" / "runs"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--db-from", type=Path, required=True)
    parser.add_argument("--off", choices=[*switches.SWITCHES, MEMORY])
    args = parser.parse_args()
    folder = RUNS / args.name
    folder.mkdir(parents=True, exist_ok=True)
    copy = folder / "brain.db"
    if not copy.exists():
        shutil.copyfile(args.db_from, copy)
    os.environ["BRAIN_DB"] = str(copy)
    os.environ.pop("BRAIN_OFF", None)
    if args.off in switches.SWITCHES:
        os.environ["BRAIN_OFF"] = args.off
    for item in json.loads(args.questions.read_text(encoding="utf-8")):
        path = folder / f"{item['id']}.json"
        if path.exists():
            continue
        if args.off == MEMORY:
            shutil.copyfile(args.db_from, copy)
        run = ask.ask(item["question"])
        path.write_text(json.dumps({"id": item["id"], **run}, indent=2), encoding="utf-8")
        status = run["answer"]["status"] if run["answer"] else "no accepted answer"
        print(f"{item['id']}: {status}, {run['turns']} turns, out {run['output_tokens']}, in {run['input_tokens']}, cache read {run['cache_read_tokens']}, cache write {run['cache_write_tokens']}, ${run['cost_usd']}, {run['seconds']}s", flush=True)


if __name__ == "__main__":
    main()

# What it does: reads the command line and calls the right part of the brain; prints JSON.
# Reads: command-line arguments and, for "try" and "answer", stdin. Writes: JSON on stdout (errors as {"error": ...}).
import argparse
import json
import sqlite3
import sys
from typing import Any, Callable

from brain import answer, answer_text, correct, db, live, recall, search, switches, vocab


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m brain")
    commands = parser.add_subparsers(dest="command", required=True)

    facts = commands.add_parser("facts", help="facts matching some words, plus facts one link away")
    facts.add_argument("words", nargs="+")
    facts.add_argument("--as-of", metavar="RELEASE")

    find = commands.add_parser("search", help="full-text search over captured evidence")
    find.add_argument("words", nargs="+")
    find.add_argument("--source", choices=list(vocab.SOURCE_CONFIDENCE))
    find.add_argument("--as-of", metavar="RELEASE")

    context = commands.add_parser("context", help="the most relevant facts, trimmed to a token budget")
    context.add_argument("topic", nargs="+")
    context.add_argument("--budget", type=int, required=True)
    context.add_argument("--as-of", metavar="RELEASE")

    try_cmd = commands.add_parser("try", help="run a Python snippet (from stdin) against the running app")
    which = try_cmd.add_mutually_exclusive_group(required=True)
    which.add_argument("--intent", help="what the snippet is meant to find out")
    which.add_argument("--procedure", type=int, help="replay a saved procedure by id")

    commands.add_parser("answer", help="accept or reject an answer given on stdin (JSON, or key: value lines)")

    fix = commands.add_parser("correct", help="replace a fact's statement with a person's own")
    fix.add_argument("fact_id", type=int)
    fix.add_argument("statement")
    fix.add_argument("--by", required=True)
    return parser


def run_try(conn: sqlite3.Connection, args: argparse.Namespace) -> dict[str, Any]:
    switches.require_on("live")
    if args.procedure is not None:
        return live.replay(conn, args.procedure)
    return live.try_snippet(conn, args.intent, sys.stdin.read())


HANDLERS: dict[str, Callable[[sqlite3.Connection, argparse.Namespace], Any]] = {
    "facts": lambda conn, a: recall.facts(conn, a.words, a.as_of),
    "search": lambda conn, a: search.search(conn, a.words, a.source, a.as_of),
    "context": lambda conn, a: recall.context(conn, a.topic, a.budget, a.as_of),
    "try": run_try,
    "answer": lambda conn, a: answer.answer(conn, answer_text.parse(sys.stdin.read())),
    "correct": lambda conn, a: correct.correct(conn, a.fact_id, a.statement, a.by),
}


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    conn = db.connect()
    try:
        result = HANDLERS[args.command](conn, args)
        conn.commit()
    except (switches.Refused, LookupError, ValueError) as err:
        print(json.dumps({"error": str(err)}))
        raise SystemExit(1) from err
    print(json.dumps(result, indent=2))

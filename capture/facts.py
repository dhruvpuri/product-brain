# What it does: asks the language model to turn doc, ui, code and test evidence into plain statements, and
# stores each as a fact (feature "says" statement) plus one link fact (the row's node part_of the feature).
# Reads: those evidence rows at the release, agents/extractor.md. Writes: facts; and meta, which marks each
# finished row (facts_done:<release>:<id>, so a rerun skips it) and counts calls, tokens, seconds and refused
# quotes and failed batches per release (facts_calls, facts_tokens, facts_seconds, facts_refused, facts_failed_calls:<release>).
# Issue rows and changelog rows are not used here: they stay searchable evidence only (the changelog describes
# history, and a release may not carry the file).
import json
import sqlite3
from pathlib import Path
from typing import Any, Callable

from agents import run_agent
from brain import db, vocab
from capture import common, nodes

SOURCES = ("doc", "ui", "code", "test")
BATCH_SIZE = 8
ROW_CHARS = 4000  # how much of a row the model is shown; quotes are still checked against the whole row
PROMPT = Path(__file__).resolve().parent.parent / "agents" / "extractor.md"
Session = Callable[[str, str], dict[str, Any]]


def parse_reply(text: str) -> list[dict[str, Any]]:
    """The "rows" list from the model's reply (it may wrap the JSON in a code fence)."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("the reply holds no JSON object")
    rows = json.loads(text[start:end + 1])["rows"]
    if not isinstance(rows, list):
        raise ValueError("rows must be a list")
    return rows


def store_row(conn: sqlite3.Connection, row: dict[str, Any], reply: dict[str, Any]) -> tuple[int, int]:
    """Store one row's statements and link. Returns (facts written, statements refused)."""
    feature = reply.get("feature")
    if feature is None:
        return 0, 0
    if feature not in vocab.FEATURES:
        raise ValueError(f"unknown feature {feature!r}")
    feature_node = db.get_or_create_node(conn, "feature", feature)
    written = refused = 0
    for statement in reply.get("statements") or []:
        try:
            db.add_fact(conn, feature_node, "says", statement["quote"], row["id"], value=statement["text"])
            written += 1
        except (ValueError, KeyError, TypeError):
            refused += 1
    db.add_fact(conn, nodes.row_node(conn, row), "part_of", nodes.first_line(row["text"]), row["id"], object_id=feature_node)
    return written + 1, refused


def bump(conn: sqlite3.Connection, key: str, amount: float) -> None:
    db.meta_set(conn, key, str(float(db.meta_get(conn, key) or 0) + amount))


def run_batch(conn: sqlite3.Connection, release: str, batch: list[dict[str, Any]], ask: Session) -> int:
    shown = [{"id": r["id"], "source": r["source"], "locator": r["locator"], "text": r["text"][:ROW_CHARS]} for r in batch]
    prompt = PROMPT.read_text(encoding="utf-8") + "\nFeatures: " + json.dumps(vocab.FEATURES)
    result = ask(prompt, json.dumps({"rows": shown}))
    bump(conn, f"facts_calls:{release}", 1)
    bump(conn, f"facts_tokens:{release}", result["tokens"])
    bump(conn, f"facts_seconds:{release}", result["seconds"])
    by_id = {r["id"]: r for r in batch}
    written = 0
    for reply in parse_reply(result["final_text"]):
        row = by_id.get(reply.get("id"))
        if row is None:
            continue
        try:
            made, refused = store_row(conn, row, reply)
        except ValueError:
            bump(conn, f"facts_refused:{release}", 1)
            continue
        written += made
        bump(conn, f"facts_refused:{release}", refused)
        db.meta_set(conn, f"facts_done:{release}:{row['id']}", "1")
    return written


def is_changelog(row: dict[str, Any]) -> bool:
    return row["locator"].startswith("CHANGELOG.md#")


def capture(conn: sqlite3.Connection, release: str, ask: Session = run_agent.session) -> int:
    todo = [r for source in SOURCES for r in db.list_evidence(conn, source, release)
            if not is_changelog(r) and db.meta_get(conn, f"facts_done:{release}:{r['id']}") is None]
    written = 0
    for start in range(0, len(todo), BATCH_SIZE):
        try:
            written += run_batch(conn, release, todo[start:start + BATCH_SIZE], ask)
        except (RuntimeError, ValueError, KeyError, TypeError, AttributeError) as err:
            bump(conn, f"facts_failed_calls:{release}", 1)
            print(f"batch at row {start} failed, left for a rerun: {err}", flush=True)
        conn.commit()
        print(f"facts: {min(start + BATCH_SIZE, len(todo))}/{len(todo)} rows, {written} facts", flush=True)
    return written


if __name__ == "__main__":
    common.run_cli(capture, "facts")

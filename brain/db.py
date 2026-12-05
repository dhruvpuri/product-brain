# What it does: the notebook. The only file that runs SQL: opens the database, stores evidence, nodes, facts
# and procedures, and reads them back.
# Reads: brain/schema.sql, brain/vocab.py, and the database at BRAIN_DB (default brain.db in the project root).
# Writes: the database. Callers commit; nothing here commits.
import hashlib
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from brain import vocab

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = Path(__file__).with_name("schema.sql")

FACT_COLUMNS = """fact.id, fact.subject_id, subject.name AS subject, subject.kind AS subject_kind, fact.predicate,
  fact.object_id, object.name AS object, fact.value, fact.quote, fact.evidence_id,
  evidence.source AS evidence_source, evidence.locator AS evidence_locator, fact.confidence, fact.valid_from,
  fact.valid_to, fact.last_verified, fact.status, fact.origin, fact.conflicts_with"""
FACT_FROM = """FROM fact JOIN node AS subject ON subject.id = fact.subject_id
  LEFT JOIN node AS object ON object.id = fact.object_id JOIN evidence ON evidence.id = fact.evidence_id"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def collapse(text: str) -> str:
    """Whitespace-insensitive form used to check that a quote really appears in its evidence."""
    return " ".join(text.split())


def connect(path: str | None = None) -> sqlite3.Connection:
    conn = sqlite3.connect(path or os.environ.get("BRAIN_DB") or str(ROOT / "brain.db"))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    return conn


def meta_get(conn: sqlite3.Connection, key: str) -> str | None:
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def meta_set(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute("INSERT INTO meta (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, value))


def current_release(conn: sqlite3.Connection) -> str:
    release = meta_get(conn, "current_release")
    if release is None:
        raise LookupError("no release captured yet: run python -m capture <release>")
    return release


def add_evidence(conn: sqlite3.Connection, source: str, locator: str, release: str, text: str, file: str | None = None) -> int:
    """Store one captured piece; the same (source, locator, release) keeps its row and refreshes it if it changed."""
    if release not in vocab.RELEASES:
        raise ValueError(f"unknown release {release!r}")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    row = conn.execute("SELECT id, sha256, text, file FROM evidence WHERE source = ? AND locator = ? AND release = ?",
                       (source, locator, release)).fetchone()
    if row is None:
        cur = conn.execute("INSERT INTO evidence (source, locator, release, sha256, text, file, captured_at) VALUES (?,?,?,?,?,?,?)",
                           (source, locator, release, digest, text, file, now()))
        conn.execute("INSERT INTO evidence_fts (rowid, text) VALUES (?, ?)", (cur.lastrowid, text))
        return int(cur.lastrowid)
    if row["sha256"] != digest:
        conn.execute("INSERT INTO evidence_fts (evidence_fts, rowid, text) VALUES ('delete', ?, ?)", (row["id"], row["text"]))
        conn.execute("INSERT INTO evidence_fts (rowid, text) VALUES (?, ?)", (row["id"], text))
        conn.execute("UPDATE evidence SET text = ?, sha256 = ?, captured_at = ? WHERE id = ?", (text, digest, now(), row["id"]))
    if file is not None and file != row["file"]:
        conn.execute("UPDATE evidence SET file = ? WHERE id = ?", (file, row["id"]))
    return int(row["id"])


def get_evidence(conn: sqlite3.Connection, evidence_id: int) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM evidence WHERE id = ?", (evidence_id,)).fetchone()
    return dict(row) if row else None


def list_evidence(conn: sqlite3.Connection, source: str, release: str) -> list[dict[str, Any]]:
    return [dict(r) for r in conn.execute("SELECT * FROM evidence WHERE source = ? AND release = ? ORDER BY id", (source, release))]


def count_evidence(conn: sqlite3.Connection, release: str) -> dict[str, int]:
    rows = conn.execute("SELECT source, COUNT(*) AS n FROM evidence WHERE release = ? GROUP BY source ORDER BY source", (release,))
    return {r["source"]: r["n"] for r in rows}


def search_evidence(conn: sqlite3.Connection, words: list[str], release: str, source: str | None, limit: int) -> list[dict[str, Any]]:
    """Full-text search of one release's evidence; any of the words may match, best matches first."""
    expression = " OR ".join('"' + word.replace('"', '""') + '"' for word in words)
    sql = "SELECT evidence.* FROM evidence_fts JOIN evidence ON evidence.id = evidence_fts.rowid WHERE evidence_fts MATCH ? AND evidence.release = ?"
    args: list[Any] = [expression, release]
    if source:
        sql += " AND evidence.source = ?"
        args.append(source)
    return [dict(r) for r in conn.execute(sql + " ORDER BY evidence_fts.rank LIMIT ?", (*args, limit))]


def get_or_create_node(conn: sqlite3.Connection, kind: str, name: str) -> int:
    if kind not in vocab.NODE_KINDS:
        raise ValueError(f"unknown node kind {kind!r}; use one of {sorted(vocab.NODE_KINDS)}")
    row = conn.execute("SELECT id FROM node WHERE kind = ? AND name = ?", (kind, name)).fetchone()
    if row:
        return int(row["id"])
    return int(conn.execute("INSERT INTO node (kind, name) VALUES (?, ?)", (kind, name)).lastrowid)


def add_fact(conn: sqlite3.Connection, subject_id: int, predicate: str, quote: str, evidence_id: int, *,
             object_id: int | None = None, value: str | None = None, origin: str = "build", status: str = "active",
             conflicts_with: int | None = None, confidence_bonus: float = 0.0) -> int:
    """Store a fact, refusing it unless its quote appears in the evidence it cites. A bonus (capped at 0.99) is
    added to the source's confidence when other sources agree."""
    if predicate not in vocab.PREDICATES:
        raise ValueError(f"unknown predicate {predicate!r}; use one of {sorted(vocab.PREDICATES)}")
    if (predicate == "says") != (value is not None) or (predicate != "says") != (object_id is not None):
        raise ValueError("'says' facts need a value and no object; every other predicate needs an object and no value")
    evidence = get_evidence(conn, evidence_id)
    if evidence is None:
        raise ValueError(f"evidence {evidence_id} does not exist")
    if not quote.strip() or collapse(quote) not in collapse(evidence["text"]):
        raise ValueError(f"quote not found in evidence {evidence_id} ({evidence['locator']}): {quote[:80]!r}")
    existing = conn.execute("""SELECT id FROM fact WHERE subject_id = ? AND predicate = ? AND object_id IS ? AND value IS ?
                               AND evidence_id = ? AND origin = ? AND status = ?""",
                            (subject_id, predicate, object_id, value, evidence_id, origin, status)).fetchone()
    if existing:
        return int(existing["id"])
    release = evidence["release"]
    confidence = vocab.SOURCE_CONFIDENCE[evidence["source"]]
    if confidence_bonus:
        confidence = round(min(0.99, confidence + confidence_bonus), 2)
    cur = conn.execute("""INSERT INTO fact (subject_id, predicate, object_id, value, quote, evidence_id, confidence, valid_from,
                          last_verified, status, origin, conflicts_with, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                       (subject_id, predicate, object_id, value, quote, evidence_id, confidence, release, release, status,
                        origin, conflicts_with, now()))
    return int(cur.lastrowid)


def retire_fact(conn: sqlite3.Connection, fact_id: int, release: str) -> None:
    conn.execute("UPDATE fact SET status = 'retired', valid_to = ? WHERE id = ?", (release, fact_id))


def carry_fact(conn: sqlite3.Connection, fact_id: int, release: str) -> None:
    """Record that a fact was re-checked and still holds at this release."""
    conn.execute("UPDATE fact SET last_verified = ? WHERE id = ?", (release, fact_id))


def get_fact(conn: sqlite3.Connection, fact_id: int) -> dict[str, Any] | None:
    row = conn.execute(f"SELECT {FACT_COLUMNS} {FACT_FROM} WHERE fact.id = ?", (fact_id,)).fetchone()
    return dict(row) if row else None


def all_facts(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    return [dict(r) for r in conn.execute(f"SELECT {FACT_COLUMNS} {FACT_FROM} ORDER BY fact.id")]


def save_procedure(conn: sqlite3.Connection, intent: str, script: str, release: str) -> int:
    """Save a working script; the same intent and script again counts as another use."""
    row = conn.execute("SELECT id FROM procedure WHERE intent = ? AND script = ?", (intent, script)).fetchone()
    if row:
        count_use(conn, row["id"], release)
        return int(row["id"])
    cur = conn.execute("INSERT INTO procedure (intent, script, uses, last_ok_release, created_at) VALUES (?,?,1,?,?)",
                       (intent, script, release, now()))
    return int(cur.lastrowid)


def find_procedure(conn: sqlite3.Connection, procedure_id: int) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM procedure WHERE id = ?", (procedure_id,)).fetchone()
    return dict(row) if row else None


def count_use(conn: sqlite3.Connection, procedure_id: int, release: str) -> None:
    conn.execute("UPDATE procedure SET uses = uses + 1, last_ok_release = ? WHERE id = ?", (release, procedure_id))

# What it does: the "search" command: full-text search over the evidence captured at one release.
# Reads: the notebook. Writes: nothing.
import re
import sqlite3
from typing import Any

from brain import db, recall, switches

SNIPPET_CHARS = 300
RESULT_LIMIT = 20


def snippet(text: str, words: list[str]) -> str:
    """About 300 characters of the text, starting just before the first matching word."""
    lowered = text.lower()
    hits = [lowered.find(w) for w in words if w in lowered]
    start = max(min(hits) - 60, 0) if hits else 0
    return " ".join(text[start:start + SNIPPET_CHARS].split())


def search(conn: sqlite3.Connection, words: list[str], source: str | None, as_of: str | None) -> list[dict[str, Any]]:
    recall.check_release(as_of)
    wanted = re.findall(r"\w+", " ".join(words).lower())
    if not wanted:
        raise switches.Refused("give at least one word to search for")
    release = as_of or db.current_release(conn)
    rows = db.search_evidence(conn, wanted, release, source, RESULT_LIMIT)
    return [{"id": r["id"], "source": r["source"], "locator": r["locator"], "release": r["release"],
             "snippet": snippet(r["text"], wanted), "file": r["file"]} for r in rows]

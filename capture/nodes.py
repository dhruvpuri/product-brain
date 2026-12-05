# What it does: the one rule for "which node is this evidence row about", used by the link and fact steps.
# Reads: an evidence row. Writes: the node, if it does not exist yet.
#   code and test rows -> "path:Name" (a label-set file -> "path:FileName"); doc rows -> a doc node named by
#   the locator; ui rows -> the screen node for that page (SCREEN_PATTERNS).
import sqlite3
from pathlib import PurePosixPath
from typing import Any

from brain import db
from capture import gofuncs

SCREEN_PATTERNS = {  # screen short name (after "#" in the locator) -> the page's address pattern
    "repo-labels": "/{owner}/{repo}/labels",
    "new-label-form": "/{owner}/{repo}/labels",
    "org-labels": "/org/{org}/settings/labels",
    "issue-label-picker": "/{owner}/{repo}/issues/{index}",
    "issue-list-label-filter": "/{owner}/{repo}/issues",
}


def locator_path(locator: str) -> str:
    return locator.rsplit(":", 1)[0]


def first_line(text: str) -> str:
    """The first non-empty line, shortened: a quote that is always found in the row."""
    return next(line.strip() for line in text.splitlines() if line.strip())[:200]


def row_node(conn: sqlite3.Connection, row: dict[str, Any]) -> int:
    source, locator = row["source"], row["locator"]
    if source in ("code", "test"):
        path = locator_path(locator)
        name = gofuncs.func_name(row["text"]) or PurePosixPath(path).stem
        return db.get_or_create_node(conn, source, f"{path}:{name}")
    if source == "doc":
        return db.get_or_create_node(conn, "doc", locator)
    if source == "ui":
        return db.get_or_create_node(conn, "screen", SCREEN_PATTERNS[locator.rsplit("#", 1)[1]])
    raise ValueError(f"no node rule for {source} rows")

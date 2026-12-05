# What it does: checks that a citation in an answer points at something real, and returns what it points at.
# Reads: the notebook (fact:ID, evidence:ID) and the source checkout (code:path:start-end@release).
# Writes: nothing; storing a checked code excerpt is done by the caller.
import re
import sqlite3
from typing import Any

from brain import db, gitsrc, vocab

CODE_CITE = re.compile(r"^code:(?P<path>.+):(?P<start>\d+)-(?P<end>\d+)@(?P<release>[\w.]+)$")


def check_code(cite: str) -> tuple[dict[str, Any] | None, str | None]:
    """Read the cited lines from the source at that release. Returns the excerpt, or the reason it fails."""
    match = CODE_CITE.match(cite)
    if not match:
        return None, "not written as code:path:start-end@release"
    path, start, end, release = match["path"], int(match["start"]), int(match["end"]), match["release"]
    if release not in vocab.RELEASES:
        return None, f"unknown release {release}"
    text = gitsrc.read_file(release, path)
    if text is None:
        return None, f"{path} does not exist at {release}"
    lines = text.splitlines()
    if not 1 <= start <= end <= len(lines):
        return None, f"lines {start}-{end} are outside {path} ({len(lines)} lines at {release})"
    return {"source": "code", "locator": f"{path}:{start}-{end}", "release": release, "text": "\n".join(lines[start - 1:end])}, None


def resolve(conn: sqlite3.Connection, cite: str) -> tuple[dict[str, Any] | None, str | None]:
    """Returns ({"evidence": row} | {"fact": row} | {"code": excerpt}, None) or (None, reason)."""
    kind, _, rest = cite.partition(":")
    if kind in ("fact", "evidence") and rest.isdigit():
        row = db.get_fact(conn, int(rest)) if kind == "fact" else db.get_evidence(conn, int(rest))
        return ({kind: row}, None) if row else (None, f"{cite} does not exist or is not visible")
    if kind == "code":
        excerpt, reason = check_code(cite)
        return ({"code": excerpt}, None) if excerpt else (None, f"{cite}: {reason}")
    return None, f"{cite} is not a fact:ID, evidence:ID or code:path:start-end@release cite"

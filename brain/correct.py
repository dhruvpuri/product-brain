# What it does: the "correct" command: a person replaces a fact's statement with their own.
# Reads: the notebook. Writes: retires the old fact, and adds human evidence and a human fact that outranks
# every other source (confidence 1.0).
import hashlib
import sqlite3
from typing import Any

from brain import db, switches


def correct(conn: sqlite3.Connection, fact_id: int, statement: str, by: str) -> dict[str, Any]:
    old = db.get_fact(conn, fact_id)
    if old is None:
        raise switches.Refused(f"fact {fact_id} does not exist")
    if old["status"] == "retired":
        raise switches.Refused(f"fact {fact_id} is already retired")
    release = db.current_release(conn)
    db.retire_fact(conn, fact_id, release)
    digest = hashlib.sha256(statement.encode("utf-8")).hexdigest()[:8]
    evidence_id = db.add_evidence(conn, "human", f"correction of fact:{fact_id} by {by} ({digest})", release, statement)
    new_id = db.add_fact(conn, old["subject_id"], "says", statement, evidence_id, value=statement, origin="human")
    return {"retired": fact_id, "new_fact": new_id, "by": by}

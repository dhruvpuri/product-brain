# What it does: the "answer" command: accepts or rejects an answer, and keeps what it found out.
# Reads: the answer JSON, the notebook, and the source checkout (to check code cites). After those checks, one model
# session judges whether each claim is supported by the text behind its cites (brain/support.py): "not supported"
# rejects the answer, a contradiction that is not real is dropped (and reported in "notes"), and a broken check
# is reported as "support check unavailable" and the answer accepted.
# Writes: for an accepted answer, code excerpts as code evidence and one fact per claim resting on live or
# code evidence (origin "live": learned while answering); for an accepted
# "unknown", the searched list as search evidence and a not_found fact. The claims of a "needs_human" answer are
# not stored.
# A claim may carry "contradicts": "fact:ID"; its saved fact then points at that fact (conflicts_with) and both
# stay. A claim whose cites reach two or more different sources gets vocab.AGREEMENT_BONUS extra confidence.
import hashlib
import sqlite3
from typing import Any

from agents import run_agent
from brain import cites, db, support, vocab

STATUSES = ("answered", "unknown", "needs_human")
QUOTE_CHARS = 300


def check(conn: sqlite3.Connection, answer: dict[str, Any]) -> tuple[list[str], list[list[dict[str, Any]]]]:
    """Returns the reasons to reject (empty when fine) and, per claim, what each of its cites resolved to."""
    reasons: list[str] = []
    resolved: list[list[dict[str, Any]]] = []
    status = answer.get("status")
    if status not in STATUSES:
        reasons.append(f"status must be one of {', '.join(STATUSES)}")
    if answer.get("feature") not in vocab.FEATURES:
        reasons.append(f"feature must be one of {vocab.FEATURES}")
    if status == "answered":
        if not str(answer.get("answer", "")).strip():
            reasons.append("an answered answer needs its answer text")
        if not answer.get("claims"):
            reasons.append("an answered answer needs at least one claim")
    if status == "unknown" and not answer.get("searched"):
        reasons.append("an unknown answer must list what was searched")
    if status == "needs_human" and not str(answer.get("question_for_human", "")).strip():
        reasons.append("a needs_human answer needs question_for_human")
    for number, claim in enumerate(answer.get("claims") or [], start=1):
        found = []
        if not claim.get("cites"):
            reasons.append(f"claim {number} has no cite")
        if claim.get("contradicts"):
            target, reason = cites.resolve(conn, claim["contradicts"])
            if reason or "fact" not in target:
                reasons.append(f"claim {number}: contradicts must be an existing fact:ID")
        for cite in claim.get("cites") or []:
            target, reason = cites.resolve(conn, cite)
            if reason:
                reasons.append(f"claim {number}: {reason}")
            else:
                found.append(target)
        resolved.append(found)
    return reasons, resolved


def evidence_row(conn: sqlite3.Connection, target: dict[str, Any]) -> dict[str, Any] | None:
    """The evidence behind a resolved cite, storing a checked code excerpt first. Fact cites have no new evidence."""
    if "code" in target:
        code = target["code"]
        return db.get_evidence(conn, db.add_evidence(conn, "code", code["locator"], code["release"], code["text"]))
    return target.get("evidence")


def source_of(target: dict[str, Any]) -> str:
    if "fact" in target:
        return target["fact"]["evidence_source"]
    return "code" if "code" in target else target["evidence"]["source"]


def save_claims(conn: sqlite3.Connection, feature_id: int, answer: dict[str, Any], resolved: list[list[dict[str, Any]]]) -> list[int]:
    saved = []
    for claim, targets in zip(answer["claims"], resolved):
        agreeing = len({source_of(target) for target in targets}) >= 2
        contradicts = int(claim["contradicts"].partition(":")[2]) if claim.get("contradicts") else None
        for target in targets:
            row = evidence_row(conn, target)
            if row and row["source"] in ("live", "code"):
                saved.append(db.add_fact(conn, feature_id, "says", row["text"][:QUOTE_CHARS], row["id"], value=claim["text"],
                                         origin="live", conflicts_with=contradicts,
                                         confidence_bonus=vocab.AGREEMENT_BONUS if agreeing else 0.0))
                break
    return saved


def save_unknown(conn: sqlite3.Connection, feature_id: int, answer: dict[str, Any]) -> list[int]:
    release = db.current_release(conn)
    text = "Searched, nothing found:\n" + "\n".join(str(item) for item in answer["searched"])
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
    evidence_id = db.add_evidence(conn, "search", f"searched for {answer['feature']} ({digest})", release, text)
    value = str(answer.get("answer") or "searched, nothing found")
    return [db.add_fact(conn, feature_id, "says", text[:QUOTE_CHARS], evidence_id, value=value, status="not_found")]


def judge_support(conn: sqlite3.Connection, payload: dict[str, Any], resolved: list[list[dict[str, Any]]],
                  session: support.Session) -> tuple[list[str], list[str]]:
    """(reasons to reject, notes). Drops from the payload a "contradicts" link that the check says is not real."""
    verdict = support.check(conn, payload, resolved, session)
    if verdict["unavailable"]:
        return [], ["support check unavailable"]
    notes = []
    for number in verdict["dropped"]:
        link = payload["claims"][number - 1].pop("contradicts")
        notes.append(f"claim {number}: the link to {link} was dropped because it does not really contradict that fact")
    return [f"claim {n} is not supported by its cites: {why}" for n, why in verdict["unsupported"]], notes


def answer(conn: sqlite3.Connection, payload: dict[str, Any], session: support.Session = run_agent.session) -> dict[str, Any]:
    reasons, resolved = check(conn, payload)
    notes: list[str] = []
    if not reasons and payload.get("claims"):
        reasons, notes = judge_support(conn, payload, resolved, session)
    if reasons:
        return {"accepted": False, "reasons": reasons, "saved_facts": []}
    saved: list[int] = []
    feature_id = db.get_or_create_node(conn, "feature", payload["feature"])
    if payload["status"] == "answered":
        saved = save_claims(conn, feature_id, payload, resolved)
    elif payload["status"] == "unknown":
        saved = save_unknown(conn, feature_id, payload)
    return {"accepted": True, "reasons": [], "saved_facts": saved, "notes": notes}

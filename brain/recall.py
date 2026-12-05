# What it does: the "facts" and "context" commands: finds facts matching some words, plus facts one link away.
# Reads: the notebook. Writes: nothing.
# A fact matches when a word appears in its subject name, object name or statement text. Words shorter than
# three letters are ignored. Which facts are visible depends on the release asked for (see is_visible).
import json
import re
import sqlite3
from typing import Any

from brain import db, switches, vocab

FACTS_LIMIT = 25


def check_release(release: str | None) -> None:
    if release is not None and release not in vocab.RELEASES:
        raise switches.Refused(f"unknown release {release!r}; use one of {vocab.RELEASES}")


def is_visible(fact: dict[str, Any], current: str, as_of: str | None) -> bool:
    """A fact holds at release R (as_of, or the current release) when it started by R, was re-checked at R or later,
    and has not ended by R. A held fact (not re-checked at the current release) is therefore not current."""
    at = vocab.RELEASES.index(as_of or current)
    index = vocab.RELEASES.index
    return (index(fact["valid_from"]) <= at and index(fact["last_verified"]) >= at
            and (fact["valid_to"] is None or index(fact["valid_to"]) > at))


def words_of(words: list[str]) -> list[str]:
    found = [w for w in re.findall(r"\w+", " ".join(words).lower()) if len(w) >= 3]
    if not found:
        raise switches.Refused("give at least one word of three letters or more")
    return found


def statement(fact: dict[str, Any]) -> str:
    if fact["predicate"] == "says":
        return f"{fact['subject']}: {fact['value']}"
    return f"{fact['subject']} {fact['predicate']} {fact['object']}"


def find_facts(conn: sqlite3.Connection, words: list[str], as_of: str | None) -> list[dict[str, Any]]:
    """Facts matching the words, then facts sharing a node with one of those; most matches, then most trusted, first."""
    check_release(as_of)
    current = db.current_release(conn)
    wanted = words_of(words)
    facts = [f for f in db.all_facts(conn) if is_visible(f, current, as_of)]
    for fact in facts:
        text = " ".join(part for part in (fact["subject"], fact["object"], fact["value"]) if part).lower()
        fact["matches"] = sum(word in text for word in wanted)
    nodes = {n for f in facts if f["matches"] for n in (f["subject_id"], f["object_id"]) if n}
    found = [f for f in facts if f["matches"] or {f["subject_id"], f["object_id"]} & nodes]
    return sorted(found, key=lambda f: (-f["matches"], -f["confidence"], f["id"]))


def describe(fact: dict[str, Any]) -> dict[str, Any]:
    return {"id": fact["id"], "predicate": fact["predicate"], "statement": statement(fact), "source": fact["evidence_source"], "confidence": fact["confidence"],
            "valid_from": fact["valid_from"], "valid_to": fact["valid_to"], "last_verified": fact["last_verified"],
            "status": fact["status"], "origin": fact["origin"], "evidence_id": fact["evidence_id"],
            "locator": fact["evidence_locator"], "conflicts_with": fact["conflicts_with"]}


def facts(conn: sqlite3.Connection, words: list[str], as_of: str | None) -> dict[str, Any]:
    switches.require_on("graph")
    found = find_facts(conn, words, as_of)
    return {"as_of": as_of or db.current_release(conn), "total": len(found), "facts": [describe(f) for f in found[:FACTS_LIMIT]]}


def context(conn: sqlite3.Connection, words: list[str], budget: int, as_of: str | None) -> dict[str, Any]:
    """The most trusted matching facts that fit in about `budget` tokens (one token is counted as four characters)."""
    found = sorted(find_facts(conn, words, as_of), key=lambda f: (-f["confidence"], -f["matches"], f["id"]))
    chosen: list[dict[str, Any]] = []
    used = 0
    for fact in found:
        entry = {key: describe(fact)[key] for key in ("id", "predicate", "statement", "source", "confidence", "valid_from", "valid_to", "locator")}
        cost = len(json.dumps(entry)) // 4 + 1
        if used + cost > budget:
            break
        chosen.append(entry)
        used += cost
    return {"as_of": as_of or db.current_release(conn), "budget": budget, "tokens_used": used, "facts": chosen}

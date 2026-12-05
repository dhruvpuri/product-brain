# What it does: asks one no-tools model session whether each claim of an answer is supported by the text behind its
# cites, and whether a claimed contradiction is real. Used by "answer" after its other checks pass.
# Reads: the resolved cites (fact statement and quote, evidence or code excerpt text), agents/support_check.md.
# Writes: nothing. A session that fails or replies unreadably twice makes the check "unavailable" (the answer is then
# accepted); the check never blocks on being broken.
import json
import sqlite3
from pathlib import Path
from typing import Any, Callable

from agents import run_agent
from brain import db

PROMPT = Path(__file__).resolve().parent.parent / "agents" / "support_check.md"
TEXT_CHARS = 3000
TIMEOUT_SECONDS = 90
ATTEMPTS = 2
VERDICTS = ("supported", "partly", "not supported")
Session = Callable[..., dict[str, Any]]


def cite_text(target: dict[str, Any]) -> str:
    """The words a cite stands for: a fact's statement and quote, or the first TEXT_CHARS of an evidence row or code excerpt."""
    if "fact" in target:
        fact = target["fact"]
        return f"Statement: {fact['value'] or fact['quote']}\nQuote: {fact['quote']}"[:TEXT_CHARS]
    return (target.get("evidence") or target["code"])["text"][:TEXT_CHARS]


def build_message(conn: sqlite3.Connection, payload: dict[str, Any], resolved: list[list[dict[str, Any]]]) -> str:
    items = []
    for number, (claim, targets) in enumerate(zip(payload["claims"], resolved), start=1):
        item: dict[str, Any] = {"number": number, "claim": claim["text"],
                                "cites": [{"cite": c, "text": cite_text(t)} for c, t in zip(claim["cites"], targets)]}
        if claim.get("contradicts"):
            item["claimed_to_contradict"] = cite_text({"fact": db.get_fact(conn, int(claim["contradicts"].partition(":")[2]))})
        items.append(item)
    return json.dumps({"claims": items}, ensure_ascii=False)


def parse_reply(text: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    """One entry per claim, in order, each with a verdict (and "contradicts" where asked); ValueError otherwise."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("the reply holds no JSON object")
    entries = {e["number"]: e for e in json.loads(text[start:end + 1])["claims"]}
    parsed = []
    for number, claim in enumerate(payload["claims"], start=1):
        entry = entries[number]
        verdict = str(entry["verdict"]).strip().lower().replace("_", " ")
        if verdict not in VERDICTS:
            raise ValueError(f"claim {number}: unknown verdict {verdict!r}")
        contradicts = str(entry["contradicts"]).strip().lower() if claim.get("contradicts") else None
        if claim.get("contradicts") and contradicts not in ("yes", "no"):
            raise ValueError(f"claim {number}: contradicts must be yes or no")
        parsed.append({"verdict": verdict, "reason": str(entry.get("reason", "")).strip(), "contradicts": contradicts})
    return parsed


def check(conn: sqlite3.Connection, payload: dict[str, Any], resolved: list[list[dict[str, Any]]],
          session: Session = run_agent.session) -> dict[str, Any]:
    """{"unavailable": bool, "unsupported": [(claim number, reason)], "dropped": [claim numbers whose contradicts is not real]}."""
    message = build_message(conn, payload, resolved)
    for _ in range(ATTEMPTS):
        try:
            parsed = parse_reply(session(PROMPT.read_text(encoding="utf-8"), message, timeout=TIMEOUT_SECONDS)["final_text"], payload)
        except (RuntimeError, OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
        return {"unavailable": False,
                "unsupported": [(n, p["reason"]) for n, p in enumerate(parsed, start=1) if p["verdict"] == "not supported"],
                "dropped": [n for n, p in enumerate(parsed, start=1) if p["contradicts"] == "no"]}
    return {"unavailable": True, "unsupported": [], "dropped": []}

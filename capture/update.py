# What it does: moves the notebook to a new release without rebuilding it. "python -m capture.update <release>"
# (the upgraded app must be running). Captures the new release's evidence, pairs it with the previous
# release's, settles every fact that was current (carried, retired or held; see pairing.decide), asks the
# model for statements only about changed or new rows, and makes the new release current. A live fact is carried when
# its saved check, replayed, gives the same observations; when they differ a model session says whether the behaviour
# is the same (carry), different (retire) or unsure (hold).
# Reads: the notebook, the Gitea checkout (git, and codegraph for who calls what), the running app.
# Writes: new evidence rows (old ones are never overwritten), fact updates, and meta (current_release and
# update_stats:<release>, the counts and model cost next to the first build's).
import json
import shutil
import sqlite3
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from agents import run_agent
from brain import db, gitsrc, live, vocab
from capture import code, docs, facts, gofuncs, issues, links, pairing, screens, tests
from capture.nodes import locator_path

COUNTED_SOURCES = ("doc", "ui", "code", "test", "issue")
FACT_SOURCES = ("doc", "ui", "code", "test")
CAPTURE_STEPS = (docs, code, tests, issues, screens)
CALLERS_LIMIT = "200"
BEHAVIOUR_PROMPT = Path(__file__).resolve().parent.parent / "agents" / "same_behaviour.md"
BEHAVIOUR_CHARS = 4000
BEHAVIOUR_VERDICTS = {"same behaviour": "same", "different behaviour": "different", "unsure": "unsure"}
Judge = Callable[[str, str], str]


def find_callers(path: str, name: str) -> set[tuple[str, str]]:
    """(file, function) of everything that calls this function, from the CodeGraph index of the checkout."""
    done = subprocess.run([shutil.which("codegraph") or "codegraph", "callers", "-p", str(gitsrc.SOURCE_REPO), "-f", path,
                           "-l", CALLERS_LIMIT, "-j", name], capture_output=True, text=True, encoding="utf-8", check=False)
    if done.returncode != 0:
        raise RuntimeError(f"codegraph callers {name} failed: {done.stderr[-300:]}")
    if "not found" in done.stdout[:80]:  # CodeGraph answers in plain text when the index has no such symbol
        return set()
    definitions = json.loads(done.stdout).get("definitions", [])
    return {(c["filePath"], c["name"].rsplit(".", 1)[-1]) for d in definitions for c in d.get("callers", [])}


def changed_functions(code_pairs: dict[str, Any]) -> set[tuple[str, str]]:
    """Captured functions whose text changed or that are gone."""
    rows = [old for old, _ in code_pairs["changed"]] + code_pairs["gone"]
    return {pairing.code_key(r) for r in rows if gofuncs.func_name(r["text"])}  # cited excerpts and label sets are not functions


def judge_behaviour(conn: sqlite3.Connection, release: str, old: str, new: str, ask: Callable[..., dict[str, Any]]) -> str:
    """One no-tools session says whether two differing observation sets show the same behaviour: "same", "different"
    or "unsure" (also when the session fails or answers unreadably). Its cost is counted with the update's model work,
    only when the reply was readable."""
    message = json.dumps({"intent": old.partition("\n")[0], "before": old[:BEHAVIOUR_CHARS], "after": new[:BEHAVIOUR_CHARS]})
    try:
        result = ask(BEHAVIOUR_PROMPT.read_text(encoding="utf-8"), message)
        reply = result["final_text"]
        verdict = BEHAVIOUR_VERDICTS[str(json.loads(reply[reply.find("{"):reply.rfind("}") + 1])["verdict"]).strip().lower()]
    except (RuntimeError, OSError, ValueError, KeyError, TypeError, AttributeError):
        return "unsure"
    for name, amount in (("calls", 1), ("tokens", result["tokens"]), ("seconds", result["seconds"])):
        facts.bump(conn, f"facts_{name}:{release}", amount)
    return verdict


def replay_verdict(conn: sqlite3.Connection, evidence: dict[str, Any], replay: Callable[..., dict[str, Any]], judge: Judge) -> str:
    """Replay a saved procedure on the new app. "equal": the masked observations match. Otherwise the judge decides:
    "same", "different" or "unsure". "failed": the replay could not run."""
    result = replay(conn, int(evidence["locator"].partition(":")[2]))
    row = db.get_evidence(conn, result["evidence_id"]) if result.get("ok") and "evidence_id" in result else None
    if row is None:
        return "failed"
    if pairing.same_observations(evidence["text"], row["text"]):
        return "equal"
    return judge(evidence["text"], row["text"])


def live_outcome(conn: sqlite3.Connection, evidence: dict[str, Any], release: str, replay: Callable[..., dict[str, Any]],
                 read_file: Callable[[str, str], str | None], replayed: dict[int, str], judge: Judge) -> tuple[str, str | None]:
    """(outcome, retire reason) for a fact learned live. A saved procedure run is replayed once (equal or same behaviour
    carries it, different behaviour retires it, unsure or a replay that could not run holds it); a cited code excerpt
    is looked up again."""
    if evidence["source"] == "live":
        procedure_id = int(evidence["locator"].partition(":")[2])
        if procedure_id not in replayed:
            replayed[procedure_id] = replay_verdict(conn, evidence, replay, judge)
        return {"equal": ("carried", None), "same": ("carried", None), "different": ("retired", "changed"),
                "unsure": ("held", None), "failed": ("held", None)}[replayed[procedure_id]]
    if evidence["source"] == "code":
        file_text = read_file(release, locator_path(evidence["locator"]))
        if file_text is None:
            return "retired", "gone"
        return ("carried", None) if pairing.excerpt_present(evidence["text"], file_text) else ("retired", "changed")
    raise ValueError(f"cannot re-check a live fact resting on {evidence['source']} evidence")


def settle_facts(conn: sqlite3.Connection, previous: str, release: str, new_index: dict[str, dict[str, Any]],
                 callers_of_changed: set[tuple[str, str]], replay: Callable[..., dict[str, Any]],
                 read_file: Callable[[str, str], str | None], judge: Judge) -> Counter[str]:
    """Give every fact that was current at the previous release one outcome and apply it. Retired facts are also
    counted by reason: retired_changed (the evidence changed) or retired_gone (the evidence no longer exists)."""
    counts: Counter[str] = Counter()
    replayed: dict[int, str] = {}
    for fact in db.all_facts(conn):
        if fact["last_verified"] != previous or fact["status"] not in ("active", "not_found"):
            continue
        evidence = db.get_evidence(conn, fact["evidence_id"])
        if fact["origin"] == "live":
            outcome, reason = live_outcome(conn, evidence, release, replay, read_file, replayed, judge)
        else:
            counterpart = new_index.get(evidence["source"], {}).get(pairing.identity(evidence))
            outcome = pairing.decide(fact, evidence, counterpart, callers_of_changed)
            reason = "gone" if counterpart is None else "changed"
        if outcome == "carried":
            db.carry_fact(conn, fact["id"], release)
        elif outcome == "retired":
            db.retire_fact(conn, fact["id"], release)
            counts[f"retired_{reason}"] += 1
        counts["carried_human" if outcome == "carried" and fact["origin"] == "human" else outcome] += 1
        if fact["origin"] == "live":
            counts[f"live_{outcome}"] += 1
    counts["procedures_replayed"] = len(replayed)
    for verdict in ("equal", "same", "different", "unsure", "failed"):
        counts[f"replays_{verdict}"] = sum(v == verdict for v in replayed.values())
    return counts


def rows_by_source(conn: sqlite3.Connection, release: str) -> dict[str, list[dict[str, Any]]]:
    return {source: db.list_evidence(conn, source, release) for source in COUNTED_SOURCES}


def tally(pairs: dict[str, dict[str, Any]]) -> dict[str, dict[str, int]]:
    return {s: {"unchanged": len(p["unchanged"]), "changed": len(p["changed"]), "new": len(p["new"]), "gone": len(p["gone"])}
            for s, p in pairs.items()}


def model_numbers(conn: sqlite3.Connection, release: str) -> dict[str, float]:
    return {name: float(db.meta_get(conn, f"facts_{name}:{release}") or 0) for name in ("calls", "tokens", "seconds")}


def capture_new_release(conn: sqlite3.Connection, release: str) -> None:
    """Capture the new release's evidence with the same steps as the first build (old rows stay as they are)."""
    for step in CAPTURE_STEPS:
        step.capture(conn, release)
        conn.commit()


def pair_evidence(conn: sqlite3.Connection, previous: str, release: str) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    """Pair each source's previous rows with the new ones; returns the pairings and the new rows."""
    old, fresh = rows_by_source(conn, previous), rows_by_source(conn, release)
    return {s: pairing.pair_rows(old[s], fresh[s]) for s in COUNTED_SOURCES}, fresh


def changed_or_new_ids(pairs: dict[str, dict[str, Any]]) -> set[int]:
    """Ids of the new rows (of the sources that feed facts) that are changed or have no earlier counterpart."""
    ids: set[int] = set()
    for source in FACT_SOURCES:
        ids |= {new["id"] for _, new in pairs[source]["changed"]} | {row["id"] for row in pairs[source]["new"]}
    return ids


def callers_of_changed_code(pairs: dict[str, dict[str, Any]], callers: Callable[[str, str], set[tuple[str, str]]]) -> set[tuple[str, str]]:
    """Every captured function that calls a function that changed or was removed."""
    found: set[tuple[str, str]] = set()
    for path, name in changed_functions(pairs["code"]):
        found |= callers(path, name)
    return found


def mark_unchanged_rows_done(conn: sqlite3.Connection, release: str, pairs: dict[str, dict[str, Any]]) -> None:
    """Unchanged rows already have their facts, so the facts step must not send them to the model."""
    for source in FACT_SOURCES:
        for _, new_row in pairs[source]["unchanged"]:
            db.meta_set(conn, f"facts_done:{release}:{new_row['id']}", "1")


def record_stats(conn: sqlite3.Connection, previous: str, release: str, pairs: dict[str, dict[str, Any]], outcomes: Counter[str]) -> dict[str, Any]:
    """Store and return the counts and model cost, next to the first build's."""
    new_facts = sum(f["valid_from"] == release for f in db.all_facts(conn))
    stats = {"previous": previous, "rows": tally(pairs), "facts": {**outcomes, "new": new_facts},
             "model": model_numbers(conn, release), "first_build_model": model_numbers(conn, previous)}
    db.meta_set(conn, f"update_stats:{release}", json.dumps(stats))
    return stats


def update(conn: sqlite3.Connection, release: str, replay: Callable[..., dict[str, Any]] = live.replay,
           read_file: Callable[[str, str], str | None] = gitsrc.read_file, callers: Callable[[str, str], set[tuple[str, str]]] = find_callers,
           ask: Callable[..., dict[str, Any]] = run_agent.session) -> dict[str, Any]:
    previous = db.current_release(conn)
    if vocab.RELEASES.index(release) <= vocab.RELEASES.index(previous):
        raise SystemExit(f"{release} is not newer than the current release {previous}")
    capture_new_release(conn, release)  # 1. new evidence
    pairs, fresh = pair_evidence(conn, previous, release)  # 2. which rows are unchanged, changed, new, gone
    links.capture(conn, release, changed_or_new_ids(pairs))  # 3. link facts only for changed and new rows
    held_callers = callers_of_changed_code(pairs, callers)  # 4. unchanged code that calls changed code
    new_index = {source: pairing.index_rows(rows) for source, rows in fresh.items()}
    outcomes = settle_facts(conn, previous, release, new_index, held_callers, replay, read_file,
                            lambda old, new: judge_behaviour(conn, release, old, new, ask))  # 5. carried, retired, held
    mark_unchanged_rows_done(conn, release, pairs)
    conn.commit()
    facts.capture(conn, release, ask)  # 6. model statements for changed and new rows only
    db.meta_set(conn, "current_release", release)
    stats = record_stats(conn, previous, release, pairs, outcomes)
    conn.commit()
    return stats


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in vocab.RELEASES:
        raise SystemExit(f"usage: python -m capture.update <release>   (one of {', '.join(vocab.RELEASES)})")
    print(json.dumps(update(db.connect(), sys.argv[1]), indent=2))


if __name__ == "__main__":
    main()

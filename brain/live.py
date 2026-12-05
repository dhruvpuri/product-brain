# What it does: the "try" command's engine. Runs one investigation snippet against the running app in a
# separate process (with a time limit), returns what it observed plus a screenshot path, and keeps a
# successful run: the observations as live evidence and the snippet as a replayable procedure.
# Reads: sources/live-app.json (which app is running, its token and login), the snippet text, saved procedures.
# Writes: a screenshot under work/screens/, and live evidence and a procedure row (the snippet text) in the notebook.
import json
import sqlite3
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

from brain import db, switches

ROOT = Path(__file__).resolve().parent.parent
APP_FILE = ROOT / "sources" / "live-app.json"
SCREENS = ROOT / "work" / "screens"
TIMEOUT_SECONDS = 120


def load_app() -> dict[str, str]:
    if not APP_FILE.exists():
        raise switches.Refused("no running app: start one with python -m setup.gitea start <release> first")
    return json.loads(APP_FILE.read_text())


def parse_child_output(stdout: str) -> dict[str, Any]:
    """The child prints its result as the last line; anything before it is browser noise."""
    lines = [line for line in stdout.strip().splitlines() if line.strip()]
    if not lines:
        raise ValueError("the snippet process printed nothing")
    return json.loads(lines[-1])


def store_run(conn: sqlite3.Connection, intent: str, snippet: str, result: dict[str, Any], procedure_id: int | None) -> dict[str, int]:
    """Keep a successful run: save (or re-count) the procedure, and store the observations as live evidence."""
    release = result["release"]
    if procedure_id is None:
        procedure_id = db.save_procedure(conn, intent, snippet, release)
    else:
        db.count_use(conn, procedure_id, release)
    text = intent + "\n" + json.dumps(result["observations"], indent=2, default=str)
    shot = Path(result["screenshot"]).relative_to(ROOT).as_posix() if result["screenshot"] else None
    evidence_id = db.add_evidence(conn, "live", f"procedure:{procedure_id}", release, text, shot)
    return {"evidence_id": evidence_id, "procedure_id": procedure_id}


def run_in_child(intent: str, snippet: str) -> dict[str, Any]:
    app = load_app()
    SCREENS.mkdir(parents=True, exist_ok=True)
    screenshot = SCREENS / f"{uuid.uuid4().hex[:10]}.png"
    request = json.dumps({"app": app, "snippet": snippet, "screenshot": str(screenshot)})
    try:
        done = subprocess.run([sys.executable, "-m", "brain.live_child"], input=request, capture_output=True,
                              text=True, timeout=TIMEOUT_SECONDS, cwd=ROOT, check=False)
    except subprocess.TimeoutExpired:
        return {"intent": intent, "ok": False, "error": f"timed out after {TIMEOUT_SECONDS}s", "observations": {}, "screenshot": None}
    try:
        outcome = parse_child_output(done.stdout)
    except ValueError:
        return {"intent": intent, "ok": False, "error": done.stderr.strip()[-1500:], "observations": {}, "screenshot": None}
    return {"intent": intent, **outcome, "release": app["release"], "screenshot": str(screenshot) if screenshot.exists() else None}


def try_snippet(conn: sqlite3.Connection, intent: str, snippet: str, procedure_id: int | None = None) -> dict[str, Any]:
    result = run_in_child(intent, snippet)
    if result["ok"]:
        result.update(store_run(conn, intent, snippet, result, procedure_id))
    return result


def replay(conn: sqlite3.Connection, procedure_id: int) -> dict[str, Any]:
    procedure = db.find_procedure(conn, procedure_id)
    if procedure is None:
        raise switches.Refused(f"procedure {procedure_id} does not exist")
    return try_snippet(conn, procedure["intent"], procedure["script"], procedure_id)

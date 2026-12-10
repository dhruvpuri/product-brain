# What it does: starts one non-interactive Claude session (the one function every model call in the project
# goes through) and, from the command line, logs a run to a JSON file.
# Reads: a system prompt, a message (sent on stdin) and the session's event stream.
# Writes: nothing itself; the command line writes runs/<time>.json (final text, turns, tokens, reported cost,
# seconds, and every command the session ran with its output).
# Usage: python agents/run_agent.py --prompt-file F --question Q --allow "python -m brain"
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
MODEL = "claude-haiku-5-5"
OUTPUT_CHARS = 3000  # how much of each command's output is kept in the log


def build_command(system_prompt: str, prefixes: list[str] | None, budget_usd: float | None = None, model: str = MODEL) -> list[str]:
    """The claude command line. No prefixes means no tools at all; otherwise only Bash, limited to those prefixes.
    A budget becomes --max-budget-usd, which stops the session when it has spent that much."""
    command = ["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose",
               "--system-prompt", system_prompt, "--setting-sources", "", "--strict-mcp-config",
               "--disable-slash-commands", "--no-session-persistence"]
    if budget_usd is not None:
        command += ["--max-budget-usd", str(budget_usd)]
    if not prefixes:
        return command + ["--tools", ""]
    return command + ["--tools", "Bash", "--allowedTools", ",".join(f"Bash({prefix} *)" for prefix in prefixes)]


def result_text(content: Any) -> str:
    if isinstance(content, list):
        return "".join(block.get("text", "") for block in content if isinstance(block, dict))
    return str(content or "")


def total_tokens(usage: dict[str, Any] | None) -> int:
    keys = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    return sum((usage or {}).get(key) or 0 for key in keys)


def parse_stream(stream: str, partial: bool = False) -> dict[str, Any]:
    """Turn the session's JSON-lines event stream into the fields we log (partial: the stream was cut off)."""
    commands: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    final: dict[str, Any] = {}
    for line in stream.splitlines():
        if not line.strip():
            continue
        event = json.loads(line)
        message = event.get("message")
        content = message.get("content", []) if isinstance(message, dict) else []
        if event["type"] == "assistant":
            for block in content:
                if block.get("type") == "tool_use" and block["name"] == "Bash":
                    entry = {"command": block["input"]["command"], "error": False, "output": ""}
                    commands.append(entry)
                    by_id[block["id"]] = entry
        elif event["type"] == "user" and isinstance(content, list):
            for block in content:
                if block.get("type") == "tool_result" and block.get("tool_use_id") in by_id:
                    by_id[block["tool_use_id"]]["error"] = bool(block.get("is_error"))
                    by_id[block["tool_use_id"]]["output"] = result_text(block.get("content"))[:OUTPUT_CHARS]
        elif event["type"] == "result":
            final = event
    if not final and not partial:
        raise ValueError("the session ended without a result event")
    return {"final_text": final.get("result", ""), "turns": final.get("num_turns"), "usage": final.get("usage"),
            "tokens": total_tokens(final.get("usage")), "cost_usd": final.get("total_cost_usd"),
            "is_error": final.get("is_error"), "commands": commands}


def session(system_prompt: str, message: str, prefixes: list[str] | None = None, timeout: int | None = None,
            budget_usd: float | None = None, model: str = MODEL) -> dict[str, Any]:
    """Run one session and return its parsed log plus seconds and timed_out. The project's Python is first on PATH."""
    separator = ";" if sys.platform == "win32" else ":"
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{separator}{os.environ['PATH']}"}
    started = time.time()
    try:
        done = subprocess.run(build_command(system_prompt, prefixes, budget_usd, model), input=message, capture_output=True, text=True,
                              encoding="utf-8", cwd=ROOT, env=env, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as expired:
        stream = expired.stdout.decode("utf-8", "replace") if isinstance(expired.stdout, bytes) else (expired.stdout or "")
        return {**parse_stream(stream, partial=True), "seconds": round(time.time() - started, 1), "timed_out": True}
    try:
        parsed = parse_stream(done.stdout)
    except ValueError as err:
        raise RuntimeError(f"{err}: {done.stderr[-500:]}") from err
    return {**parsed, "seconds": round(time.time() - started, 1), "timed_out": False}


def json_object(text: str) -> Any:
    """The JSON object inside a model reply, which may have a code fence or words around it."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("the reply holds no JSON object")
    return json.loads(text[start:end + 1])


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt-file", type=Path, required=True)
    parser.add_argument("--question", required=True)
    parser.add_argument("--allow", action="append", required=True, help="allowed command prefix, repeatable")
    args = parser.parse_args()
    log = {"question": args.question, "prompt_file": str(args.prompt_file), "allowed": args.allow, "model": MODEL,
           **session(args.prompt_file.read_text(encoding="utf-8"), args.question, args.allow)}
    RUNS.mkdir(exist_ok=True)
    path = RUNS / f"{time.strftime('%Y%m%d-%H%M%S')}.json"
    path.write_text(json.dumps(log, indent=2))
    print(path)


if __name__ == "__main__":
    main()

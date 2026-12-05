# What it does: runs inside the separate process that "try" starts. Opens a browser, logs in, makes a fresh
# throwaway organization and repository in it, runs the investigation snippet against it and takes a final screenshot.
# Reads: one JSON object on stdin ({app, snippet, screenshot}). Writes: the screenshot file, and one JSON
# result line on stdout ({ok, observations, error, repo}).
# The snippet runs with a reduced set of builtins (no import, open, eval, exec, compile, input) and gets
# json, re and time ready-made. This guards against accidents in model-written code; it is not a sandbox.
import builtins
import json
import re
import sys
import time
import traceback
import uuid
from typing import Any, Callable

from playwright.sync_api import sync_playwright

REMOVED_BUILTINS = ("__import__", "open", "eval", "exec", "compile", "input")
SAFE_BUILTINS = {name: value for name, value in vars(builtins).items() if name not in REMOVED_BUILTINS}


def run_snippet(snippet: str, names: dict[str, Any]) -> tuple[dict[str, Any], str | None]:
    """Execute the snippet with the given names plus observe(); return what it observed and any error."""
    observations: dict[str, Any] = {}

    def observe(name: str, value: Any) -> None:
        observations[name] = value

    scope = {"__builtins__": SAFE_BUILTINS, "json": json, "re": re, "time": time, **names, "observe": observe}
    try:
        exec(compile(snippet, "<snippet>", "exec"), scope)
    except Exception:
        return observations, traceback.format_exc(limit=-3)
    return observations, None


def login(page: Any, app: dict[str, str]) -> None:
    page.goto(f"{app['base_url']}/user/login")
    page.fill("#user_name", app["username"])
    page.fill("#password", app["password"])
    page.click("form[action$='/user/login'] button.ui.primary.button")
    page.wait_for_load_state()


def throwaway_name() -> str:
    return f"try-{uuid.uuid4().hex[:8]}"  # the pattern the update step masks when it compares two runs


def make_org(api: Any) -> str:
    """A fresh organization, so organization labels made by earlier runs are never visible to this one."""
    name = throwaway_name()
    reply = api.post("/api/v1/orgs", data={"username": name, "visibility": "public"})
    if not reply.ok:
        raise RuntimeError(f"could not create throwaway organization: {reply.status} {reply.text()}")
    return name


def make_repo(api: Any, org: str) -> str:
    name = throwaway_name()
    reply = api.post(f"/api/v1/orgs/{org}/repos", data={"name": name})
    if not reply.ok:
        raise RuntimeError(f"could not create throwaway repo: {reply.status} {reply.text()}")
    return f"{org}/{name}"


def main(read_request: Callable[[], str] = sys.stdin.read) -> None:
    request = json.loads(read_request())
    app = request["app"]
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        api = pw.request.new_context(base_url=app["base_url"], extra_http_headers={"Authorization": f"token {app['token']}"})
        login(page, app)
        org = make_org(api)
        repo = make_repo(api, org)
        names = {"page": page, "api": api, "repo": repo, "org": org, "base_url": app["base_url"]}
        observations, error = run_snippet(request["snippet"], names)
        page.screenshot(path=request["screenshot"], full_page=True)
        browser.close()
    print(json.dumps({"ok": error is None, "observations": observations, "error": error, "repo": repo}, default=str))


if __name__ == "__main__":
    main()

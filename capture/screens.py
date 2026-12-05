# What it does: visits five label pages of the running seeded app, saving a full-page screenshot of each and
# the page's visible text as evidence.
# Reads: sources/live-app.json (the running app). Writes: evidence/screens/<release>/<name>.png, evidence rows
# of source "ui" (locator = address path + "#" + short name, file = the screenshot) and a "screen" node per page.
import json
import sqlite3
from pathlib import Path
from typing import Any, Callable, NamedTuple

from playwright.sync_api import sync_playwright

from brain import db, live_child
from capture import common
from capture.nodes import SCREEN_PATTERNS

ROOT = Path(__file__).resolve().parent.parent
APP_FILE = ROOT / "sources" / "live-app.json"
SCREENS = ROOT / "evidence" / "screens"
VISIBLE_TEXT = "div.page-content"  # the page body, without the footer's per-request timings
SEED_ISSUE = 3  # "Has labels A and B" in the seeded repository


class Screen(NamedTuple):
    name: str
    pattern: str  # the page's address pattern, used as the screen node's name
    path: str
    open_popup: Callable[[Any], None] | None
    popup_text: str | None = None  # selector of a popup that sits outside the page body, read as well


def open_new_label_form(page: Any) -> None:
    page.click("button.new-label")
    page.wait_for_selector("#issue-label-edit-modal input.label-name-input", state="visible")


def open_label_picker(page: Any) -> None:
    page.click(".issue-sidebar-combo:has(input[name=label_ids]) .ui.dropdown")
    page.wait_for_selector(".issue-sidebar-combo:has(input[name=label_ids]) .menu", state="visible")


def open_label_filter(page: Any) -> None:
    page.click(".label-filter")
    page.wait_for_selector(".label-filter .menu", state="visible")


def screens(app: dict[str, str]) -> list[Screen]:
    repo, org = app["repo"], app["org"]
    pattern = SCREEN_PATTERNS
    return [
        Screen("repo-labels", pattern["repo-labels"], f"/{repo}/labels", None),
        Screen("new-label-form", pattern["new-label-form"], f"/{repo}/labels", open_new_label_form, "#issue-label-edit-modal"),
        Screen("org-labels", pattern["org-labels"], f"/org/{org}/settings/labels", None),
        Screen("issue-label-picker", pattern["issue-label-picker"], f"/{repo}/issues/{SEED_ISSUE}", open_label_picker),
        Screen("issue-list-label-filter", pattern["issue-list-label-filter"], f"/{repo}/issues", open_label_filter),
    ]


def capture(conn: sqlite3.Connection, release: str) -> int:
    if not APP_FILE.exists():
        raise SystemExit("no running app: start and seed one with python -m setup.gitea first")
    app = json.loads(APP_FILE.read_text())
    if app["release"] != release:
        raise SystemExit(f"the running app is {app['release']}, not {release}")
    folder = SCREENS / release
    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        live_child.login(page, app)
        for screen in screens(app):
            page.goto(app["base_url"] + screen.path)
            page.wait_for_selector(VISIBLE_TEXT)
            page.wait_for_timeout(1000)
            if screen.open_popup:
                screen.open_popup(page)
                page.wait_for_timeout(500)
            shot = folder / f"{screen.name}.png"
            page.screenshot(path=str(shot), full_page=True)
            text = page.locator(VISIBLE_TEXT).inner_text()
            if screen.popup_text:
                text += "\n" + page.locator(screen.popup_text).inner_text()
            db.add_evidence(conn, "ui", f"{screen.path}#{screen.name}", release, text, shot.relative_to(ROOT).as_posix())
            db.get_or_create_node(conn, "screen", screen.pattern)
        browser.close()
    return len(screens(app))


if __name__ == "__main__":
    common.run_cli(capture)

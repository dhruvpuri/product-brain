# What it does: captures GitHub issues and pull requests about labels as evidence.
# Reads: the GitHub REST API (token in GITHUB_TOKEN), eval/heldout_issues.json (numbers that must never be
# stored), and git log between the previous release and this one. Writes: evidence rows of source "issue" and an
# "issue" or "pull" node per item.
# Selection, in this order, without repeats:
#   (a) every issue of go-gitea/gitea with "label" in the title;
#   (b) issues labelled type/bug that mention "label" in the title or body, only when that search finds
#       BUG_SEARCH_MAX or fewer (otherwise skipped, and the number is printed);
#   (c) when the release has a previous one: pull requests named in commit subjects that touch label files
#       between the previous release and this one (so the first release has issues only).
import json
import os
import re
import sqlite3
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from brain import db, gitsrc, vocab
from capture import common

API = "https://api.github.com"
REPO = "go-gitea/gitea"
SEARCH_PAGE = 100
SEARCH_CAP = 1000  # the search API returns at most this many results per query
SEARCH_PAUSE = 2.5  # seconds between searches; the limit is 30 a minute
BUG_SEARCH_MAX = 800
TEXT_LIMIT = 6000
TRUSTED_COMMENTERS = ("MEMBER", "OWNER", "CONTRIBUTOR")
HELDOUT_FILE = Path(__file__).resolve().parent.parent / "eval" / "heldout_issues.json"
PR_IN_SUBJECT = re.compile(r"\(#(\d+)\)")
TITLE_SEARCH = f"repo:{REPO} is:issue label in:title"
BUG_SEARCH = f"repo:{REPO} is:issue label:type/bug label in:title,body"


def github(path: str) -> Any:
    if "GITHUB_TOKEN" not in os.environ:
        raise SystemExit("the tracker step needs a GitHub token in GITHUB_TOKEN")
    request = urllib.request.Request(API + path, headers={
        "Authorization": f"token {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json", "User-Agent": "brain-capture"})
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def search_page(query: str, page: int) -> dict[str, Any]:
    time.sleep(SEARCH_PAUSE)
    return github(f"/search/issues?q={urllib.parse.quote_plus(query)}&sort=updated&order=desc&per_page={SEARCH_PAGE}&page={page}")


def search_all(query: str, first: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Every result of a search, up to the API's cap. `first` is page 1 when the caller already fetched it."""
    reply = first or search_page(query, 1)
    found = list(reply["items"])
    pages = (min(reply["total_count"], SEARCH_CAP) + SEARCH_PAGE - 1) // SEARCH_PAGE
    for page in range(2, pages + 1):
        found += search_page(query, page)["items"]
    return found


def mentions(text: str, numbers: list[int]) -> bool:
    return bool(re.search(r"\b(?:%s)\b" % "|".join(map(str, numbers)), text))


def pr_numbers(subjects: list[str]) -> list[int]:
    return [int(m[1]) for subject in subjects for m in PR_IN_SUBJECT.finditer(subject)]


def format_item(item: dict[str, Any], is_pull: bool, comments: list[dict[str, Any]]) -> str:
    labels = ", ".join(label["name"] for label in item.get("labels", []))
    lines = [f"{'Pull request' if is_pull else 'Issue'} #{item['number']}: {item['title']}", f"State: {item['state']}",
             f"Labels: {labels}", "", item.get("body") or ""]
    lines += [f"\nComment by {c['user']['login']} ({c['author_association']}):\n{c['body']}" for c in comments]
    return "\n".join(lines)[:TEXT_LIMIT]


def trusted_comments(number: int, heldout: list[int]) -> list[dict[str, Any]]:
    comments = github(f"/repos/{REPO}/issues/{number}/comments?per_page=100")
    return [c for c in comments if c["author_association"] in TRUSTED_COMMENTERS and not mentions(c["body"] or "", heldout)]


def label_file_pr_numbers(release: str) -> list[int]:
    earlier = vocab.RELEASES.index(release) - 1
    if earlier < 0:
        return []
    done = gitsrc.git("log", f"{vocab.RELEASES[earlier]}..{release}", "--format=%s", "--", ":(glob,icase)**/*label*")
    return pr_numbers(done.stdout.splitlines())


def selection(release: str) -> list[tuple[str, dict[str, Any]]]:
    """(group, item) for groups "title", "bug" and "git-log"."""
    chosen = [("title", item) for item in search_all(TITLE_SEARCH)]
    first = search_page(BUG_SEARCH, 1)
    print(f"bug search reports {first['total_count']} issues", end="; ")
    if first["total_count"] <= BUG_SEARCH_MAX:
        chosen += [("bug", item) for item in search_all(BUG_SEARCH, first)]
    else:
        print(f"more than {BUG_SEARCH_MAX}, so skipped", end="; ")
    return chosen + [("git-log", github(f"/repos/{REPO}/pulls/{n}")) for n in label_file_pr_numbers(release)]


def capture(conn: sqlite3.Connection, release: str) -> int:
    heldout = json.loads(HELDOUT_FILE.read_text())
    seen: set[int] = set()
    per_group: dict[str, int] = {}
    for group, item in selection(release):
        number = item["number"]
        if number in seen or number in heldout or mentions(f"{item['title']} {item.get('body') or ''}", heldout):
            continue
        seen.add(number)
        is_pull = group == "git-log" or "pull_request" in item
        text = format_item(item, is_pull, trusted_comments(number, heldout))
        db.add_evidence(conn, "issue", f"#{number}", release, text)
        db.get_or_create_node(conn, "pull" if is_pull else "issue", f"#{number}")
        per_group[group] = per_group.get(group, 0) + 1
    print(f"rows per group: {per_group}")
    return len(seen)


if __name__ == "__main__":
    common.run_cli(capture)

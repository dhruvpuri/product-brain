# What it does: captures documentation as evidence: the labels documentation page (by heading), the API
# reference operations about labels, and the changelog entries that mention labels.
# Reads: evidence/docs/labels.md (a saved copy of the page text, UTF-8; the first line says where it came from
# and when, because no fetchable Markdown source was found), and from the Gitea checkout at the release: the swagger JSON and CHANGELOG.md.
# Writes: evidence rows of source "doc".
import json
import re
import sqlite3
from pathlib import Path

from brain import db, gitsrc
from capture import api_reference, changelog, common

DOCS_LOCATOR = "docs.gitea.com/usage/issues-prs/labels"
SAVED_PAGE = Path(__file__).resolve().parent.parent / "evidence" / "docs" / "labels.md"
SWAGGER_PATH = "templates/swagger/v1-swagger.generated.json"
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
SECTION_LINK = re.compile(r"^\[Section titled .*\]\(#.*\)$")  # page chrome that repeats each heading


def slug(heading: str) -> str:
    return re.sub(r"[^\w\s-]", "", heading.lower()).strip().replace(" ", "-")


def split_headings(markdown: str) -> list[tuple[str, str]]:
    """(anchor, text) per heading section; the text starts with the heading line. Fenced code is not scanned."""
    lines = [line for line in markdown.splitlines() if not SECTION_LINK.match(line)]
    sections: list[list[str]] = []
    fenced = False
    for line in lines:
        fenced ^= line.lstrip().startswith("```")
        if not fenced and HEADING.match(line):
            sections.append([line])
        elif sections:
            sections[-1].append(line)
    anchors: dict[str, int] = {}
    result = []
    for section in sections:
        anchor = slug(HEADING.match(section[0])[2])
        anchors[anchor] = anchors.get(anchor, 0) + 1
        result.append((anchor if anchors[anchor] == 1 else f"{anchor}-{anchors[anchor] - 1}", "\n".join(section).strip()))
    return result


def capture(conn: sqlite3.Connection, release: str) -> int:
    page = SAVED_PAGE.read_text(encoding="utf-8").split("\n", 1)[1]  # drop the source line
    rows = [(f"{DOCS_LOCATOR}#{anchor}", text) for anchor, text in split_headings(page)]
    rows += api_reference.operations(json.loads(gitsrc.read_file(release, SWAGGER_PATH) or "{}"))
    rows += changelog.entries(gitsrc.read_file(release, "CHANGELOG.md") or "")
    for locator, text in rows:
        db.add_evidence(conn, "doc", locator, release, text)
    return len(rows)


if __name__ == "__main__":
    common.run_cli(capture)

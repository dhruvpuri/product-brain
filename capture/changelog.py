# What it does: pulls the changelog entries that mention labels, grouped by version.
# Reads: the text of CHANGELOG.md. Writes: nothing.
import re

VERSION = re.compile(r"^## (\S+)")
CATEGORY = re.compile(r"^\* (.+)$")
ENTRY = re.compile(r"^\s+\* (.+)$")


def entries(changelog: str) -> list[tuple[str, str]]:
    """(locator, text) per version that has at least one entry mentioning labels."""
    found: dict[str, list[str]] = {}
    version = category = None
    for line in changelog.splitlines():
        if match := VERSION.match(line):
            version, category = match[1], None
        elif match := CATEGORY.match(line):
            category = match[1]
        elif (match := ENTRY.match(line)) and version and "label" in match[1].lower():
            found.setdefault(version, []).append(f"[{category}] {match[1]}")
    return [(f"CHANGELOG.md#{v}", f"Version {v}\n" + "\n".join(lines)) for v, lines in found.items()]

# What it does: the pure rules for moving the notebook to a new release: which old evidence row pairs with
# which new one, whether it changed, and what happens to a fact (carried, retired or held).
# Reads: evidence rows and facts passed in as dictionaries. Writes: nothing.
import re
from pathlib import PurePosixPath
from typing import Any

from capture import gofuncs
from capture.nodes import locator_path

REPO_NAME = re.compile(r"try-[0-9a-f]{8}")  # the throwaway organization and repository each "try" run makes
APP_ADDRESS = re.compile(r"http://127\.0\.0\.1:\d+")
LONG_DIGITS = re.compile(r"\d{6,}")  # time-based names; short ids are not masked, so a replay that differs only in ids goes to the judge
RELATIVE_TIME = re.compile(r"\b(?:(?:\d+|a|an)\s+(?:second|minute|hour|day|week|month|year)s?\s+ago|(?:just\s+)?now)\b", re.I)
CODE_SOURCES = ("code", "test")


def code_key(row: dict[str, Any]) -> tuple[str, str]:
    """(file path, bare function name) of a code or test row; methods lose their type."""
    path = locator_path(row["locator"])
    name = gofuncs.func_name(row["text"]) or PurePosixPath(path).stem
    return path, name.rsplit(".", 1)[-1]


def identity(row: dict[str, Any]) -> str:
    """What makes a row "the same thing" in two releases: code and test rows by "path:Name" (line numbers shift),
    every other row by its locator."""
    if row["source"] in CODE_SOURCES:
        path = locator_path(row["locator"])
        return f"{path}:{gofuncs.func_name(row['text']) or PurePosixPath(path).stem}"
    return row["locator"]


def index_rows(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """identity -> row; when two rows share an identity the earliest stored wins."""
    found: dict[str, dict[str, Any]] = {}
    for row in sorted(rows, key=lambda r: r["id"]):
        found.setdefault(identity(row), row)
    return found


def pair_rows(old: list[dict[str, Any]], new: list[dict[str, Any]]) -> dict[str, Any]:
    """Pair two releases' rows of one source: unchanged and changed pairs, rows gone, rows new."""
    old_index, new_index = index_rows(old), index_rows(new)
    result: dict[str, Any] = {"unchanged": [], "changed": [], "gone": [], "new": []}
    for key, old_row in old_index.items():
        new_row = new_index.get(key)
        if new_row is None:
            result["gone"].append(old_row)
        else:
            result["unchanged" if same_content(old_row, new_row) else "changed"].append((old_row, new_row))
    result["new"] = [row for key, row in new_index.items() if key not in old_index]
    return result


def decide(fact: dict[str, Any], evidence: dict[str, Any], counterpart: dict[str, Any] | None,
           callers_of_changed: set[tuple[str, str]]) -> str:
    """carried, retired or held, for a fact that was current at the previous release (origin build or human).
    callers_of_changed holds the (path, name) of captured functions that call a changed or removed function."""
    if fact["status"] == "not_found":
        return "held"  # looking has to be repeated
    if fact["origin"] == "human":
        return "carried"  # corrections stick
    if fact["origin"] != "build":
        raise ValueError("facts learned live are decided by replaying or re-reading, not by this rule")
    if counterpart is None or not same_content(evidence, counterpart):
        return "retired"
    if evidence["source"] == "code" and code_key(evidence) in callers_of_changed:
        return "held"  # the code is unchanged but something it calls is not
    return "carried"


def mask_observations(text: str) -> str:
    return LONG_DIGITS.sub("N", APP_ADDRESS.sub("http://APP", REPO_NAME.sub("try-REPO", text)))


def mask_relative_times(text: str) -> str:
    return RELATIVE_TIME.sub("TIME", text)


def same_content(old: dict[str, Any], new: dict[str, Any]) -> bool:
    """Equal evidence. Screen text is compared with relative times ("3 minutes ago") masked; stored text is unchanged."""
    if old["source"] == "ui":
        return mask_relative_times(old["text"]) == mask_relative_times(new["text"])
    return old["sha256"] == new["sha256"]


def same_observations(old: str, new: str) -> bool:
    return mask_observations(old) == mask_observations(new)


def excerpt_present(excerpt: str, file_text: str) -> bool:
    """True when the cited lines still appear, unchanged, in the file."""
    return excerpt.replace("\r\n", "\n") in file_text.replace("\r\n", "\n")

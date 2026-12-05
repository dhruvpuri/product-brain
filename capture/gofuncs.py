# What it does: splits Go source text into its top-level functions (plain text rules, no Go parser).
# Reads: source text. Writes: nothing.
# A function runs from its first doc-comment line to the closing brace in column 0; methods are named Type.Method.
import re
from typing import NamedTuple

FUNC_START = re.compile(r"^func\s+(?:\((?P<receiver>[^)]*)\)\s*)?(?P<name>[A-Za-z_]\w*)")
RECEIVER_TYPE = re.compile(r"\*?\s*(\w+)\s*(?:\[.*\])?\s*$")


class GoFunc(NamedTuple):
    name: str  # "Name" or "Type.Method"
    start: int  # 1-based, includes the doc comment
    end: int
    text: str


def qualified_name(match: re.Match[str]) -> str:
    receiver = match["receiver"]
    if not receiver:
        return match["name"]
    found = RECEIVER_TYPE.search(receiver)
    return f"{found[1] if found else receiver}.{match['name']}"


def func_name(text: str) -> str | None:
    """The name of the first function declared in the text."""
    for line in text.splitlines():
        match = FUNC_START.match(line)
        if match:
            return qualified_name(match)
    return None


def split_functions(source: str) -> list[GoFunc]:
    lines = source.splitlines()
    found: list[GoFunc] = []
    i = 0
    while i < len(lines):
        match = FUNC_START.match(lines[i])
        if not match:
            i += 1
            continue
        one_liner = "{" in lines[i] and lines[i].rstrip().endswith("}")
        end = i if one_liner else next((j for j in range(i + 1, len(lines)) if lines[j] == "}"), len(lines) - 1)
        start = i
        while start > 0 and lines[start - 1].startswith("//"):
            start -= 1
        found.append(GoFunc(qualified_name(match), start + 1, end + 1, "\n".join(lines[start:end + 1])))
        i = end + 1
    return found

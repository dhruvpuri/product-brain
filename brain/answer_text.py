# What it does: reads the text given to the "answer" command into the answer dictionary.
# Reads: JSON (starts with a brace), or plain lines. Writes: nothing.
# The plain form exists because the model session's shell refuses a command containing a brace followed by a quote,
# which every JSON object has. Lines are "key: value": status, feature, answer, question_for_human (once each),
# searched (once per item) and claim ("claim: text || cite cite || fact:ID", the last part optional: contradicts).
import json
import re
from typing import Any

LINE = re.compile(r"^(\w+):\s*(.*)$")
SINGLE_KEYS = ("status", "feature", "answer", "question_for_human")


def parse_claim(value: str) -> dict[str, Any]:
    parts = [part.strip() for part in value.split("||")]
    claim: dict[str, Any] = {"text": parts[0], "cites": [c for c in re.split(r"[\s,]+", parts[1]) if c] if len(parts) > 1 else []}
    if len(parts) > 2 and parts[2]:
        claim["contradicts"] = parts[2]
    return claim


def parse(text: str) -> dict[str, Any]:
    if text.lstrip().startswith("{"):
        return json.loads(text)
    answer: dict[str, Any] = {}
    claims: list[dict[str, Any]] = []
    searched: list[str] = []
    for line in text.splitlines():
        if not line.strip():
            continue
        match = LINE.match(line.strip())
        if not match:
            raise ValueError(f"cannot read the line {line[:60]!r}; each line must be key: value")
        key, value = match[1], match[2].strip()
        if key == "claim":
            claims.append(parse_claim(value))
        elif key == "searched":
            searched.append(value)
        elif key in SINGLE_KEYS:
            answer[key] = value
        else:
            raise ValueError(f"unknown key {key!r}; use status, feature, answer, claim, searched or question_for_human")
    if claims:
        answer["claims"] = claims
    if searched:
        answer["searched"] = searched
    return answer

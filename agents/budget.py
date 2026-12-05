# What it does: says whether one model run went over its stated budget.
# Reads: a run summary (output_tokens, cost_usd). Writes: nothing.
from typing import Any


def over_budget(summary: dict[str, Any], output_tokens: int, cost_usd: float) -> bool:
    return (summary.get("output_tokens") or 0) > output_tokens or (summary.get("cost_usd") or 0.0) > cost_usd

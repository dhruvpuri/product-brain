# What it does: reads the BRAIN_OFF environment variable and says which part of the brain is switched off.
# Reads: BRAIN_OFF (graph or live). Writes: nothing.
# graph turns off the facts command; live turns off try.
import os

SWITCHES = ("graph", "live")


class Refused(Exception):
    """A command was asked to do something a BRAIN_OFF switch or a rule forbids."""


def current() -> str:
    value = os.environ.get("BRAIN_OFF", "")
    if value and value not in SWITCHES:
        raise Refused(f"BRAIN_OFF must be one of {', '.join(SWITCHES)}, not {value!r}")
    return value


def require_on(part: str) -> None:
    if current() == part:
        raise Refused(f"disabled by BRAIN_OFF={part}")

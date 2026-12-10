# What it does: the shared way a capture file is run as "python -m capture.<name> <release>".
# Reads: the release on the command line. Writes: whatever the capture function stores, then commits it.
import sqlite3
import sys
from pathlib import Path
from typing import Callable

from brain import db, vocab


def run_cli(capture: Callable[[sqlite3.Connection, str], int], noun: str = "evidence rows") -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in vocab.RELEASES:
        raise SystemExit(f"usage: python -m capture.{Path(sys.argv[0]).stem} <release>   (one of {', '.join(vocab.RELEASES)})")
    conn = db.connect()
    written = capture(conn, sys.argv[1])
    conn.commit()
    print(f"{written} {noun} written")

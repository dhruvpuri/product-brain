# What it does: captures the label-related Go tests at a release: one evidence row per Test function.
# Reads: the Gitea checkout at the release tag. Writes: evidence rows of source "test" and a "test" node
# per function ("path:TestName").
import sqlite3

from brain import db, gitsrc
from capture import common, gofuncs


def is_label_test(path: str) -> bool:
    return path.endswith("_test.go") and "label" in path.lower()


def capture(conn: sqlite3.Connection, release: str) -> int:
    count = 0
    for path in filter(is_label_test, gitsrc.list_files(release)):
        for func in gofuncs.split_functions(gitsrc.read_file(release, path) or ""):
            if func.name.startswith("Test"):
                db.add_evidence(conn, "test", f"{path}:{func.start}-{func.end}", release, func.text)
                db.get_or_create_node(conn, "test", f"{path}:{func.name}")
                count += 1
    return count


if __name__ == "__main__":
    common.run_cli(capture)

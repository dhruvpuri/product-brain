# What it does: captures the label-related Go source at a release: one evidence row per top-level function,
# plus the predefined label sets (options/label/*), one row per file.
# Reads: the Gitea checkout at the release tag (git show; no checkout needed). Writes: evidence rows of
# source "code" and a "code" node per function ("path:Name") or label set ("path:FileName").
import sqlite3
from pathlib import PurePosixPath

from brain import db, gitsrc
from capture import common, gofuncs

CODE_DIRS = ("models/", "modules/", "routers/", "services/")
LABEL_SET_DIR = "options/label/"  # includes "Default", which has no extension at v28.0.0


def is_label_source(path: str) -> bool:
    return path.endswith(".go") and not path.endswith("_test.go") and path.startswith(CODE_DIRS) and "label" in path.lower()


def capture(conn: sqlite3.Connection, release: str) -> int:
    count = 0
    for path in gitsrc.list_files(release):
        text = gitsrc.read_file(release, path) if is_label_source(path) or path.startswith(LABEL_SET_DIR) else None
        if text is None:
            continue
        if path.startswith(LABEL_SET_DIR):
            parts = [(PurePosixPath(path).stem, 1, len(text.splitlines()), text)]
        else:
            parts = [(f.name, f.start, f.end, f.text) for f in gofuncs.split_functions(text)]
        for name, start, end, body in parts:
            db.add_evidence(conn, "code", f"{path}:{start}-{end}", release, body)
            db.get_or_create_node(conn, "code", f"{path}:{name}")
            count += 1
    return count


if __name__ == "__main__":
    common.run_cli(capture)

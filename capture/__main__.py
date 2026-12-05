# What it does: "python -m capture <release>" captures every source in order, marks the release as current,
# and records how long the whole build took.
# Reads: the sources (see the capture files); needs the seeded app running and GITHUB_TOKEN set.
# Writes: the notebook (evidence, nodes, facts) and meta: current_release and capture_seconds:<release>.
import sys
import time

from brain import db, vocab
from capture import code, docs, facts, issues, links, screens, tests

STEPS = (("docs", docs), ("code", code), ("tests", tests), ("links", links), ("issues", issues), ("screens", screens),
         ("facts", facts))


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in vocab.RELEASES:
        raise SystemExit(f"usage: python -m capture <release>   (one of {', '.join(vocab.RELEASES)})")
    release = sys.argv[1]
    conn = db.connect()
    started = time.time()
    for name, step in STEPS:
        count = step.capture(conn, release)
        conn.commit()
        print(f"{name}: {count}")
    seconds = round(time.time() - started)
    db.meta_set(conn, "current_release", release)
    db.meta_set(conn, f"capture_seconds:{release}", str(seconds))
    conn.commit()
    print(f"captured {release} in {seconds}s")


main()

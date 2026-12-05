# What it does: gets the Gitea source that capture and the answering agent read: a shallow clone at v28.0.0, tag v28.4.0
# fetched as well together with the commits between the two tags, and the CodeGraph index built inside it. Does nothing when sources/gitea exists.
# Reads: https://github.com/go-gitea/gitea.git. Writes: sources/gitea (including sources/gitea/.codegraph).
# Usage: python -m setup.source
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/go-gitea/gitea.git"
R1, R2 = "v28.0.0", "v28.4.0"


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def clone(target: Path) -> None:
    run(["git", "clone", "--depth", "1", "--branch", R1, REPO_URL, str(target)])
    run(["git", "-C", str(target), "fetch", "origin", f"--shallow-exclude={R1}", "tag", R2])


def build_index(target: Path) -> None:
    codegraph = shutil.which("codegraph")
    if not codegraph:
        raise SystemExit("codegraph is not installed or not on PATH")
    run([codegraph, "init", "-y", str(target)])


def main() -> None:
    target = ROOT / "sources" / "gitea"
    if target.exists():
        print(f"{target} already exists; nothing to do")
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    clone(target)
    build_index(target)
    print(f"source ready in {target}")


if __name__ == "__main__":
    sys.exit(main())

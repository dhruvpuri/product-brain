# What it does: reads files from the Gitea source checkout at a given release tag, without switching tags.
# Reads: sources/gitea (a git checkout with both release tags). Writes: nothing.
import subprocess
from pathlib import Path

SOURCE_REPO = Path(__file__).resolve().parent.parent / "sources" / "gitea"


def git(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(SOURCE_REPO), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False)


def read_file(release: str, path: str) -> str | None:
    """The file's text at that release, or None when it does not exist there."""
    done = git("show", f"{release}:{path}")
    return done.stdout if done.returncode == 0 else None


def list_files(release: str) -> list[str]:
    done = git("ls-tree", "-r", "--name-only", release)
    if done.returncode != 0:
        raise RuntimeError(f"cannot list files at {release}: {done.stderr}")
    return done.stdout.splitlines()

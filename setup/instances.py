# What it does: names the two local Gitea instances (release, port, data folder, binary) and runs the
# Gitea command line against one of them.
# Reads: the sources/ folder layout. Writes: nothing itself.
import platform
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"
BIN = SOURCES / "bin"
APP_FILE = SOURCES / "live-app.json"  # which running instance `brain try` talks to


class Instance(NamedTuple):
    release: str
    port: int
    work_dir: Path

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    @property
    def config(self) -> Path:
        return self.work_dir / "app.ini"

    @property
    def app_file(self) -> Path:
        """This instance's own copy of the address, token and login that sources/live-app.json points at."""
        return self.work_dir / "live-app.json"

    @property
    def pid_file(self) -> Path:
        return self.work_dir / "gitea.pid"


INSTANCES = {
    "v28.0.0": Instance("v28.0.0", 3201, SOURCES / "data-r1"),
    "v28.4.0": Instance("v28.4.0", 3202, SOURCES / "data-r2"),
}


def instance(release: str) -> Instance:
    if release not in INSTANCES:
        raise SystemExit(f"unknown release {release!r}; use one of {sorted(INSTANCES)}")
    return INSTANCES[release]


def asset_name(release: str) -> str:
    """The published file name for this machine, e.g. gitea-28.0.0-windows-amd64.exe."""
    version = release.removeprefix("v")
    arch = "arm64" if platform.machine().lower() in ("arm64", "aarch64") else "amd64"
    if sys.platform == "win32":
        return f"gitea-{version}-windows-{arch}.exe"
    if sys.platform == "darwin":
        return f"gitea-{version}-darwin-10.12-{arch}"
    return f"gitea-{version}-linux-{arch}"


def binary_path(release: str) -> Path:
    return BIN / asset_name(release)


def run_cli(release: str, *args: str) -> str:
    """Run a Gitea admin command against this release's data folder and return its output."""
    inst = instance(release)
    cmd = [str(binary_path(release)), "--config", str(inst.config), "--work-path", str(inst.work_dir), *args]
    done = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise RuntimeError(f"{' '.join(args)} failed: {done.stdout}{done.stderr}")
    return done.stdout.strip()

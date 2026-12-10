# What it does: downloads, starts, stops and upgrades local Gitea instances (and calls seed.py to fill one).
# Reads: sources/bin, sources/data-r1 and data-r2, the published download site.
# Writes: sources/bin (binaries), the data folders with their app.ini, gitea.pid and gitea.log.
# Usage: python -m setup.gitea download|start|stop|seed <release>   and   python -m setup.gitea upgrade
import argparse
import hashlib
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request

from setup import instances, seed
from setup.instances import Instance

DOWNLOAD_URL = "https://dl.gitea.com/gitea/{version}/{asset}"
DOWNLOAD_HEADERS = {"User-Agent": "gitea-setup"}  # the download site answers 403 to urllib's default agent
R1, R2 = "v28.0.0", "v28.4.0"


def config_text(inst: Instance) -> str:
    """app.ini for a throwaway local instance: SQLite, installed, loopback only, no SSH, no sign-up."""
    work = inst.work_dir
    return f"""APP_NAME = Brain test instance
RUN_MODE = prod
WORK_PATH = {work}

[database]
DB_TYPE = sqlite3
PATH = {work / "data" / "gitea.db"}

[security]
INSTALL_LOCK = true

[server]
HTTP_ADDR = 127.0.0.1
HTTP_PORT = {inst.port}
ROOT_URL = {inst.base_url}/
DISABLE_SSH = true
SSH_CREATE_AUTHORIZED_KEYS_FILE = false
SSH_ROOT_PATH = {work / "ssh"}
OFFLINE_MODE = true

[service]
DISABLE_REGISTRATION = true

[repository]
ROOT = {work / "data" / "repos"}

[log]
ROOT_PATH = {work / "log"}
"""


def fetch(url: str) -> bytes:
    return urllib.request.urlopen(urllib.request.Request(url, headers=DOWNLOAD_HEADERS)).read()


def download(release: str) -> None:
    asset = instances.asset_name(release)
    url = DOWNLOAD_URL.format(version=release.removeprefix("v"), asset=asset)
    expected = fetch(url + ".sha256").decode().split()[0]
    data = fetch(url)
    if hashlib.sha256(data).hexdigest() != expected:
        raise SystemExit(f"checksum mismatch for {asset}")
    target = instances.binary_path(release)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    target.chmod(0o755)
    print(f"downloaded and verified {target}")


def is_up(inst: Instance) -> bool:
    try:
        urllib.request.urlopen(inst.base_url + "/api/v1/version", timeout=2)
        return True
    except (urllib.error.URLError, OSError):
        return False


def wait_until(inst: Instance, up: bool, seconds: int = 90) -> None:
    for _ in range(seconds):
        if is_up(inst) == up:
            return
        time.sleep(1)
    raise SystemExit(f"{inst.release} did not become {'ready' if up else 'stopped'} in {seconds}s")


def start(release: str) -> None:
    inst = instances.instance(release)
    if is_up(inst):
        raise SystemExit(f"{release} is already running on port {inst.port}")
    inst.work_dir.mkdir(parents=True, exist_ok=True)
    if not inst.config.exists():
        inst.config.write_text(config_text(inst))
    cmd = [str(instances.binary_path(release)), "web", "--config", str(inst.config), "--work-path", str(inst.work_dir)]
    detach = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if sys.platform == "win32" else {"start_new_session": True}
    with open(inst.work_dir / "gitea.log", "ab") as log:
        proc = subprocess.Popen(cmd, cwd=inst.work_dir, stdout=log, stderr=log, **detach)
    inst.pid_file.write_text(str(proc.pid))
    wait_until(inst, up=True)
    if inst.app_file.exists():
        shutil.copyfile(inst.app_file, instances.APP_FILE)
    print(f"{release} running at {inst.base_url}")


def stop(release: str) -> None:
    inst = instances.instance(release)
    if inst.pid_file.exists():
        try:
            os.kill(int(inst.pid_file.read_text()), signal.SIGTERM)
        except OSError:  # the process is already gone: Windows raises a plain OSError (WinError 87), not ProcessLookupError
            pass
        inst.pid_file.unlink()
    wait_until(inst, up=False)
    if instances.APP_FILE.exists() and seed.active_release() == release:
        instances.APP_FILE.unlink()
    print(f"{release} stopped")


def upgrade() -> None:
    """Copy R1's data folder to R2's and start R2 on the copy, as an in-place upgrade would."""
    r1, r2 = instances.instance(R1), instances.instance(R2)
    if r2.work_dir.exists():
        raise SystemExit(f"{r2.work_dir} already exists; delete it first")
    token = seed.app_info()["token"]
    stop(R1)
    shutil.copytree(r1.work_dir, r2.work_dir)
    r2.config.write_text(r1.config.read_text().replace(str(r1.work_dir), str(r2.work_dir)).replace(str(r1.port), str(r2.port)))
    start(R2)
    seed.write_app_file(R2, token)


COMMANDS = {"download": download, "start": start, "stop": stop, "seed": seed.run}


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m setup.gitea")
    parser.add_argument("command", choices=[*COMMANDS, "upgrade"])
    parser.add_argument("release", nargs="?")
    args = parser.parse_args()
    if args.command == "upgrade":
        upgrade()
    elif args.release is None:
        parser.error(f"{args.command} needs a release")
    else:
        COMMANDS[args.command](args.release)


if __name__ == "__main__":
    main()

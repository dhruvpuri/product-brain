# What it does: fills a fresh, running instance with a small fixed set of data for label investigations.
# Reads: the running instance (HTTP API) and its Gitea command line. Writes: sources/live-app.json
# (address, token and login the "try" command uses) and the data inside the instance.
import json
import urllib.error
import urllib.request

from setup import instances

ADMIN = "seedadmin"
PASSWORD = "Seed-pass-12345!"
ORG = "labs-org"
REPO = "shop"
ARCHIVED_REPO = "old"


def api(base_url: str, token: str, method: str, path: str, body: dict | None = None) -> dict | list:
    request = urllib.request.Request(
        f"{base_url}/api/v1{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"token {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        raise RuntimeError(f"{method} {path} -> {err.code} {err.read().decode()}") from err


def app_info() -> dict:
    return json.loads(instances.APP_FILE.read_text())


def write_app_file(release: str, token: str) -> None:
    """Point the "try" command at this release; the token carries over to an upgraded copy."""
    inst = instances.instance(release)
    info = {"release": release, "base_url": inst.base_url, "token": token,
            "username": ADMIN, "password": PASSWORD, "org": ORG, "repo": f"{ORG}/{REPO}"}
    for target in (inst.app_file, instances.APP_FILE):
        target.write_text(json.dumps(info, indent=2))


def active_release() -> str:
    return app_info()["release"]


def create_labels(base_url: str, token: str, repo: str, labels: list[tuple[str, str, bool]]) -> dict[str, int]:
    ids = {}
    for name, color, exclusive in labels:
        made = api(base_url, token, "POST", f"/repos/{repo}/labels", {"name": name, "color": color, "exclusive": exclusive})
        ids[name] = made["id"]
    return ids


def create_issue(base_url: str, token: str, repo: str, title: str, label_ids: list[int]) -> None:
    api(base_url, token, "POST", f"/repos/{repo}/issues", {"title": title, "labels": label_ids})


def run(release: str) -> None:
    inst = instances.instance(release)
    url = inst.base_url
    instances.run_cli(release, "admin", "user", "create", "--admin", "--username", ADMIN, "--password", PASSWORD,
                      "--email", "seedadmin@example.invalid", "--must-change-password=false")
    token = instances.run_cli(release, "admin", "user", "generate-access-token", "-u", ADMIN, "--raw", "--scopes", "all")
    token = token.splitlines()[-1].strip()

    api(url, token, "POST", "/orgs", {"username": ORG, "visibility": "public"})
    api(url, token, "POST", f"/orgs/{ORG}/labels", {"name": "dup", "color": "#0000ff"})
    for repo_name in (REPO, ARCHIVED_REPO):
        api(url, token, "POST", f"/orgs/{ORG}/repos", {"name": repo_name})

    repo = f"{ORG}/{REPO}"
    ids = create_labels(url, token, repo, [
        ("dup", "#ff0000", False), ("A", "#00aa00", False), ("B", "#aa00aa", False),
        ("priority/high", "#ff8800", True), ("priority/low", "#88ff00", True), ("area/ui", "#0088ff", True),
    ])
    create_issue(url, token, repo, "Has label A", [ids["A"]])
    create_issue(url, token, repo, "Has label B", [ids["B"]])
    create_issue(url, token, repo, "Has labels A and B", [ids["A"], ids["B"]])

    old = f"{ORG}/{ARCHIVED_REPO}"
    old_ids = create_labels(url, token, old, [("legacy", "#123456", False), ("stale", "#654321", False)])
    create_issue(url, token, old, "Old issue", [old_ids["legacy"]])
    api(url, token, "PATCH", f"/repos/{old}", {"archived": True})

    write_app_file(release, token)
    print(f"seeded {release}: org {ORG}, repos {REPO} and {ARCHIVED_REPO} (archived)")

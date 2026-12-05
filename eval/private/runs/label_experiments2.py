"""Runs the label experiments against both local Gitea test instances, then stops them.

Reads: sources/check/token.txt, the two Gitea binaries and their data dirs.
Writes: label_experiments.json beside this script; server logs beside it.
Every request passes guard() first: only 127.0.0.1:3101/3102, and writes only to the
throwaway repos chkorg/ev2* and to org labels whose names start with "ev".
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3] / "sources"
OUT = Path(__file__).resolve().parent
TOKEN = (ROOT / "check" / "token.txt").read_text().strip()
INSTANCES = [("R1", 3101, "gitea-28.0.0-windows-amd64.exe", "run-r1"),
             ("R2", 3102, "gitea-28.4.0-windows-amd64.exe", "run-r2")]

WRITE_OK = [
    ("POST", r"^/orgs/chkorg/repos$"),
    ("POST", r"^/orgs/chkorg/labels$"),
    ("POST", r"^/repos/chkorg/ev2[\w-]*/(labels|issues)(/\d+/labels)?$"),
    ("PUT", r"^/repos/chkorg/ev2[\w-]*/issues/\d+/labels$"),
    ("PATCH", r"^/repos/chkorg/ev2[\w-]*/labels/\d+$"),
    ("DELETE", r"^/repos/chkorg/ev2[\w-]*/labels/\d+$"),
    ("DELETE", r"^/repos/chkorg/ev2[\w-]*/issues/\d+/labels(/\d+)?$"),
    ("DELETE", r"^/orgs/chkorg/labels/\d+$"),
]
CREATED_ORG_LABELS: set[int] = set()


def guard(port: int, method: str, path: str, body) -> None:
    if port not in (3101, 3102):
        raise SystemExit(f"blocked: port {port}")
    if any(bad in path for bad in ("/admin", "/user/", "..")):
        raise SystemExit(f"blocked path: {path}")
    if method == "GET":
        return
    p = path.split("?")[0]
    if not any(m == method and re.match(rx, p) for m, rx in WRITE_OK):
        raise SystemExit(f"blocked write: {method} {path}")
    if method == "DELETE" and p.startswith("/orgs/") and int(p.rsplit("/", 1)[1]) not in CREATED_ORG_LABELS:
        raise SystemExit(f"blocked: org label {p} was not created by this run")
    if p == "/orgs/chkorg/repos" and not str((body or {}).get("name", "")).startswith("ev2"):
        raise SystemExit(f"blocked repo name: {body}")
    if p == "/orgs/chkorg/labels" and not str((body or {}).get("name", "")).startswith("ev"):
        raise SystemExit(f"blocked org label name: {body}")


def call(port: int, method: str, path: str, body=None, form: str | None = None):
    guard(port, method, path, body)
    data = json.dumps(body).encode() if body is not None else None
    ctype = "application/json"
    if form is not None:
        data, ctype = form.encode(), "application/x-www-form-urlencoded"
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/v1{path}", data=data, method=method,
                                 headers={"Authorization": f"token {TOKEN}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code, raw = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read().decode()
    try:
        return code, json.loads(raw) if raw else None
    except json.JSONDecodeError:
        return code, raw[:300]


def brief(v):
    if isinstance(v, list):
        return [brief(x) for x in v]
    if isinstance(v, dict):
        if "number" in v and "title" in v:
            return {"number": v["number"], "title": v["title"], "labels": [l["name"] for l in v.get("labels") or []]}
        if "color" in v and "name" in v:
            return {k: v.get(k) for k in ("id", "name", "color", "exclusive", "is_archived", "description")}
        return {k: v[k] for k in list(v)[:6]}
    return v


def experiments(port: int) -> dict:
    res = {}

    def rec(key, method, path, body=None, form=None):
        code, j = call(port, method, path, body, form)
        if method == "POST" and path == "/orgs/chkorg/labels" and code == 201:
            CREATED_ORG_LABELS.add(j["id"])
        res[key] = {"call": f"{method} {path}", "body": body if form is None else form, "status": code, "result": brief(j)}
        return code, j

    R = "/repos/chkorg/ev2b"
    rec("setup_repo", "POST", "/orgs/chkorg/repos", {"name": "ev2b"})
    ids = {}
    for name, ex in [("a", False), ("b", False), ("c", False), ("kind/bug", True), ("kind/feature", True),
                     ("kind/x", False), ("x,y", False), ("scope/sub/a", True), ("scope/sub/b", True), ("scope/c", True)]:
        ids[name] = rec(f"setup_label_{name}", "POST", f"{R}/labels", {"name": name, "color": "#123456", "exclusive": ex})[1]["id"]

    def issue(title, labels=None):
        n = rec(f"setup_issue_{title}", "POST", f"{R}/issues", {"title": title})[1]["number"]
        if labels:
            rec(f"setup_issue_{title}_labels", "POST", f"{R}/issues/{n}/labels", {"labels": labels})
        return n

    p = issue("p", ["a", "b"])
    rec("P1_put_form_encoded", "PUT", f"{R}/issues/{p}/labels", form=f"labels={ids['a']}")
    rec("P1b_labels_after", "GET", f"{R}/issues/{p}/labels")
    issue_q = issue("q", ["a", "b"])
    rec("P2_put_empty_list", "PUT", f"{R}/issues/{issue_q}/labels", {"labels": []})
    r_ = issue("r", ["a"])
    rec("P3_delete_label_not_on_issue", "DELETE", f"{R}/issues/{r_}/labels/{ids['b']}")
    rec("P4_delete_missing_label_id", "DELETE", f"{R}/issues/{r_}/labels/999999")
    rec("P5_labels_after", "GET", f"{R}/issues/{r_}/labels")

    rec("K1_create_issue_with_two_exclusive", "POST", f"{R}/issues", {"title": "k1", "labels": [ids["kind/bug"], ids["kind/feature"]]})
    rec("K2_create_issue_with_org_label_id", "POST", f"{R}/issues", {"title": "k2", "labels": [4]})

    s = issue("s", ["a"])
    issue("t", ["b"])
    q = f"{R}/issues?state=all&type=issues&limit=50&labels="
    rec("L1_filter_with_space", "GET", q + "a,%20b")
    rec("L1b_filter_without_space", "GET", q + "a,b")
    u = issue("u", ["x,y"])
    rec("L2_filter_comma_name", "GET", q + "x,y")
    rec("L3_filter_by_id", "GET", q + str(ids["a"]))

    rec("C1_org_label_create", "POST", "/orgs/chkorg/labels", {"name": "evdel", "color": "#abcdef"})
    org_id = res["C1_org_label_create"]["result"]["id"]
    v = issue("v", ["evdel"])
    rec("C2_get_org_label_via_repo_path", "GET", f"{R}/labels/{org_id}")
    rec("C3_delete_org_label", "DELETE", f"/orgs/chkorg/labels/{org_id}")
    rec("C4_issue_labels_after_org_delete", "GET", f"{R}/issues/{v}/labels")

    w = issue("w", [])
    rec("N1_add_id_as_string", "POST", f"{R}/issues/{w}/labels", {"labels": [str(ids["b"])]})
    w2 = issue("w2", [])
    rec("N2_add_mixed_id_and_name", "POST", f"{R}/issues/{w2}/labels", {"labels": [ids["a"], "c"]})

    x = issue("x", ["kind/bug", "kind/x"])
    rec("X7_after_add_excl_and_nonexcl_same_scope", "GET", f"{R}/issues/{x}/labels")
    rec("X8_make_kind_x_exclusive", "PATCH", f"{R}/labels/{ids['kind/x']}", {"exclusive": True})
    rec("X8b_issue_labels_after", "GET", f"{R}/issues/{x}/labels")
    n = issue("nested", [])
    rec("X9_add_nested_scopes", "POST", f"{R}/issues/{n}/labels", {"labels": ["scope/sub/a", "scope/sub/b", "scope/c"]})
    rec("E4_exclusive_on_no_slash", "PATCH", f"{R}/labels/{ids['c']}", {"exclusive": True})
    return res


def main() -> None:
    procs, results = [], {}
    for tag, port, _, _ in INSTANCES:
        try:
            call(port, "GET", "/version")
            raise SystemExit(f"{tag} is already running on {port}; stop it first")
        except OSError:
            pass
    try:
        for tag, port, binary, data in INSTANCES:
            log = open(OUT / f"{tag}-server.log", "w")
            procs.append(subprocess.Popen([str(ROOT / "bin" / binary), "web"], cwd=ROOT / data, stdout=log,
                                          stderr=subprocess.STDOUT, env={**os.environ, "GITEA_WORK_DIR": str(ROOT / data)}))
        for tag, port, _, _ in INSTANCES:
            for _ in range(90):
                try:
                    if call(port, "GET", "/version")[0] == 200:
                        break
                except OSError:
                    time.sleep(1)
            results[tag] = experiments(port)
            print(tag, "done", len(results[tag]))
    finally:
        for p in procs:
            p.terminate()
            p.wait(timeout=30)
        (OUT / "label_experiments2.json").write_text(json.dumps(results, indent=1))
    print("servers stopped; results in", OUT / "label_experiments2.json")


if __name__ == "__main__":
    sys.exit(main())

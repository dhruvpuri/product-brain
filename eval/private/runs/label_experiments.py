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
]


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
    if p == "/orgs/chkorg/repos" and not str((body or {}).get("name", "")).startswith("ev2"):
        raise SystemExit(f"blocked repo name: {body}")
    if p == "/orgs/chkorg/labels" and not str((body or {}).get("name", "")).startswith("ev"):
        raise SystemExit(f"blocked org label name: {body}")


def call(port: int, method: str, path: str, body=None):
    guard(port, method, path, body)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/v1{path}", data=data, method=method,
                                 headers={"Authorization": f"token {TOKEN}", "Content-Type": "application/json"})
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

    def rec(key, method, path, body=None):
        code, j = call(port, method, path, body)
        res[key] = {"call": f"{method} {path}", "body": body, "status": code, "result": brief(j)}
        return code, j

    R = "/repos/chkorg/ev2"
    rec("setup_repo", "POST", "/orgs/chkorg/repos", {"name": "ev2"})
    ids = {}
    for name, color, ex in [("a", "#111111", False), ("b", "#222222", False), ("c", "#333333", False),
                            ("kind/bug", "#444444", True), ("kind/feature", "#555555", True)]:
        ids[name] = rec(f"setup_label_{name}", "POST", f"{R}/labels", {"name": name, "color": color, "exclusive": ex})[1]["id"]

    def issue(title, labels):
        n = rec(f"setup_issue_{title}", "POST", f"{R}/issues", {"title": title})[1]["number"]
        if labels:
            rec(f"setup_issue_{title}_labels", "POST", f"{R}/issues/{n}/labels", {"labels": labels})
        return n

    for t, l in [("i1", ["a"]), ("i2", ["a", "b"]), ("i3", ["b"]), ("i4", ["orgonly"]), ("i5", [])]:
        issue(t, l)

    q = f"{R}/issues?state=all&type=issues&limit=50&labels="
    rec("F1_filter_a_b", "GET", q + "a,b")
    rec("F2_search_a_b", "GET", "/repos/issues/search?state=all&limit=50&owner=chkorg&labels=a,b")
    rec("F3_filter_orglabel", "GET", q + "orgonly")
    rec("F4_filter_missing", "GET", q + "doesnotexist")
    rec("F5_filter_a_missing", "GET", q + "a,doesnotexist")
    rec("F6_filter_uppercase", "GET", q + "A")

    x1 = issue("x1", [])
    rec("X1_add_two_exclusive", "POST", f"{R}/issues/{x1}/labels", {"labels": ["kind/bug", "kind/feature"]})
    x2 = issue("x2", ["kind/bug"])
    rec("X2_add_second_exclusive", "POST", f"{R}/issues/{x2}/labels", {"labels": ["kind/feature"]})
    x3 = issue("x3", [])
    rec("X3_put_two_exclusive", "PUT", f"{R}/issues/{x3}/labels", {"labels": ["kind/bug", "kind/feature"]})
    rec("X4_exclusive_no_slash", "POST", f"{R}/labels", {"name": "noslash", "color": "#010101", "exclusive": True})
    rec("X5_exclusive_trailing_slash", "POST", f"{R}/labels", {"name": "kind/", "color": "#010102", "exclusive": True})
    rec("X6_exclusive_leading_slash", "POST", f"{R}/labels", {"name": "/lead", "color": "#010103", "exclusive": True})

    rec("V1_color_word", "POST", f"{R}/labels", {"name": "v1", "color": "red"})
    rec("V2_color_short", "POST", f"{R}/labels", {"name": "v2", "color": "#abc"})
    rec("V3_color_no_hash", "POST", f"{R}/labels", {"name": "v3", "color": "123456"})
    rec("V4_duplicate_name", "POST", f"{R}/labels", {"name": "a", "color": "#999999"})
    rec("V5_spaces_name", "POST", f"{R}/labels", {"name": "  spaced  ", "color": "#010104"})
    rec("V6_empty_name", "POST", f"{R}/labels", {"name": "", "color": "#010105"})
    rec("V7a_name_51", "POST", f"{R}/labels", {"name": "n" * 51, "color": "#010106"})
    rec("V7b_name_256", "POST", f"{R}/labels", {"name": "m" * 256, "color": "#010107"})
    rec("V8_color_uppercase", "POST", f"{R}/labels", {"name": "v8", "color": "#ABCDEF"})
    rec("V8b_no_color", "POST", f"{R}/labels", {"name": "v8b"})
    rec("V8c_color_8digit", "POST", f"{R}/labels", {"name": "v8c", "color": "#11223344"})
    y = issue("y", [])
    rec("V9_add_by_uppercase_name", "POST", f"{R}/issues/{y}/labels", {"labels": ["A"]})
    rec("V10_add_same_twice", "POST", f"{R}/issues/{y}/labels", {"labels": ["a", "a"]})
    rec("V10b_add_again", "POST", f"{R}/issues/{y}/labels", {"labels": ["a"]})
    _, r1labels = rec("V11_lookup_other_repo_labels", "GET", "/repos/chkorg/r1/labels")
    other = next(l["id"] for l in r1labels if l["name"] == "plain1")
    rec("V11_put_other_repo_label_id", "PUT", f"{R}/issues/{y}/labels", {"labels": [other]})
    rec("V12_add_missing_id", "POST", f"{R}/issues/{y}/labels", {"labels": [999999]})
    rec("V13_add_missing_name", "POST", f"{R}/issues/{y}/labels", {"labels": ["doesnotexist"]})
    rec("V14_issue_labels_after", "GET", f"{R}/issues/{y}/labels")

    rec("AR1_archive_c", "PATCH", f"{R}/labels/{ids['c']}", {"is_archived": True})
    z = issue("z", [])
    rec("AR2_add_archived_label", "POST", f"{R}/issues/{z}/labels", {"labels": ["c"]})
    rec("AR3_list_labels", "GET", f"{R}/labels?limit=50")
    rec("AR4_filter_archived", "GET", q + "c")

    rec("E1_rename_to_existing", "PATCH", f"{R}/labels/{ids['a']}", {"name": "kind/bug"})
    rec("E1b_list_after_rename", "GET", f"{R}/labels?limit=50")
    rec("E2_edit_bad_color", "PATCH", f"{R}/labels/{ids['b']}", {"color": "nothex"})
    rec("E3_turn_on_exclusive", "PATCH", f"{R}/labels/{ids['kind/feature']}", {"exclusive": False})

    rec("O1_org_exclusive", "POST", "/orgs/chkorg/labels", {"name": "evprio/high", "color": "#aa0000", "exclusive": True})
    rec("O2_repo_exclusive", "POST", f"{R}/labels", {"name": "evprio/low", "color": "#00aa00", "exclusive": True})
    o = issue("o", [])
    rec("O3_add_org_and_repo_same_scope", "POST", f"{R}/issues/{o}/labels", {"labels": ["evprio/high", "evprio/low"]})

    rec("D1_delete_label_b", "DELETE", f"{R}/labels/{ids['b']}")
    rec("D2_issue_i3_after_delete", "GET", f"{R}/issues/3/labels")
    rec("D3_delete_label_twice", "DELETE", f"{R}/labels/{ids['b']}")
    rec("D4_get_deleted_label", "GET", f"{R}/labels/{ids['b']}")

    rec("T1_templates", "GET", "/label/templates")
    code, tpl = call(port, "GET", "/label/templates/Default")
    res["T2_template_default"] = {"call": "GET /label/templates/Default", "status": code, "result": tpl}
    rec("RC1_repo_with_default_labels", "POST", "/orgs/chkorg/repos", {"name": "ev2-default", "issue_labels": "Default"})
    rec("RC1b_labels", "GET", "/repos/chkorg/ev2-default/labels?limit=50")
    rec("RC2_repo_with_advanced_labels", "POST", "/orgs/chkorg/repos", {"name": "ev2-adv", "issue_labels": "Advanced"})
    rec("RC2b_labels", "GET", "/repos/chkorg/ev2-adv/labels?limit=50")
    rec("RC3_repo_with_unknown_set", "POST", "/orgs/chkorg/repos", {"name": "ev2-bad", "issue_labels": "Nope"})
    rec("RC3b_repo_exists", "GET", "/repos/chkorg/ev2-bad")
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
        (OUT / "label_experiments.json").write_text(json.dumps(results, indent=1))
    print("servers stopped; results in", OUT / "label_experiments.json")


if __name__ == "__main__":
    sys.exit(main())

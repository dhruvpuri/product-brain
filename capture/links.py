# What it does: adds link facts that need no language model, each quoting evidence already stored:
#   endpoint handled_by code   - read from the "swagger:operation METHOD /path" comment above an API handler;
#   code tested_by test        - a test whose body calls a (uniquely named, plain) captured function;
#   endpoint documented_in doc - an API-reference row ("api-reference:METHOD path") for that endpoint.
# Reads: code and test evidence at the release. Writes: nodes and facts (no new evidence).
import re
import sqlite3

from brain import db
from capture import common, gofuncs, nodes

SWAGGER_OPERATION = re.compile(r"swagger:operation (GET|PUT|POST|DELETE|PATCH|HEAD|OPTIONS) (\S+)")
CALL = re.compile(r"\b([A-Za-z_]\w*)\(")
MIN_NAME_LENGTH = 8  # shorter names (Get, Add, New...) would match unrelated calls


def wanted(row: dict, only: set[int] | None) -> bool:
    """Rows to link: all of them, or only these ids (the update step links just the changed and new rows)."""
    return only is None or row["id"] in only


def link_handlers(conn: sqlite3.Connection, release: str, only: set[int] | None = None) -> int:
    count = 0
    for row in filter(lambda r: wanted(r, only), db.list_evidence(conn, "code", release)):
        match = SWAGGER_OPERATION.search(row["text"])
        name = gofuncs.func_name(row["text"])
        if match and name:
            endpoint = db.get_or_create_node(conn, "endpoint", f"{match[1]} {match[2]}")
            db.add_fact(conn, endpoint, "handled_by", match[0], row["id"], object_id=nodes.row_node(conn, row))
            count += 1
    return count


def plain_function_nodes(conn: sqlite3.Connection, release: str) -> dict[str, list[str]]:
    """Bare function name -> the code nodes that have it (methods and short names are left out)."""
    found: dict[str, list[str]] = {}
    for row in db.list_evidence(conn, "code", release):
        name = gofuncs.func_name(row["text"])
        if name and "." not in name and len(name) >= MIN_NAME_LENGTH:
            found.setdefault(name, []).append(f"{nodes.locator_path(row['locator'])}:{name}")
    return found


def link_tests(conn: sqlite3.Connection, release: str, only: set[int] | None = None) -> int:
    functions = plain_function_nodes(conn, release)
    count = 0
    for row in filter(lambda r: wanted(r, only), db.list_evidence(conn, "test", release)):
        test = nodes.row_node(conn, row)
        for call in dict.fromkeys(CALL.findall(row["text"])):
            if len(functions.get(call, [])) == 1:
                call_site = re.compile(rf"\b{call}\(")
                line = next((l.strip() for l in row["text"].splitlines() if not l.startswith("func ") and call_site.search(l)), None)
                if line is None:
                    continue
                db.add_fact(conn, db.get_or_create_node(conn, "code", functions[call][0]), "tested_by", line, row["id"], object_id=test)
                count += 1
    return count


def link_docs(conn: sqlite3.Connection, release: str, only: set[int] | None = None) -> int:
    count = 0
    for row in filter(lambda r: wanted(r, only), db.list_evidence(conn, "doc", release)):
        if row["locator"].startswith("api-reference:"):
            endpoint = db.get_or_create_node(conn, "endpoint", row["locator"].removeprefix("api-reference:"))
            db.add_fact(conn, endpoint, "documented_in", nodes.first_line(row["text"]), row["id"], object_id=nodes.row_node(conn, row))
            count += 1
    return count


def capture(conn: sqlite3.Connection, release: str, only: set[int] | None = None) -> int:
    return link_handlers(conn, release, only) + link_tests(conn, release, only) + link_docs(conn, release, only)


if __name__ == "__main__":
    common.run_cli(capture, "link facts")

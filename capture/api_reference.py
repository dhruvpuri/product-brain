# What it does: turns the API reference (swagger JSON) into one readable text per label-related operation.
# Reads: the parsed swagger document. Writes: nothing.
# An operation is label-related when its path contains "label" or it takes a parameter named "labels".
from typing import Any

METHODS = ("get", "put", "post", "delete", "patch", "head", "options")


def resolve(swagger: dict[str, Any], section: str, item: dict[str, Any]) -> dict[str, Any]:
    """Follow a {"$ref": "#/parameters/x"} (or #/responses/x) pointer to the shared definition."""
    ref = item.get("$ref")
    return swagger.get(section, {}).get(ref.rsplit("/", 1)[-1], {}) if ref else item


def parameter_line(param: dict[str, Any]) -> str:
    kind = param.get("type") or param.get("schema", {}).get("$ref", "object").rsplit("/", 1)[-1]
    flags = ", ".join(filter(None, [param.get("in"), kind, "required" if param.get("required") else "",
                                    "one of " + "/".join(map(str, param["enum"])) if "enum" in param else ""]))
    return f"- {param.get('name')} ({flags}): {param.get('description', '')}".rstrip()


def describe(swagger: dict[str, Any], method: str, path: str, op: dict[str, Any], shared: list[dict[str, Any]]) -> str:
    params = [resolve(swagger, "parameters", p) for p in [*shared, *op.get("parameters", [])]]
    lines = [f"{method.upper()} {path}", f"Summary: {op.get('summary', '')}"]
    if op.get("description"):
        lines.append(f"Description: {op['description']}")
    if params:
        lines += ["Parameters:", *(parameter_line(p) for p in params)]
    responses = op.get("responses", {})
    if responses:
        lines += ["Responses:", *(f"- {code}: {resolve(swagger, 'responses', r).get('description', '')}" for code, r in responses.items())]
    return "\n".join(lines)


def operations(swagger: dict[str, Any]) -> list[tuple[str, str]]:
    """(locator, text) for each label-related operation."""
    found = []
    for path, item in swagger.get("paths", {}).items():
        shared = item.get("parameters", [])
        for method in METHODS:
            op = item.get(method)
            if op is None:
                continue
            names = [resolve(swagger, "parameters", p).get("name") for p in [*shared, *op.get("parameters", [])]]
            if "label" in path.lower() or "labels" in names:
                found.append((f"api-reference:{method.upper()} {path}", describe(swagger, method, path, op, shared)))
    return found

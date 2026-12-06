"""Compare two MCP tool lists. Pure functions on text, no network, no files.

Same comparison as tools/mcp_pin.py (new tools always count, the whole tool
object is compared, annotations included) and the in-browser diff checker.
"""

from __future__ import annotations

import json
from typing import Any

MAX_INPUT_CHARS = 2_000_000

HINTS = {
    "annotations": "Hints like readOnlyHint are declared by the server itself. A changed hint matters as much as a changed description.",
    "description": "The model reads this text. Read the new wording before you approve it.",
    "inputSchema": "New or looser parameters change what the agent can ask this tool to do.",
    "outputSchema": "The shape of what comes back changed.",
    "name": "A tool's name is its identity here. A rename shows up as one removed and one new tool.",
    "title": "Only the display name changed.",
    "_meta": "Free-form server metadata changed.",
}


def _is_obj(value: Any) -> bool:
    return isinstance(value, dict)


def canon(value: Any) -> str:
    """Key-order-insensitive text form of a JSON value."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _short(value: Any) -> str:
    text = "(not set)" if value is _MISSING else json.dumps(value, ensure_ascii=False)
    return text if len(text) <= 180 else text[:177] + "..."


class _Missing:
    pass


_MISSING = _Missing()


def _tools_from(doc: Any) -> list[Any] | None:
    if isinstance(doc, list):
        return doc
    if _is_obj(doc):
        result = doc.get("result")
        if _is_obj(result) and isinstance(result.get("tools"), list):
            return result["tools"]
        if isinstance(doc.get("tools"), list):
            return doc["tools"]
    return None


def parse_list(text: str, label: str) -> tuple[dict[str, dict[str, Any]], str, list[str]]:
    """Return (tools by name, detected format, warnings)."""
    warnings: list[str] = []
    trimmed = text.strip()
    if not trimmed:
        raise ValueError(f"{label} is empty. Pass a tools/list result, a tools array or a lockfile.")
    if len(trimmed) > MAX_INPUT_CHARS:
        raise ValueError(f"{label} is larger than {MAX_INPUT_CHARS} characters")
    try:
        docs = [json.loads(trimmed)]
    except json.JSONDecodeError as first:
        lines = [line for line in trimmed.splitlines() if line.strip()]
        try:
            docs = [json.loads(line) for line in lines]
        except json.JSONDecodeError:
            raise ValueError(f"{label} is not valid JSON: {first.msg}") from None
        if len(docs) < 2:
            raise ValueError(f"{label} is not valid JSON: {first.msg}")
        warnings.append(f"{label}: read {len(docs)} JSON documents, one per line.")

    tool_list: list[Any] = []
    fmt = "tools list"
    found = False
    for doc in docs:
        if _is_obj(doc) and _is_obj(doc.get("error")) and len(docs) == 1:
            raise ValueError(f"{label} is a JSON-RPC error response, not a tool list.")
        tools = _tools_from(doc)
        if tools is not None:
            found = True
            tool_list.extend(tools)
    if not found and len(docs) == 1 and _is_obj(docs[0]):
        doc = docs[0]
        if not doc:
            fmt, found = "empty lockfile", True
        elif all(_is_obj(v) for v in doc.values()):
            fmt, found = "lockfile", True
            for key, tool in doc.items():
                if "name" in tool and tool["name"] != key:
                    warnings.append(f'{label}: lockfile key "{key}" holds a tool named "{tool["name"]}". Using the key.')
                tool_list.append({**tool, "name": key})
    if not found:
        raise ValueError(
            f"{label} does not look like a tool list. Expected a tools/list result, "
            '{"tools": [...]}, an array of tools, or a lockfile written by mcp_pin.py.'
        )
    by_name: dict[str, dict[str, Any]] = {}
    for index, tool in enumerate(tool_list, 1):
        if not _is_obj(tool) or not isinstance(tool.get("name"), str):
            raise ValueError(f'{label}: tool number {index} has no string "name".')
        if tool["name"] in by_name:
            warnings.append(f'{label}: "{tool["name"]}" appears more than once. The last one counts.')
        by_name[tool["name"]] = tool
    return by_name, fmt, warnings


def _leaf_changes(path: str, a: Any, b: Any, out: list[dict[str, str]], cap: int) -> None:
    if len(out) >= cap or canon(a) == canon(b):
        return
    if _is_obj(a) and _is_obj(b):
        for key in sorted(set(a) | set(b)):
            _leaf_changes(f"{path}.{key}", a.get(key, _MISSING), b.get(key, _MISSING), out, cap)
        return
    out.append({"path": path, "before": _short(a), "after": _short(b)})


def diff_tools(old: dict[str, dict[str, Any]], new: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for name in sorted(set(old) | set(new)):
        if name not in new:
            items.append({"status": "REMOVED", "name": name})
            continue
        if name not in old:
            items.append({"status": "NEW", "name": name})
            continue
        a, b = old[name], new[name]
        if canon(a) == canon(b):
            continue
        fields = []
        for key in sorted(set(a) | set(b)):
            av, bv = a.get(key, _MISSING), b.get(key, _MISSING)
            if av is not _MISSING and bv is not _MISSING and canon(av) == canon(bv):
                continue
            changes: list[dict[str, str]] = []
            if _is_obj(av) and _is_obj(bv):
                _leaf_changes(key, av, bv, changes, 12)
            else:
                changes.append({"path": key, "before": _short(av), "after": _short(bv)})
            fields.append({"field": key, "changes": changes, "hint": HINTS.get(key, "")})
        items.append({"status": "CHANGED", "name": name, "fields": fields})
    return items


def compare_tool_lists(before: str, after: str) -> dict[str, Any]:
    old, old_fmt, old_warn = parse_list(before, "before")
    new, new_fmt, new_warn = parse_list(after, "after")
    changes = diff_tools(old, new)
    lines = []
    for item in changes:
        if item["status"] == "CHANGED":
            lines.append(f"CHANGED  {item['name']}: " + ", ".join(f["field"] for f in item["fields"]))
        else:
            lines.append(f"{item['status']:<8} {item['name']}")
    lines.append("review the changes above before you approve" if changes else "tool list matches the pin")
    return {
        "ok": not changes,
        "counts": {
            "before": len(old),
            "after": len(new),
            "NEW": sum(1 for c in changes if c["status"] == "NEW"),
            "REMOVED": sum(1 for c in changes if c["status"] == "REMOVED"),
            "CHANGED": sum(1 for c in changes if c["status"] == "CHANGED"),
        },
        "formats": [old_fmt, new_fmt],
        "warnings": old_warn + new_warn,
        "changes": changes,
        "summary": "\n".join(lines),
    }

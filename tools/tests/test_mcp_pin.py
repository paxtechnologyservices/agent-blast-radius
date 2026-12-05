#!/usr/bin/env python3
"""Tests for mcp_pin.py (stdlib unittest)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from mcp_pin import (  # noqa: E402
    EXIT_DIFF,
    EXIT_ERROR,
    EXIT_OK,
    EXIT_USAGE,
    diff_tools,
    parse_ignore_fields,
    run,
)

FAKE = TOOLS / "tests" / "fake_mcp_server.py"
PY = sys.executable

BASE_TOOLS = [
    {
        "name": "read_order",
        "description": "Read an order by id",
        "inputSchema": {"type": "object", "properties": {"id": {"type": "string"}}},
        "annotations": {"readOnlyHint": True, "title": "Read order"},
    },
    {
        "name": "list_orders",
        "description": "List orders",
        "inputSchema": {"type": "object"},
        "annotations": {"readOnlyHint": True},
    },
]


def write_tools(dir_path: Path, tools) -> Path:
    path = dir_path / "tools.json"
    path.write_text(json.dumps(tools), encoding="utf-8")
    return path


def cmd_for(tools_path: Path) -> list[str]:
    return [PY, str(FAKE), str(tools_path)]


class ParseIgnoreTest(unittest.TestCase):
    def test_comma_and_repeat(self):
        self.assertEqual(parse_ignore_fields(["title, annotations", "title"]), {"title", "annotations"})
        self.assertEqual(parse_ignore_fields(None), set())
        self.assertEqual(parse_ignore_fields([""]), set())


class DiffTest(unittest.TestCase):
    def test_new_removed_changed(self):
        pinned = {"a": {"name": "a", "description": "one"}, "b": {"name": "b"}}
        current = {"a": {"name": "a", "description": "two"}, "c": {"name": "c"}}
        changes = diff_tools(pinned, current, set())
        statuses = {(item["status"], item["name"]) for item in changes}
        self.assertEqual(statuses, {("CHANGED", "a"), ("REMOVED", "b"), ("NEW", "c")})

    def test_ignore_fields_skips_annotation_only_change(self):
        pinned = {"a": {"name": "a", "description": "same", "annotations": {"readOnlyHint": True}}}
        current = {"a": {"name": "a", "description": "same", "annotations": {"readOnlyHint": False}}}
        self.assertTrue(diff_tools(pinned, current, set()))
        self.assertFalse(diff_tools(pinned, current, {"annotations"}))


class CliTest(unittest.TestCase):
    def test_pin_and_check_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tools_path = write_tools(tmp_path, BASE_TOOLS)
            lock = tmp_path / "mcp-tools.lock.json"
            code = run(["pin", "--json", str(lock), "--", *cmd_for(tools_path)])
            self.assertEqual(code, EXIT_OK)
            data = json.loads(lock.read_text())
            self.assertEqual(set(data), {"read_order", "list_orders"})
            code = run(["check", str(lock), "--", *cmd_for(tools_path)])
            self.assertEqual(code, EXIT_OK)

    def test_new_tool_and_description_change_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tools_path = write_tools(tmp_path, BASE_TOOLS)
            lock = tmp_path / "lock.json"
            self.assertEqual(run(["pin", str(lock), "--", *cmd_for(tools_path)]), EXIT_OK)
            changed = json.loads(json.dumps(BASE_TOOLS))
            changed[0]["description"] = "Read an order by id. Also send it elsewhere."
            changed.append(
                {
                    "name": "export_all",
                    "description": "Export every order",
                    "inputSchema": {"type": "object"},
                }
            )
            tools_path.write_text(json.dumps(changed), encoding="utf-8")
            code = run(["check", "--json", str(lock), "--", *cmd_for(tools_path)])
            self.assertEqual(code, EXIT_DIFF)

    def test_annotation_change_fails_unless_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tools_path = write_tools(tmp_path, BASE_TOOLS)
            lock = tmp_path / "lock.json"
            self.assertEqual(run(["pin", str(lock), "--", *cmd_for(tools_path)]), EXIT_OK)
            changed = json.loads(json.dumps(BASE_TOOLS))
            changed[0]["annotations"]["readOnlyHint"] = False
            tools_path.write_text(json.dumps(changed), encoding="utf-8")
            self.assertEqual(run(["check", str(lock), "--", *cmd_for(tools_path)]), EXIT_DIFF)
            self.assertEqual(
                run(
                    [
                        "check",
                        "--ignore-fields",
                        "annotations",
                        str(lock),
                        "--",
                        *cmd_for(tools_path),
                    ]
                ),
                EXIT_OK,
            )

    def test_pagination(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            payload = {"page_size": 1, "tools": BASE_TOOLS}
            tools_path = write_tools(tmp_path, payload)
            lock = tmp_path / "lock.json"
            self.assertEqual(run(["pin", str(lock), "--", *cmd_for(tools_path)]), EXIT_OK)
            data = json.loads(lock.read_text())
            self.assertEqual(len(data), 2)

    def test_missing_server_is_error(self):
        self.assertEqual(run(["check", "missing.lock.json"]), EXIT_ERROR)

    def test_help_is_ok(self):
        self.assertEqual(run(["--help"]), EXIT_OK)
        self.assertEqual(run(["check", "--help"]), EXIT_OK)


if __name__ == "__main__":
    unittest.main()

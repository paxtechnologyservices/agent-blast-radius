"""MCP protocol smoke test: start the server over stdio and use the SDK client."""

import ast
import asyncio
import json
import re
import sys
import unittest
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters

PKG = Path(__file__).resolve().parents[1] / "src" / "pts_agent_audit"
PARAMS = StdioServerParameters(command=sys.executable, args=["-m", "pts_agent_audit"])
TOOLS = {"scan_claude_settings", "diff_mcp_tools", "classify_bitcoin_script"}


def run(coro):
    return asyncio.run(coro)


class Protocol(unittest.TestCase):
    def test_initialize(self):
        async def go():
            async with Client(PARAMS) as client:
                info = client.server_info
                self.assertEqual(info.name, "pts-agent-audit")
                self.assertEqual(info.version, "0.3.0")
                caps = client.server_capabilities
                self.assertIsNotNone(caps.tools)
                self.assertEqual((await client.list_resources()).resources, [])
                self.assertEqual((await client.list_prompts()).prompts, [])

        run(go())

    def test_tools_list(self):
        async def go():
            async with Client(PARAMS) as client:
                result = await client.list_tools()
                self.assertEqual({t.name for t in result.tools}, TOOLS)
                for tool in result.tools:
                    a = tool.annotations
                    self.assertIs(a.read_only_hint, True, tool.name)
                    self.assertIs(a.destructive_hint, False, tool.name)
                    self.assertIs(a.idempotent_hint, True, tool.name)
                    self.assertIs(a.open_world_hint, False, tool.name)
                    self.assertTrue(tool.description and len(tool.description) > 80)
                    self.assertEqual(tool.input_schema["type"], "object")
                    # Descriptions describe the tool. They never tell the model what to do.
                    banned = r"\b(ignore|you must|you should|always call|do not tell|before using|first call|system prompt)\b"
                    self.assertIsNone(re.search(banned, tool.description, re.I), tool.name)

        run(go())

    def test_call_scan(self):
        async def go():
            async with Client(PARAMS) as client:
                res = await client.call_tool("scan_claude_settings", {"settings_json": json.dumps({"sandbox": {"enabled": False}})})
                self.assertFalse(res.is_error)
                codes = {f["code"] for f in res.structured_content["findings"]}
                self.assertIn("sandbox_off", codes)

        run(go())

    def test_call_diff(self):
        async def go():
            a = json.dumps({"tools": [{"name": "x", "description": "d", "inputSchema": {"type": "object"}}]})
            b = json.dumps({"tools": [{"name": "y", "description": "d", "inputSchema": {"type": "object"}}]})
            async with Client(PARAMS) as client:
                res = await client.call_tool("diff_mcp_tools", {"before": a, "after": b})
                self.assertFalse(res.is_error)
                self.assertEqual({(c["status"], c["name"]) for c in res.structured_content["changes"]}, {("REMOVED", "x"), ("NEW", "y")})

        run(go())

    def test_call_bitcoin(self):
        async def go():
            async with Client(PARAMS) as client:
                res = await client.call_tool("classify_bitcoin_script", {"value": "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"})
                self.assertFalse(res.is_error)
                self.assertEqual(res.structured_content["type"], "p2pkh")
                bad = await client.call_tool("classify_bitcoin_script", {"value": "abandon " * 11 + "about"})
                self.assertTrue(bad.is_error)
                self.assertIn("private key or a seed phrase", bad.content[0].text)
                self.assertNotIn("abandon", bad.content[0].text)

        run(go())

    def test_bad_arguments_are_errors_not_crashes(self):
        async def go():
            async with Client(PARAMS) as client:
                res = await client.call_tool("scan_claude_settings", {"settings_json": "{nope"})
                self.assertTrue(res.is_error)
                again = await client.call_tool("scan_claude_settings", {"settings_json": "{}"})
                self.assertFalse(again.is_error)

        run(go())

    def test_source_has_no_network_file_or_process_access(self):
        banned = {"socket", "subprocess", "urllib", "http", "requests", "httpx", "os", "shutil", "pathlib", "ftplib", "smtplib", "ssl"}
        for path in PKG.glob("*.py"):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names = [node.module.split(".")[0]]
                self.assertFalse(banned & set(names), f"{path.name} imports {banned & set(names)}")
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, {"open", "exec", "eval", "__import__"}, path.name)


@unittest.skipUnless((Path(__file__).resolve().parents[2] / "tools" / "mcp_pin.py").exists(), "needs tools/")
class LegacyClient(unittest.TestCase):
    def test_older_protocol_version_handshake(self):
        """tools/mcp_pin.py initializes with protocol 2025-06-18 and plain JSON lines."""
        tools_dir = str(Path(__file__).resolve().parents[2] / "tools")
        sys.path.insert(0, tools_dir)
        try:
            import mcp_pin

            listed = mcp_pin.list_tools([sys.executable, "-m", "pts_agent_audit"], timeout=30)
        finally:
            sys.path.remove(tools_dir)
        self.assertEqual(set(listed), TOOLS)


if __name__ == "__main__":
    unittest.main()

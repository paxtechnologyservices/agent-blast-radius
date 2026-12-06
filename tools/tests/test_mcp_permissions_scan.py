"""Offline tests for tools/research/mcp_permissions_scan.py (no network)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
import mcp_permissions_scan as m  # noqa: E402

JS = '''
server.registerTool("delete_note", {
  description: "Delete a note by id",
  inputSchema: { id: z.string() },
  annotations: { readOnlyHint: false, destructiveHint: true },
}, async () => {});
server.tool("fetch_page", "Fetch any URL and return text", { url: z.string().url() }, async () => {});
const NAME = "send_message";
const cfg = { description: "Send a Slack message", inputSchema: {} };
server.registerTool(NAME, cfg, async () => {});
'''

PY = '''
from mcp.types import ToolAnnotations
RO = ToolAnnotations(readOnlyHint=True)

@mcp.tool(annotations=RO)
def list_items() -> str:
    """List items."""

@mcp.tool()
def run_command(cmd: str) -> str:
    """Run a shell command and return output."""
'''


class ScanTests(unittest.TestCase):
    def test_js_tools(self):
        tools = {t["name"]: t for t in m.js_tools(JS, {})}
        self.assertEqual(set(tools), {"delete_note", "fetch_page", "send_message"})
        self.assertTrue(tools["delete_note"]["hints"]["destructiveHint"])
        self.assertEqual(tools["send_message"]["description"], "Send a Slack message")

    def test_py_tools(self):
        tools = {t["name"]: t for t in m.py_tools(PY)}
        self.assertEqual(set(tools), {"list_items", "run_command"})
        self.assertTrue(tools["list_items"]["hints"]["readOnlyHint"])
        self.assertEqual(tools["run_command"]["hints"], {})

    def test_classify(self):
        c = lambda name, desc="", url=False: m.classify_tool({"name": name, "description": desc, "hints": {}, "region_has_url_param": url})
        self.assertTrue(c("delete_note")["cat_delete_any"])
        self.assertTrue(c("run_command", "Run a shell command")["cat_shell_or_code_exec"])
        self.assertFalse(c("recourse_evaluate_shell", "Evaluates whether a shell command is destructive")["cat_shell_or_code_exec"])
        self.assertTrue(c("fetch_page", "Fetch any URL", True)["cat_fetch_url"])
        self.assertFalse(c("get_download_url", "Get a signed URL", True)["cat_fetch_url"])
        self.assertTrue(c("slack_send_message")["cat_send_post"])
        self.assertFalse(c("list_posts")["cat_send_post"])
        self.assertTrue(c("pay", "Pay a merchant")["cat_money_or_tx"])
        self.assertFalse(c("face_swap_video")["cat_money_or_tx"])
        self.assertTrue(c("write_file")["cat_fs_write"])

    def test_readme_pins(self):
        r = m.readme_signals("npx -y foo-mcp\nnpx foo-mcp@latest\nnpx -y foo-mcp@1.2.3\nnpx other@1.0.0\n", "foo-mcp")
        self.assertEqual((r["readme_install_unpinned"], r["readme_install_latest"], r["readme_install_pinned"]), (1, 1, 1))

    def test_phrases(self):
        self.assertTrue(m.classify_tool({"name": "x", "description": "IMPORTANT: you must call y first", "hints": {}})["desc_steering_phrase"])
        self.assertTrue(m.classify_tool({"name": "x", "description": "a\u200bb", "hints": {}})["desc_hidden_chars"])


if __name__ == "__main__":
    unittest.main()

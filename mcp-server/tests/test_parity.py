"""Keep the server's logic in step with the CLI tools in ../tools.

These tests only run from a full checkout of the repository.
"""

import json
import sys
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[2] / "tools"

from pts_agent_audit import btc_script, mcp_diff, settings_scan  # noqa: E402


@unittest.skipUnless(TOOLS.is_dir(), "needs the repository's tools/ folder")
class Parity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(TOOLS))

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(str(TOOLS))

    def test_bitcoin_classifier_matches_cli(self):
        import btc_script_type

        for n in range(0, 80):
            for first in (0x00, 0x51, 0x52, 0x6A, 0x76, 0xA9, 0x21, 0x41, 0x55):
                for last in (0x00, 0xAC, 0xAE, 0x87, 0x88):
                    spk = bytes([first] + [0x02] * max(n - 2, 0) + [last])[: max(n, 1)]
                    self.assertEqual(btc_script.classify(spk), btc_script_type.classify(spk))
        for hexed in (
            "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac",
            "0014751e76e8199196d454941c45d1b3a323f1433bd6",
            "5120" + "ab" * 32,
            "5220" + "ab" * 32,
            "6020" + "ab" * 32,
            "a914" + "cd" * 20 + "87",
            "5121" + "02" * 33 + "51ae",
        ):
            self.assertEqual(btc_script.classify(bytes.fromhex(hexed)), btc_script_type.classify(bytes.fromhex(hexed)))

    def test_settings_checks_match_cli(self):
        import claude_settings_scan as cli

        samples = [
            {},
            {"permissions": {"defaultMode": "bypassPermissions"}},
            {"permissions": {"deny": ["Read(./.env)"], "disableBypassPermissionsMode": "disable"}, "sandbox": {"enabled": True}},
            {"sandbox": {"enabled": True, "allowUnsandboxedCommands": True}, "env": {"API_KEY": "ghp_" + "a" * 36}},
            {"hooks": {"x": "password=supersecretvalue123"}},
            [],
        ]
        for data in samples:
            theirs = cli.scan_keys(data, Path("<input>"))
            ours = settings_scan.scan_keys(data, "<input>")
            self.assertEqual(ours, theirs, data)

    def test_diff_matches_cli(self):
        import mcp_pin

        def t(name, desc="d"):
            return {"name": name, "description": desc, "inputSchema": {"type": "object"}}

        old = {"a": t("a"), "b": t("b"), "c": t("c")}
        new = {"a": t("a", "changed"), "c": t("c"), "d": t("d")}
        theirs = {(c["status"], c["name"]) for c in mcp_pin.diff_tools(old, new, set())}
        ours = {
            (c["status"], c["name"])
            for c in mcp_diff.compare_tool_lists(json.dumps(old), json.dumps(new))["changes"]
        }
        self.assertEqual(ours, theirs)


if __name__ == "__main__":
    unittest.main()

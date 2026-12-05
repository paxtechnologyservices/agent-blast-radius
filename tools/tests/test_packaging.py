#!/usr/bin/env python3
"""Keep the curl-able copies identical to the installable package modules."""

from __future__ import annotations

import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]

PAIRS = (
    ("mcp_pin.py", "mcp-pin/mcp_pin.py"),
    ("btc_script_type.py", "btc-script-type/btc_script_type.py"),
    ("claude_settings_scan.py", "claude-settings-scan/claude_settings_scan.py"),
)


class PackagingTest(unittest.TestCase):
    def test_package_copies_match(self):
        for left, right in PAIRS:
            with self.subTest(left=left, right=right):
                self.assertEqual(
                    (TOOLS / left).read_bytes(),
                    (TOOLS / right).read_bytes(),
                    f"{left} and {right} have drifted; copy the canonical file both ways",
                )


if __name__ == "__main__":
    unittest.main()

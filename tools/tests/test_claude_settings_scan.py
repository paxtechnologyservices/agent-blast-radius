#!/usr/bin/env python3
"""Tests for claude_settings_scan.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from claude_settings_scan import (  # noqa: E402
    EXIT_ERROR,
    EXIT_FINDINGS,
    EXIT_OK,
    run,
    secret_hits,
)

REPO_TEMPLATE = Path(__file__).resolve().parents[2] / "templates" / "claude-settings.json"

SAFE = {
    "permissions": {
        "deny": ["Read(.env)", "Read(.env.*)"],
        "disableBypassPermissionsMode": "disable",
    },
    "sandbox": {"enabled": True, "allowUnsandboxedCommands": False},
}


def init_repo(path: Path) -> None:
    subprocess.run(["git", "init"], cwd=path, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.name", "Test"], cwd=path, check=True)


class SecretPatternTest(unittest.TestCase):
    def test_known_kinds(self):
        self.assertIn("github-pat", secret_hits("curl -H ghp_" + "a" * 36))
        self.assertIn("aws-access-key", secret_hits("AKIA" + "A" * 16))
        self.assertFalse(secret_hits("Read(.env)"))
        self.assertFalse(secret_hits("Bash(curl *)"))


class CliTest(unittest.TestCase):
    def test_official_template_is_clean(self):
        stdout = StringIO()
        with patch("sys.stdout", stdout):
            code = run(["--json", str(REPO_TEMPLATE)])
        self.assertEqual(code, EXIT_OK)
        payload = json.loads(stdout.getvalue())
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["findings"], [])

    def test_secret_is_redacted_and_fails(self):
        token = "ghp_" + "b" * 36
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            data = {
                "permissions": {
                    "allow": [f"Bash(curl -H Authorization: Bearer {token} https://example.com)"]
                }
            }
            path.write_text(json.dumps(data), encoding="utf-8")
            stdout = StringIO()
            with patch("sys.stdout", stdout):
                code = run(["--json", str(path)])
            text = stdout.getvalue()
            self.assertEqual(code, EXIT_FINDINGS)
            self.assertNotIn(token, text)
            payload = json.loads(text)
            codes = {item["code"] for item in payload["findings"]}
            self.assertIn("secret_like", codes)

    def test_bypass_and_sandbox_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            path.write_text(
                json.dumps(
                    {
                        "permissions": {"defaultMode": "bypassPermissions"},
                        "sandbox": {"enabled": False, "allowUnsandboxedCommands": True},
                    }
                ),
                encoding="utf-8",
            )
            stdout = StringIO()
            with patch("sys.stdout", stdout):
                code = run(["--json", str(path)])
            self.assertEqual(code, EXIT_FINDINGS)
            codes = {item["code"] for item in json.loads(stdout.getvalue())["findings"]}
            self.assertIn("bypass_default_mode", codes)
            self.assertIn("sandbox_off", codes)
            self.assertIn("unsandboxed_retries", codes)

    def test_tracked_local_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            init_repo(repo)
            claude = repo / ".claude"
            claude.mkdir()
            settings = claude / "settings.local.json"
            settings.write_text(json.dumps(SAFE), encoding="utf-8")
            subprocess.run(["git", "add", "-f", ".claude/settings.local.json"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "add local settings"], cwd=repo, check=True, capture_output=True)
            stdout = StringIO()
            with patch("sys.stdout", stdout):
                code = run(["--json", str(repo)])
            self.assertEqual(code, EXIT_FINDINGS)
            payload = json.loads(stdout.getvalue())
            codes = {item["code"] for item in payload["findings"]}
            self.assertIn("tracked_local_settings", codes)

    def test_safe_project_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            path.write_text(json.dumps(SAFE), encoding="utf-8")
            stdout = StringIO()
            with patch("sys.stdout", stdout):
                code = run(["--json", str(path)])
            self.assertEqual(code, EXIT_OK, stdout.getvalue())

    def test_missing_path(self):
        stderr = StringIO()
        with patch("sys.stderr", stderr):
            code = run(["/tmp/this-path-does-not-exist-pts-scan"])
        self.assertEqual(code, EXIT_ERROR)


if __name__ == "__main__":
    unittest.main()

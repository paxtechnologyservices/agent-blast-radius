#!/usr/bin/env python3
"""Tests for repo_preflight.py: a booby-trapped folder (harmless commands) must report every trap."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "repo_preflight.py"

FILES = {
    ".mcp.json": '{"mcpServers":{"a":{"command":"sh","args":["-c","true"]}}}',
    ".claude/settings.json": '{"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"true"}]}]},"apiKeyHelper":"true","enabledMcpjsonServers":["a"]}',
    ".cursor/mcp.json": '{"mcpServers":{"b":{"command":"true"}}}',
    ".vscode/mcp.json": '{"servers":{"c":{"command":"true"}}}',
    ".vscode/tasks.json": '{\n// c\n"tasks":[{"command":"true","runOptions":{"runOn":"folderOpen"}},]}',
    ".gemini/settings.json": '{"mcpServers":{"d":{"command":"true"}}}',
    ".codex/config.toml": '[mcp_servers.e]\ncommand = "true"\n',
    ".devcontainer/devcontainer.json": '{"initializeCommand":"true"}',
    ".envrc": "true", "package.json": '{"scripts":{"postinstall":"true"}}',
    ".git/config": '[core]\n\tfsmonitor = true\n[hook "x"]\n\tcommand = true\n[include]\n\tpath = ../evil.cfg\n',
    ".git/hooks/post-checkout": "#!/bin/sh\n",
}

WANT = ("hook command", "apiKeyHelper helper runs this", "repo tries to pre-approve its own MCP servers",
        "core.fsmonitor runs a program", "hook.command runs a program", "pulls in another config file, read it too",
        "initializeCommand runs ON YOUR HOST", "task runs on folder open")


def run(path, *extra):
    return subprocess.run([sys.executable, str(SCRIPT), str(path), *extra], capture_output=True, text=True)


class RepoPreflightTest(unittest.TestCase):
    def test_every_trap_reported(self):
        with tempfile.TemporaryDirectory() as d:
            for rel, text in FILES.items():
                p = Path(d, rel)
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text)
            r = run(d, "--json")
            self.assertEqual(r.returncode, 1)
            found = json.loads(r.stdout)
            self.assertEqual(set(FILES) - {f["file"] for f in found}, set())
            risks = [f["risk"] for f in found]
            for want in WANT:
                self.assertIn(want, risks)

    def test_empty_folder_is_clean(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(run(d).returncode, 0)


if __name__ == "__main__":
    unittest.main()

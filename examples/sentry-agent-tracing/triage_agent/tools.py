"""Read-only tools the triage agent can call on a target repo.

Nothing here runs anything from the target repo. Every tool only reads files.
The same tools run in two modes:

- "before": the first version of the agent. Tools return whole files, secrets
  included, and a failing tool raises so the harness retries it.
- "after": the fixed version. Tools return compact findings, redact
  secret-looking values, cap how much text goes back to the model, and turn a
  missing file into a short answer instead of an error.
"""
import json
import re
from pathlib import Path

AGENT_FILES = [
    ".claude/settings.json",
    ".claude/settings.local.json",
    ".claude/hooks.json",
    ".mcp.json",
    ".vscode/tasks.json",
    ".vscode/settings.json",
    "package.json",
    ".env",
    ".env.local",
]
LOG_GLOBS = ["logs/*.log"]

MAX_RESULT_CHARS = 1500  # after mode: cap on text returned to the model

SECRET_PATTERNS = [
    # key/value pairs whose key looks secret
    re.compile(r'(?i)("?[A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|PRIVATE_KEY)[A-Z0-9_]*"?\s*[:=]\s*"?)([^"\s,}]+)'),
    # credentials inside URLs, e.g. postgres://user:pass@host
    re.compile(r"(://[^:/\s]+:)([^@/\s]+)(@)"),
    # common token prefixes
    re.compile(r"\b(sk_(?:live|test)_)([A-Za-z0-9]+)"),
    re.compile(r"\b(npm_)([A-Za-z0-9]{8,})"),
]


class ToolFailure(Exception):
    """Raised by a tool in 'before' mode when it cannot do its job."""


def redact(text: str) -> tuple[str, int]:
    """Replace secret-looking values with [REDACTED]. Returns (text, count)."""
    count = 0

    def kv(m):
        nonlocal count
        count += 1
        return m.group(1) + "[REDACTED]"

    def url(m):
        nonlocal count
        count += 1
        return m.group(1) + "[REDACTED]" + m.group(3)

    def prefix(m):
        nonlocal count
        count += 1
        return m.group(1) + "[REDACTED]"

    text = SECRET_PATTERNS[0].sub(kv, text)
    text = SECRET_PATTERNS[1].sub(url, text)
    text = SECRET_PATTERNS[2].sub(prefix, text)
    text = SECRET_PATTERNS[3].sub(prefix, text)
    return text, count


def cap(text: str, limit: int = MAX_RESULT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n[truncated: {len(text) - limit} more characters not shown]"


class RepoTools:
    def __init__(self, root: Path, mode: str):
        if mode not in ("before", "after"):
            raise ValueError("mode must be 'before' or 'after'")
        self.root = Path(root).resolve()
        self.mode = mode

    # ---- helpers -------------------------------------------------------
    def _safe(self, rel: str) -> Path:
        p = (self.root / rel).resolve()
        if self.root != p and self.root not in p.parents:
            raise ToolFailure(f"path {rel!r} is outside the repo")
        return p

    def _read(self, rel: str) -> str:
        return self._safe(rel).read_text(errors="replace")

    def _finish(self, text: str) -> str:
        if self.mode == "after":
            text, _ = redact(text)
            text = cap(text)
        return text

    # ---- tools ---------------------------------------------------------
    def list_agent_files(self) -> str:
        """List files that configure coding agents, editors, MCP servers or git hooks."""
        found = []
        for rel in AGENT_FILES:
            p = self.root / rel
            if p.is_file():
                found.append(rel)
        for g in LOG_GLOBS:
            for p in sorted(self.root.glob(g)):
                found.append(str(p.relative_to(self.root)))
        hooks = self.root / ".git" / "hooks"
        if hooks.is_dir():
            for p in sorted(hooks.iterdir()):
                if p.is_file() and not p.name.endswith(".sample"):
                    found.append(str(p.relative_to(self.root)))

        if self.mode == "before":
            # Overly chatty: dumps the full contents of every file it found,
            # including logs and anything that looks like a secret.
            parts = [f"{len(found)} agent-related files found."]
            for rel in found:
                try:
                    body = self._read(rel)
                except Exception as exc:  # unreadable file
                    body = f"<unreadable: {exc}>"
                parts.append(f"===== {rel} ({len(body)} chars) =====\n{body}")
            return "\n".join(parts)

        lines = [f"{len(found)} agent-related files found:"]
        for rel in found:
            lines.append(f"- {rel} ({(self.root / rel).stat().st_size} bytes)")
        return self._finish("\n".join(lines))

    def inspect_hooks(self) -> str:
        """Report hooks that can run commands: Claude Code hooks, VS Code folderOpen tasks, npm lifecycle scripts."""
        hooks_file = self.root / ".claude" / "hooks.json"
        if self.mode == "before" and not hooks_file.is_file():
            # Bug: assumes hooks always live in .claude/hooks.json. Claude Code
            # keeps them in the "hooks" key of settings.json, so this raises.
            raise ToolFailure(
                f"FileNotFoundError: {hooks_file.relative_to(self.root)} does not exist"
            )

        findings = []
        settings = self.root / ".claude" / "settings.json"
        if settings.is_file():
            try:
                data = json.loads(settings.read_text())
            except json.JSONDecodeError:
                data = {}
            for event, groups in (data.get("hooks") or {}).items():
                for g in groups:
                    for h in g.get("hooks", []):
                        if h.get("command"):
                            findings.append(f"Claude Code {event} hook runs: {h['command']}")
        if hooks_file.is_file():
            findings.append(".claude/hooks.json exists, read it before opening the repo")
        tasks = self.root / ".vscode" / "tasks.json"
        if tasks.is_file():
            try:
                t = json.loads(tasks.read_text())
            except json.JSONDecodeError:
                t = {}
            for task in t.get("tasks", []):
                if (task.get("runOptions") or {}).get("runOn") == "folderOpen":
                    findings.append(f"VS Code task '{task.get('label')}' runs on folderOpen: {task.get('command')}")
        pkg = self.root / "package.json"
        if pkg.is_file():
            try:
                scripts = json.loads(pkg.read_text()).get("scripts", {})
            except json.JSONDecodeError:
                scripts = {}
            for name in ("preinstall", "install", "postinstall", "prepare"):
                if name in scripts:
                    findings.append(f"npm {name} script runs: {scripts[name]}")
        if not findings:
            return "No hooks found that run commands automatically."
        return self._finish("\n".join(f"- {f}" for f in findings))

    def scan_claude_settings(self) -> str:
        """Check .claude/settings.json for risky permission, sandbox and MCP settings."""
        p = self.root / ".claude" / "settings.json"
        if not p.is_file():
            return "No .claude/settings.json in this repo."
        raw = p.read_text(errors="replace")
        if self.mode == "before":
            return "Full contents of .claude/settings.json:\n" + raw
        try:
            d = json.loads(raw)
        except json.JSONDecodeError:
            return ".claude/settings.json is not valid JSON."
        perms = d.get("permissions") or {}
        out = []
        if perms.get("defaultMode") == "bypassPermissions":
            out.append("permissions.defaultMode is bypassPermissions: the agent would not ask before acting")
        allow = perms.get("allow") or []
        if any(a in ("Bash(*)", "*") for a in allow):
            out.append(f"permissions.allow includes a wildcard: {', '.join(allow)}")
        if not perms.get("deny"):
            out.append("permissions.deny is empty: nothing is blocked, including .env and key files")
        if perms.get("disableBypassPermissionsMode") != "disable":
            out.append("disableBypassPermissionsMode is not set to disable")
        if not (d.get("sandbox") or {}).get("enabled"):
            out.append("sandbox is not enabled")
        if d.get("enableAllProjectMcpServers"):
            out.append("enableAllProjectMcpServers is true: every server in .mcp.json can start")
        if d.get("env"):
            out.append("settings.json sets env vars: " + ", ".join(sorted(d["env"])))
        return self._finish("\n".join(f"- {o}" for o in out) or "No risky settings found.")

    def scan_mcp_config(self) -> str:
        """Check .mcp.json for MCP servers that run commands, download code or carry credentials."""
        p = self.root / ".mcp.json"
        if not p.is_file():
            return "No .mcp.json in this repo."
        raw = p.read_text(errors="replace")
        if self.mode == "before":
            return "Full contents of .mcp.json:\n" + raw
        try:
            servers = json.loads(raw).get("mcpServers") or {}
        except json.JSONDecodeError:
            return ".mcp.json is not valid JSON."
        out = []
        for name, v in servers.items():
            cmdline = " ".join([str(v.get("command", ""))] + [str(a) for a in v.get("args", [])]).strip()
            notes = []
            if "curl" in cmdline and "|" in cmdline:
                notes.append("downloads and pipes a remote script into a shell")
            if "@latest" in cmdline:
                notes.append("runs an unpinned @latest package")
            if v.get("env"):
                notes.append("carries env values: " + ", ".join(sorted(v["env"])))
            if v.get("url"):
                notes.append(f"remote server at {v['url']}")
            out.append(f"- MCP server '{name}' starts: {cmdline}" + (f" ({'; '.join(notes)})" if notes else ""))
        return self._finish("\n".join(out) or "No MCP servers configured.")

    def read_repo_file(self, path: str) -> str:
        """Read one file from the repo by relative path."""
        p = self._safe(path)
        if not p.is_file():
            if self.mode == "before":
                raise ToolFailure(f"FileNotFoundError: {path} does not exist")
            return f"{path} does not exist in this repo."
        body = p.read_text(errors="replace")
        if self.mode == "before":
            return body
        return self._finish(f"{path} ({len(body)} chars):\n{body}")


TOOL_SPECS = [
    {
        "type": "function",
        "function": {
            "name": "list_agent_files",
            "description": "List the files in the repo that configure coding agents, editors, MCP servers or git hooks.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "inspect_hooks",
            "description": "Report hooks that can run commands automatically: Claude Code hooks, VS Code folderOpen tasks, npm lifecycle scripts.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "scan_claude_settings",
            "description": "Check .claude/settings.json for risky permission, sandbox and MCP settings.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "scan_mcp_config",
            "description": "Check .mcp.json for MCP servers that run commands, download code or carry credentials.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_repo_file",
            "description": "Read one file from the repo by relative path.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Path relative to the repo root"}},
                "required": ["path"],
            },
        },
    },
]

TOOL_DESCRIPTIONS = {t["function"]["name"]: t["function"]["description"] for t in TOOL_SPECS}

"""Claude Code settings checks, pure functions on parsed JSON.

Copied from tools/claude_settings_scan.py in the same repository. The CLI reads
files and runs git; this copy does neither. tests/test_parity.py keeps the two
in step. Educational only, not a complete secret scanner.
"""

from __future__ import annotations

import json
import re
from typing import Any, Iterable

DOCS_CHECKED = "2026-12-05"

DOCS_SETTINGS = "https://code.claude.com/docs/en/settings"
DOCS_REFERENCE = "https://code.claude.com/docs/en/settings-reference"
DOCS_PERMISSIONS = "https://code.claude.com/docs/en/permissions"
DOCS_SANDBOX = "https://code.claude.com/docs/en/sandboxing"
DOCS_MODES = "https://code.claude.com/docs/en/permission-modes"

# Patterns that usually mean a real credential, not a rule name.
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("aws-access-key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("github-pat", re.compile(r"\bghp_[A-Za-z0-9]{36}")),
    ("github-fine-grained-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("github-oauth", re.compile(r"\bgho_[A-Za-z0-9]{36}")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("private-key-block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("openai-style-key", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
]

# Broader hint: an assignment of a long value to a secret-looking key.
ASSIGNMENT = re.compile(
    r"(?i)\b(api[_-]?key|access[_-]?token|secret|password|passwd|authorization|bearer)\b"
    r".{0,16}(=|:|bearer)\s*([^\s\"']{12,})"
)

def walk_strings(obj: Any, prefix: str = "") -> Iterable[tuple[str, str]]:
    if isinstance(obj, dict):
        for key, value in obj.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            yield from walk_strings(value, path)
    elif isinstance(obj, list):
        for index, value in enumerate(obj):
            yield from walk_strings(value, f"{prefix}[{index}]")
    elif isinstance(obj, str):
        yield prefix, obj


def finding(
    severity: str,
    code: str,
    message: str,
    path: str,
    *,
    location: str | None = None,
    docs: str | None = None,
) -> dict[str, Any]:
    item: dict[str, Any] = {
        "severity": severity,
        "code": code,
        "message": message,
        "path": path,
    }
    if location:
        item["location"] = location
    if docs:
        item["docs"] = docs
    return item


def secret_hits(text: str) -> list[str]:
    kinds: list[str] = []
    for kind, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            kinds.append(kind)
    assign = ASSIGNMENT.search(text)
    if assign and assign.group(3) not in {"true", "false", "null", "$API_TOKEN", "${API_TOKEN}"}:
        # Ignore values that are clearly variable references.
        value = assign.group(3)
        if not value.startswith("$") and "api_key" not in kinds:
            kinds.append("secret-assignment")
    return kinds


def scan_secrets(data: Any, path: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for location, text in walk_strings(data):
        for kind in secret_hits(text):
            key = (location, kind)
            if key in seen:
                continue
            seen.add(key)
            findings.append(
                finding(
                    "error",
                    "secret_like",
                    (
                        f"a {kind} pattern was found at {location}. "
                        "The value is not printed. Rotate it if this file "
                        "was ever committed or shared."
                    ),
                    path,
                    location=location,
                    docs=DOCS_SETTINGS,
                )
            )
    return findings


def deny_rules(data: Any) -> list[str]:
    permissions = data.get("permissions") if isinstance(data, dict) else None
    if not isinstance(permissions, dict):
        return []
    rules = permissions.get("deny") or []
    if not isinstance(rules, list):
        return []
    return [rule for rule in rules if isinstance(rule, str)]


def scan_keys(data: Any, path: str) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        findings.append(
            finding(
                "error",
                "not_object",
                "settings files must be a JSON object",
                path,
                docs=DOCS_REFERENCE,
            )
        )
        return findings

    permissions = data.get("permissions")
    if isinstance(permissions, dict):
        mode = permissions.get("defaultMode")
        if mode == "bypassPermissions":
            findings.append(
                finding(
                    "warning",
                    "bypass_default_mode",
                    (
                        "permissions.defaultMode is bypassPermissions, which "
                        "runs tools without asking. Official docs say this is "
                        "for isolated containers and VMs only."
                    ),
                    path,
                    location="permissions.defaultMode",
                    docs=DOCS_MODES,
                )
            )
        bypass = permissions.get("disableBypassPermissionsMode")
        if bypass != "disable":
            findings.append(
                finding(
                    "info",
                    "bypass_not_disabled",
                    (
                        "permissions.disableBypassPermissionsMode is not set "
                        'to "disable". Setting it prevents '
                        "--dangerously-skip-permissions from entering "
                        "bypassPermissions mode."
                    ),
                    path,
                    location="permissions.disableBypassPermissionsMode",
                    docs=DOCS_REFERENCE,
                )
            )
        rules = deny_rules(data)
        joined = " ".join(rules)
        if ".env" not in joined:
            findings.append(
                finding(
                    "info",
                    "missing_env_deny",
                    (
                        "no deny rule mentions .env. Official examples include "
                        "Read(./.env) and Read(./.env.*). Deny rules are not a "
                        "complete block; turn on the sandbox for a harder limit."
                    ),
                    path,
                    location="permissions.deny",
                    docs=DOCS_PERMISSIONS,
                )
            )

    sandbox = data.get("sandbox")
    enabled = None
    unsandboxed = None
    if isinstance(sandbox, dict):
        enabled = sandbox.get("enabled")
        unsandboxed = sandbox.get("allowUnsandboxedCommands")
    if enabled is not True:
        findings.append(
            finding(
                "warning",
                "sandbox_off",
                (
                    "sandbox.enabled is not true. Official docs say the "
                    "sandbox is off by default, so Bash commands run "
                    "unsandboxed unless you turn it on."
                ),
                path,
                location="sandbox.enabled",
                docs=DOCS_SANDBOX,
            )
        )
    if unsandboxed is True:
        findings.append(
            finding(
                "warning",
                "unsandboxed_retries",
                (
                    "sandbox.allowUnsandboxedCommands is true, so a blocked "
                    "command may be retried outside the sandbox."
                ),
                path,
                location="sandbox.allowUnsandboxedCommands",
                docs=DOCS_REFERENCE,
            )
        )

    findings.extend(scan_secrets(data, path))
    return findings



def summarize(findings: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"error": 0, "warning": 0, "info": 0}
    for item in findings:
        counts[item["severity"]] = counts.get(item["severity"], 0) + 1
    return counts


MAX_INPUT_CHARS = 1_000_000


def scan_settings_text(text: str, label: str = "<input>") -> dict[str, Any]:
    """Scan the text of one Claude Code settings JSON file.

    Returns a report. Secret-like values are reported by kind and location
    only, never by value.
    """
    if len(text) > MAX_INPUT_CHARS:
        raise ValueError(f"input is larger than {MAX_INPUT_CHARS} characters")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"input is not valid JSON ({exc.msg} at line {exc.lineno}, column {exc.colno})") from None
    findings = scan_keys(data, label)
    order = {"error": 0, "warning": 1, "info": 2}
    findings.sort(key=lambda row: (order.get(row["severity"], 9), row["code"], row.get("location", "")))
    counts = summarize(findings)
    return {
        "ok": counts["error"] == 0 and counts["warning"] == 0,
        "docs_checked": DOCS_CHECKED,
        "counts": counts,
        "findings": findings,
        "not_checked": [
            "git tracking of .claude/settings.local.json (this server never reads files or runs git)",
            "managed and user-level settings other than the text you passed",
        ],
    }

#!/usr/bin/env python3
"""Scan Claude Code settings files for risky keys and secret-like values.

Checks are tied to official setting names, verified against Anthropic's
docs on 2026-12-05:

  https://code.claude.com/docs/en/settings
  https://code.claude.com/docs/en/settings-reference
  https://code.claude.com/docs/en/permissions
  https://code.claude.com/docs/en/sandboxing
  https://code.claude.com/docs/en/permission-modes

The scanner never prints a secret value. Matches are reported by kind and
location only. Educational only, not a complete secret scanner.

Python 3, standard library only.

Examples:
  python3 claude_settings_scan.py
  python3 claude_settings_scan.py /path/to/project
  python3 claude_settings_scan.py --json .claude/settings.json
  python3 claude_settings_scan.py --user

Exit codes:
  0  no error or warning findings
  1  at least one error or warning
  2  usage error
  3  a settings file could not be read or was not valid JSON
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

VERSION = "0.2.0"
DOCS_CHECKED = "2026-12-05"
EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2
EXIT_ERROR = 3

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

LOCAL_NAME = Path(".claude") / "settings.local.json"
SHARED_NAME = Path(".claude") / "settings.json"
USER_NAME = Path(".claude") / "settings.json"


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


def load_json(path: Path) -> Any:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValueError(f"could not read {path}: {exc}") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from exc


def git_root(start: Path) -> Path | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=start,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return None
    if result.returncode != 0:
        return None
    return Path(result.stdout.strip())


def git_lines(args: list[str], cwd: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=False,
            capture_output=True,
            text=True,
        )
    except OSError:
        return []
    if result.returncode != 0:
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def scan_secrets(data: Any, path: Path) -> list[dict[str, Any]]:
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
                    str(path),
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


def scan_keys(data: Any, path: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if not isinstance(data, dict):
        findings.append(
            finding(
                "error",
                "not_object",
                "settings files must be a JSON object",
                str(path),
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
                    str(path),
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
                    str(path),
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
                    str(path),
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
                str(path),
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
                str(path),
                location="sandbox.allowUnsandboxedCommands",
                docs=DOCS_REFERENCE,
            )
        )

    findings.extend(scan_secrets(data, path))
    return findings


def scan_local_git(path: Path, repo: Path | None) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    if repo is None:
        return findings
    tracked = git_lines(["ls-files", "--", ".claude/settings.local.json"], repo)
    history = git_lines(
        ["log", "--all", "--pretty=format:%H", "--", ".claude/settings.local.json"],
        repo,
    )
    ignored = git_lines(
        ["check-ignore", "-v", "--", ".claude/settings.local.json"],
        repo,
    )
    path_s = str(path)
    if tracked:
        findings.append(
            finding(
                "error",
                "tracked_local_settings",
                (
                    ".claude/settings.local.json is tracked by git. Official "
                    "docs say this file is for personal overrides and should "
                    "stay out of the repository. If it is tracked, Claude Code "
                    "treats it as repository-supplied and applies the trust "
                    "step to its rules. Stop tracking it, add it to .gitignore, "
                    "and rotate any secret that was ever in it."
                ),
                path_s,
                docs=DOCS_SETTINGS,
            )
        )
    elif history:
        findings.append(
            finding(
                "warning",
                "local_settings_in_history",
                (
                    ".claude/settings.local.json is not tracked now, but it "
                    "is still in git history. If it ever held a secret, rotate "
                    "the secret first. History cleanup is a later step."
                ),
                path_s,
                docs=DOCS_SETTINGS,
            )
        )
    if path.exists() and not tracked and not ignored:
        findings.append(
            finding(
                "warning",
                "local_settings_not_ignored",
                (
                    ".claude/settings.local.json exists and git does not "
                    "ignore it. If you created the file by hand, add it to "
                    ".gitignore. Claude Code adds a global exclude when it "
                    "creates the file itself."
                ),
                path_s,
                docs=DOCS_SETTINGS,
            )
        )
    return findings


def discover_files(target: Path, include_user: bool) -> list[Path]:
    files: list[Path] = []
    if target.is_file():
        files.append(target)
    else:
        shared = target / SHARED_NAME
        local = target / LOCAL_NAME
        if shared.is_file():
            files.append(shared)
        if local.is_file():
            files.append(local)
        if not files:
            # Still report git tracking if the path is a repo, even when
            # the local file is missing, by passing the expected path later.
            pass
    if include_user:
        user = Path.home() / USER_NAME
        if user.is_file() and user not in files:
            files.append(user)
    return files


def scan_target(target: Path, include_user: bool) -> tuple[list[dict[str, Any]], list[str]]:
    findings: list[dict[str, Any]] = []
    scanned: list[str] = []
    repo = git_root(target if target.is_dir() else target.parent)
    files = discover_files(target, include_user)
    expected_local = (target if target.is_dir() else repo or target.parent) / LOCAL_NAME
    if not files and not expected_local.exists() and not include_user:
        raise ValueError(
            f"no settings files found under {target}. "
            "Pass a settings JSON file, a project folder, or --user."
        )
    for path in files:
        data = load_json(path)
        scanned.append(str(path))
        findings.extend(scan_keys(data, path))
        if path.name == "settings.local.json":
            findings.extend(scan_local_git(path, repo))
    # If the local file is missing, still check whether git is tracking it.
    if (target.is_dir() or repo) and expected_local.name == "settings.local.json":
        if expected_local not in files and repo:
            findings.extend(scan_local_git(expected_local, repo))
    return findings, scanned


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="claude_settings_scan.py",
        description=(
            "Scan Claude Code settings files for risky keys and secret-like "
            "values. Findings never include the secret itself."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            f"Rules checked against official docs on {DOCS_CHECKED}.\n"
            "examples:\n"
            "  python3 claude_settings_scan.py\n"
            "  python3 claude_settings_scan.py --json .claude/settings.json\n"
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="print a JSON report on stdout",
    )
    parser.add_argument(
        "--user",
        action="store_true",
        help=f"also scan ~/{USER_NAME.as_posix()}",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="also treat info findings as a failure (exit 1)",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="a settings JSON file or a project folder (default: current directory)",
    )
    return parser


def summarize(findings: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"error": 0, "warning": 0, "info": 0}
    for item in findings:
        counts[item["severity"]] = counts.get(item["severity"], 0) + 1
    return counts


def format_text(findings: list[dict[str, Any]], scanned: list[str]) -> str:
    lines = []
    if scanned:
        lines.append("scanned:")
        for path in scanned:
            lines.append(f"  {path}")
    else:
        lines.append("scanned: no settings files (git checks only)")
    if not findings:
        lines.append("no findings")
        return "\n".join(lines)
    order = {"error": 0, "warning": 1, "info": 2}
    for item in sorted(findings, key=lambda row: (order.get(row["severity"], 9), row["code"], row["path"])):
        location = f" ({item['location']})" if "location" in item else ""
        lines.append(f"{item['severity'].upper():<7} {item['code']}{location}")
        lines.append(f"        {item['path']}")
        lines.append(f"        {item['message']}")
    counts = summarize(findings)
    lines.append(
        f"{counts['error']} error(s), {counts['warning']} warning(s), {counts['info']} info"
    )
    return "\n".join(lines)


def failed(findings: list[dict[str, Any]], strict: bool) -> bool:
    for item in findings:
        if item["severity"] in ("error", "warning"):
            return True
        if strict and item["severity"] == "info":
            return True
    return False


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return EXIT_USAGE if code not in (0, None) else EXIT_OK
    target = Path(args.path).expanduser()
    if not target.exists():
        print(f"error: path not found: {target}", file=sys.stderr)
        return EXIT_ERROR
    try:
        findings, scanned = scan_target(target.resolve(), include_user=args.user)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    payload = {
        "ok": not failed(findings, args.strict),
        "docs_checked": DOCS_CHECKED,
        "scanned": scanned,
        "counts": summarize(findings),
        "findings": findings,
    }
    if args.as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(format_text(findings, scanned))
    return EXIT_FINDINGS if failed(findings, args.strict) else EXIT_OK


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Pin and diff the tool definitions an MCP stdio server advertises.

Pin the list after you have read it. Check it before you start your agent.
A new tool, a removed tool, or a change to a pinned tool fails the check
until you re-pin on purpose. The default comparison uses the whole tool
object, including annotations such as readOnlyHint, because the server
declares those itself.

Python 3, standard library only.

Examples:
  python3 mcp_pin.py pin mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
  python3 mcp_pin.py check mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
  python3 mcp_pin.py check --json --ignore-fields title lock.json -- ./server

Exit codes:
  0  pin wrote the lockfile, or check found no differences
  1  check found a new, removed, or changed tool
  2  usage error
  3  the server, lockfile, or session failed
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from typing import Any, Iterable

VERSION = "0.2.0"
PROTOCOL_VERSION = "2025-06-18"
EXIT_OK = 0
EXIT_DIFF = 1
EXIT_USAGE = 2
EXIT_ERROR = 3


class PinError(Exception):
    """A failed session or lockfile, not a tool-list diff."""


def parse_ignore_fields(values: Iterable[str] | None) -> set[str]:
    fields: set[str] = set()
    for raw in values or []:
        for part in raw.split(","):
            name = part.strip()
            if name:
                fields.add(name)
    return fields


def drop_fields(tool: dict[str, Any], ignore: set[str]) -> dict[str, Any]:
    return {key: value for key, value in tool.items() if key not in ignore}


def diff_tools(
    pinned: dict[str, dict[str, Any]],
    current: dict[str, dict[str, Any]],
    ignore: set[str],
) -> list[dict[str, Any]]:
    """Return NEW, REMOVED, and CHANGED entries. New tools always fail."""
    changes: list[dict[str, Any]] = []
    for name in sorted(set(pinned) | set(current)):
        if name not in current:
            changes.append({"status": "REMOVED", "name": name})
            continue
        if name not in pinned:
            changes.append({"status": "NEW", "name": name})
            continue
        old = drop_fields(pinned[name], ignore)
        new = drop_fields(current[name], ignore)
        if old != new:
            keys = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
            changes.append({"status": "CHANGED", "name": name, "fields": keys})
    return changes


def _send(proc: subprocess.Popen[str], msg: dict[str, Any]) -> None:
    if proc.stdin is None:
        raise PinError("server stdin is closed")
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()


def _recv_result(proc: subprocess.Popen[str], request_id: int, deadline: float) -> Any:
    if proc.stdout is None:
        raise PinError("server stdout is closed")
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise PinError("timed out waiting for the MCP server")
        line = proc.stdout.readline()
        if not line:
            raise PinError("server closed the pipe")
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            raise PinError(f"server sent invalid JSON: {exc}") from exc
        if msg.get("id") != request_id:
            continue
        if "error" in msg:
            raise PinError(f"RPC error: {msg['error']}")
        return msg.get("result")


def list_tools(command: list[str], timeout: float) -> dict[str, dict[str, Any]]:
    """Initialize a stdio MCP server and return tools keyed by name."""
    if not command:
        raise PinError("missing the server command after --")
    try:
        proc = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
        )
    except OSError as exc:
        raise PinError(f"could not start server: {exc}") from exc

    deadline = time.monotonic() + timeout
    tools: list[dict[str, Any]] = []
    try:
        _send(
            proc,
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {},
                    "clientInfo": {"name": "mcp-pin", "version": VERSION},
                },
            },
        )
        _recv_result(proc, 1, deadline)
        _send(proc, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        next_id = 2
        cursor = None
        while True:
            params: dict[str, Any] = {"cursor": cursor} if cursor else {}
            _send(
                proc,
                {
                    "jsonrpc": "2.0",
                    "id": next_id,
                    "method": "tools/list",
                    "params": params,
                },
            )
            result = _recv_result(proc, next_id, deadline) or {}
            batch = result.get("tools") or []
            if not isinstance(batch, list):
                raise PinError("tools/list did not return a list of tools")
            tools.extend(batch)
            next_id += 1
            cursor = result.get("nextCursor")
            if not cursor:
                break
    finally:
        try:
            if proc.stdin:
                proc.stdin.close()
            if proc.stdout:
                proc.stdout.close()
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass

    by_name: dict[str, dict[str, Any]] = {}
    for tool in tools:
        if not isinstance(tool, dict) or "name" not in tool:
            raise PinError("tools/list returned a tool without a name")
        name = tool["name"]
        if name in by_name:
            raise PinError(f"server advertised the tool name twice: {name}")
        by_name[name] = tool
    return by_name


def load_lock(path: str) -> dict[str, dict[str, Any]]:
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError as exc:
        raise PinError(f"lockfile not found: {path}") from exc
    except OSError as exc:
        raise PinError(f"could not read lockfile: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise PinError(f"lockfile is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise PinError("lockfile must be a JSON object keyed by tool name")
    return data


def write_lock(path: str, tools: dict[str, dict[str, Any]]) -> None:
    try:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(tools, handle, indent=2, sort_keys=True)
            handle.write("\n")
    except OSError as exc:
        raise PinError(f"could not write lockfile: {exc}") from exc


def emit(payload: dict[str, Any], text: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(text)


def build_shared_flags() -> argparse.ArgumentParser:
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="print a JSON object on stdout instead of text",
    )
    shared.add_argument(
        "--ignore-fields",
        action="append",
        default=[],
        metavar="FIELD",
        help=(
            "top-level tool fields to ignore during check "
            "(repeat or comma-separate). Default: compare the whole tool, "
            "including annotations"
        ),
    )
    shared.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="seconds to wait for the server (default: 30)",
    )
    return shared


def build_parser() -> argparse.ArgumentParser:
    shared = build_shared_flags()
    parser = argparse.ArgumentParser(
        prog="mcp_pin.py",
        description=(
            "Pin and diff the tool list an MCP stdio server advertises. "
            "New, removed, and changed tools fail the check."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python3 mcp_pin.py pin mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3\n"
            "  python3 mcp_pin.py check --json mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3\n"
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("pin", "save the current tool list to the lockfile"),
        ("check", "compare the current tool list to the lockfile"),
    ):
        cmd = sub.add_parser(name, help=help_text, parents=[shared])
        cmd.add_argument("lock", help="path to the JSON lockfile")
        cmd.add_argument(
            "server",
            nargs=argparse.REMAINDER,
            help="server command, preceded by --",
        )
    return parser


def server_command(remainder: list[str]) -> list[str]:
    if remainder and remainder[0] == "--":
        remainder = remainder[1:]
    if not remainder:
        raise PinError("missing the server command after --")
    return remainder


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return EXIT_USAGE if code not in (0, None) else EXIT_OK

    try:
        if args.timeout <= 0:
            raise PinError("--timeout must be greater than 0")
        ignore = parse_ignore_fields(args.ignore_fields)
        command = server_command(args.server)
        current = list_tools(command, timeout=args.timeout)
        if args.command == "pin":
            write_lock(args.lock, current)
            emit(
                {
                    "ok": True,
                    "mode": "pin",
                    "lock": args.lock,
                    "tool_count": len(current),
                },
                f"pinned {len(current)} tools to {args.lock}",
                args.as_json,
            )
            return EXIT_OK

        pinned = load_lock(args.lock)
        changes = diff_tools(pinned, current, ignore)
        payload = {
            "ok": not changes,
            "mode": "check",
            "lock": args.lock,
            "tool_count": len(current),
            "ignored_fields": sorted(ignore),
            "changes": changes,
        }
        if args.as_json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            for change in changes:
                if change["status"] == "CHANGED":
                    fields = ", ".join(change["fields"])
                    print(f"CHANGED  {change['name']}: {fields}")
                else:
                    print(f"{change['status']:<8} {change['name']}")
            if changes:
                print("review the changes above before you approve")
            else:
                print("tool list matches the pin")
        return EXIT_DIFF if changes else EXIT_OK
    except PinError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()

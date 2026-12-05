#!/usr/bin/env python3
"""Minimal stdio MCP server for tests. Reads a tools JSON file and serves it."""

from __future__ import annotations

import json
import sys


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: fake_mcp_server.py tools.json", file=sys.stderr)
        sys.exit(2)
    with open(sys.argv[1], encoding="utf-8") as handle:
        payload = json.load(handle)
    # Allow either a list of tools or {"tools": [...], "page_size": N}.
    if isinstance(payload, list):
        tools = payload
        page_size = 0
    else:
        tools = payload["tools"]
        page_size = int(payload.get("page_size") or 0)

    def send(msg: dict) -> None:
        sys.stdout.write(json.dumps(msg) + "\n")
        sys.stdout.flush()

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        method = msg.get("method")
        request_id = msg.get("id")
        if method == "initialize":
            send(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "protocolVersion": "2025-06-18",
                        "capabilities": {"tools": {"listChanged": True}},
                        "serverInfo": {"name": "fake-mcp", "version": "0.0"},
                    },
                }
            )
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            params = msg.get("params") or {}
            cursor = params.get("cursor")
            if page_size and page_size < len(tools):
                start = int(cursor or 0)
                end = start + page_size
                chunk = tools[start:end]
                result = {"tools": chunk}
                if end < len(tools):
                    result["nextCursor"] = str(end)
            else:
                result = {"tools": tools}
            send({"jsonrpc": "2.0", "id": request_id, "result": result})
        elif request_id is not None:
            send(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {"code": -32601, "message": f"unknown method {method}"},
                }
            )


if __name__ == "__main__":
    main()

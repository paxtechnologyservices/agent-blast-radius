"""The pts-agent-audit MCP server (stdio).

Three tools, all pure local analysis of text the caller passes in. The server
opens no network connections, reads no files, writes no files, runs no
subprocesses and reads no environment variables.
"""

from __future__ import annotations

from typing import Any, Callable

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from . import __version__
from .btc_script import classify_input
from .mcp_diff import compare_tool_lists
from .settings_scan import scan_settings_text

READ_ONLY = ToolAnnotations(
    readOnlyHint=True,
    destructiveHint=False,
    idempotentHint=True,
    openWorldHint=False,
)

server = MCPServer(
    "pts-agent-audit",
    title="PTS Agent Audit",
    version=__version__,
    website_url="https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server",
)


def _run(fn: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    """Turn input problems into a tool error that carries a safe message."""
    try:
        return fn()
    except ValueError as exc:
        raise ToolError(str(exc)) from None


@server.tool(
    name="scan_claude_settings",
    title="Scan Claude Code settings",
    description=(
        "Checks the text of one Claude Code settings.json for risky settings: bypassPermissions as the "
        "default mode, the sandbox off, unsandboxed retries allowed, no deny rule for .env files, and "
        "secret-like values. Secret values are reported by kind and location only, never repeated. "
        "Input is the JSON text. Returns counts and findings, each with a severity, a code, a message "
        "and a link to the matching Anthropic doc."
    ),
    annotations=READ_ONLY,
)
def scan_claude_settings(settings_json: str) -> dict[str, Any]:
    return _run(lambda: scan_settings_text(settings_json))


@server.tool(
    name="diff_mcp_tools",
    title="Diff two MCP tool lists",
    description=(
        "Compares two MCP tool lists and reports tools that are NEW, REMOVED or CHANGED. The whole tool "
        "object is compared, including description, inputSchema and annotations. Each input can be a "
        "tools/list result, a JSON array of tools, an object with a tools array, or a lockfile written "
        "by mcp_pin.py. Returns counts, per-field before and after values and a plain-text summary."
    ),
    annotations=READ_ONLY,
)
def diff_mcp_tools(before: str, after: str) -> dict[str, Any]:
    return _run(lambda: compare_tool_lists(before, after))


@server.tool(
    name="classify_bitcoin_script",
    title="Classify a Bitcoin script or address",
    description=(
        "Identifies the output type of a Bitcoin scriptPubKey (hex) or address (base58 or bech32) and "
        "says whether a public key is already visible in the output itself. The address is decoded "
        "locally, with no lookup on the blockchain, so it cannot tell whether an address has spent "
        "before. Inputs that look like private keys or seed phrases are rejected and not repeated. "
        "Educational, not financial advice."
    ),
    annotations=READ_ONLY,
)
def classify_bitcoin_script(value: str) -> dict[str, Any]:
    return _run(lambda: classify_input(value))


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()

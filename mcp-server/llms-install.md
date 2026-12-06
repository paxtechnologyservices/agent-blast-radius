# Install pts-agent-audit

This is a read-only MCP server with three local tools. It needs no API keys, no environment variables and no network access.

Requirements: [uv](https://docs.astral.sh/uv/) on the PATH.

Add this to the MCP settings file:

```json
{
  "mcpServers": {
    "pts-agent-audit": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server",
        "pts-agent-audit"
      ]
    }
  }
}
```

Without uv, install with pip and point `command` at the `pts-agent-audit` executable:

```bash
pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server"
```

Check that it works: list the tools. You should see `scan_claude_settings`, `diff_mcp_tools` and `classify_bitcoin_script`.

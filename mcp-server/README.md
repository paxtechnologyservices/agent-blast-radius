# pts-agent-audit

<!-- mcp-name: io.github.paxtechnologyservices/pts-agent-audit -->

A small, read-only MCP server from PTS. It gives your agent three local checks it can run on text you hand it:

| Tool | Input | What you get back |
| --- | --- | --- |
| `scan_claude_settings` | The text of a Claude Code `settings.json` | Findings for `bypassPermissions` as the default mode, the sandbox off, unsandboxed retries, no `.env` deny rule, and secret-like values (reported by kind and location, never repeated) |
| `diff_mcp_tools` | Two MCP tool lists: a `tools/list` result, a tools array, or an `mcp_pin.py` lockfile | Which tools are NEW, REMOVED or CHANGED, with before and after values per field |
| `classify_bitcoin_script` | A scriptPubKey in hex, or a Bitcoin address | The output type, and whether a public key is already visible in the output itself |

The same logic runs in the free in-browser tools at [agents.paxtechnologyservices.com/tools](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server) and in the command-line scripts in [`tools/`](https://github.com/paxtechnologyservices/agent-blast-radius/tree/main/tools).

## Install

You need [uv](https://docs.astral.sh/uv/) (or Python 3.10+ with pip).

```bash
uvx --from "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server" pts-agent-audit
```

That starts the server on stdio, which is how your agent app launches it. To track the main branch instead, drop the `@v0.3.0`.

With pip:

```bash
pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server"
pts-agent-audit
```

### Claude Code

```bash
claude mcp add --transport stdio pts-agent-audit -- uvx --from "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server" pts-agent-audit
```

Or put this in a `.mcp.json` at your project root:

```json
{
  "mcpServers": {
    "pts-agent-audit": {
      "type": "stdio",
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

Docs: [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp).

### Codex

```bash
codex mcp add pts-agent-audit -- uvx --from "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server" pts-agent-audit
```

Or add this to `~/.codex/config.toml` (or a trusted project's `.codex/config.toml`):

```toml
[mcp_servers.pts-agent-audit]
command = "uvx"
args = [
  "--from",
  "git+https://github.com/paxtechnologyservices/agent-blast-radius@v0.3.0#subdirectory=mcp-server",
  "pts-agent-audit",
]
```

Docs: [Codex MCP](https://developers.openai.com/codex/mcp).

### Cursor

Add this to `~/.cursor/mcp.json` (every project) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "pts-agent-audit": {
      "type": "stdio",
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

Docs: [Cursor MCP](https://cursor.com/docs/mcp).

## Try it

Ask your agent:

- "Run scan_claude_settings on this file" and paste your `.claude/settings.json`.
- "Use diff_mcp_tools to compare the tool list I pinned last month with today's."
- "What does classify_bitcoin_script say about 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa?"

## What this server does and does not do

- It analyzes only the text you pass in a tool call.
- It opens no network connections. It reads no files, writes no files, runs no subprocesses and reads no environment variables. A test checks that the source imports nothing that could.
- All three tools carry `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true` and `openWorldHint: false`. Those hints are declared by the server itself, so treat them as a claim. Read the source or pin the tool list with [`mcp_pin.py`](https://github.com/paxtechnologyservices/agent-blast-radius/tree/main/tools/mcp-pin) to check.
- It cannot see the blockchain. The Bitcoin tool decodes an address locally, so it cannot tell you whether an address has spent before.
- The settings scan never prints a secret value. It cannot see git tracking of `settings.local.json`, because it never touches the file system. The CLI scanner covers that.
- Anything that looks like a private key or a seed phrase is refused and not repeated. Do not paste keys or seed words into any tool.
- Educational only. This is not a complete secret scanner, not a wallet, and not financial advice.

Pin the version in your config (the `@v0.3.0` above) so a later change cannot reach your agent unreviewed. The one runtime dependency, the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), is pinned to an exact version.

## Develop

```bash
cd mcp-server
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -t .
```

The tests cover each check, parity with the CLI tools in `tools/`, and an MCP protocol smoke test (initialize, tools/list, tools/call) with the SDK client.

## Learn more

- [Free tools](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server) that run in your browser
- [An MCP server security checklist](https://agents.paxtechnologyservices.com/articles/mcp-server-security-checklist.html?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server)
- Free: [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server), a 9-page checklist with a worksheet
- Free: [Don't Get Drained](https://paxtechservices.gumroad.com/l/dont-get-drained?utm_source=github&utm_medium=mcp-server&utm_campaign=mcp-server), a short guide to wallet security

MIT licensed. Made by PTS ([@paxtechservices](https://x.com/paxtechservices)).

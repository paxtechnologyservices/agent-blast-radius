# Free tools

Small Python 3 CLIs from PTS, no extra runtime packages. Each one also has an installable subdirectory if you prefer `pip install` from git.

In-browser versions, when published, live on the [tools page](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=readme&utm_campaign=tools), along with a [Claude Code config generator](https://agents.paxtechnologyservices.com/tools/claude-code-config-generator/?utm_source=github&utm_medium=readme&utm_campaign=tools), a [Codex config generator](https://agents.paxtechnologyservices.com/tools/codex-config-generator/?utm_source=github&utm_medium=readme&utm_campaign=tools) and [README badges](https://agents.paxtechnologyservices.com/badges/?utm_source=github&utm_medium=readme&utm_campaign=tools).

| Tool | What it does | Docs |
| --- | --- | --- |
| `mcp_pin.py` | Pin an MCP stdio server's tool list and fail if it changes, including new tools | [mcp-pin](mcp-pin/README.md) |
| `btc_script_type.py` | Classify a Bitcoin scriptPubKey and say whether a public key is on-chain | [btc-script-type](btc-script-type/README.md) |
| `research/mcp_permissions_scan.py` | Static scan of public MCP server packages for tool permissions, behind the [Dec 2026 report](https://agents.paxtechnologyservices.com/research/mcp-server-permissions-2026/?utm_source=github&utm_medium=readme&utm_campaign=mcp-research) | [research](research/README.md) |
| `claude_settings_scan.py` | Scan Claude Code settings files for risky keys and secret-like values, without printing the secrets | [claude-settings-scan](claude-settings-scan/README.md) |
| `repo_preflight.py` | Read-only check of a cloned or downloaded folder for files that make your coding agent, editor or git run a command (MCP configs, hooks, folder-open tasks, devcontainer, `.git/config`) | this file's docstring |

`classify_spk.py` is a compatibility wrapper around `btc_script_type.py`. Prefer the new name.

## Quick start

```bash
python3 tools/mcp_pin.py check mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
python3 tools/btc_script_type.py --json 76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac
python3 tools/claude_settings_scan.py
python3 tools/repo_preflight.py path/to/cloned-repo
```

Curl one file, or install a subdirectory:

```bash
curl -fsSL -o mcp_pin.py https://raw.githubusercontent.com/paxtechnologyservices/agent-blast-radius/v0.2.0/tools/mcp_pin.py

pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius.git@v0.2.0#subdirectory=tools/mcp-pin"
```

## Tests

Python 3 and the standard library:

```bash
make test-tools
# or
python3 -m unittest discover -s tests  # run from tools/
```

## Guides

- [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=readme&utm_campaign=tools) (free)
- [Don't Get Drained](https://paxtechservices.gumroad.com/l/dont-get-drained?utm_source=github&utm_medium=readme&utm_campaign=tools) (free)

All tools are MIT licensed. See the repo [LICENSE](../LICENSE). Educational only.

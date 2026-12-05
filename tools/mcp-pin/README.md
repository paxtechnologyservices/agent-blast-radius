# MCP pin

Pin the tool list an MCP stdio server advertises, then fail if it changes. A new tool, a removed tool, or an edit (including annotations such as `readOnlyHint`) exits 1 until you re-pin on purpose.

Python 3, standard library only. From PTS.

In-browser notes, when published: [agents.paxtechnologyservices.com/tools](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=readme&utm_campaign=mcp-pin).

## Install

Curl the file and run it:

```bash
curl -fsSL -o mcp_pin.py https://raw.githubusercontent.com/paxtechnologyservices/agent-blast-radius/v0.2.0/tools/mcp_pin.py
python3 mcp_pin.py --help
```

Or install from the git subdirectory (needs a build of setuptools, the tool itself has no runtime dependencies):

```bash
pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius.git@v0.2.0#subdirectory=tools/mcp-pin"
mcp-pin --help
```

## Usage

Pin after you have read what the server offers. Pin the package version in the server command too, so "latest" does not move under you.

```bash
python3 mcp_pin.py pin mcp-tools.lock.json -- npx -y @modelcontextprotocol/server-filesystem@1.2.3 /tmp
# pinned 16 tools to mcp-tools.lock.json
```

Check before you start the agent:

```bash
python3 mcp_pin.py check mcp-tools.lock.json -- npx -y @modelcontextprotocol/server-filesystem@1.2.3 /tmp
# tool list matches the pin
```

JSON output and ignored fields:

```bash
python3 mcp_pin.py check --json --ignore-fields title mcp-tools.lock.json -- ./server
```

`--ignore-fields` takes top-level tool keys, comma-separated or repeated. The default is to compare the whole tool object, including annotations, because the server declares those itself. A flipped `readOnlyHint` is a change. New tools always fail the check, even if you ignore fields.

## Example output

A description change and a new tool:

```text
NEW      export_all
CHANGED  read_order: description
review the changes above before you approve
```

The same check with `--json`:

```json
{
  "ok": false,
  "mode": "check",
  "lock": "mcp-tools.lock.json",
  "tool_count": 2,
  "ignored_fields": [],
  "changes": [
    {"status": "CHANGED", "fields": ["description"], "name": "read_order"},
    {"status": "NEW", "name": "export_all"}
  ]
}
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | pin wrote the lockfile, or check found no differences |
| 1 | check found a new, removed, or changed tool |
| 2 | usage error |
| 3 | the server, lockfile, or session failed |

## CI usage

This repository does not ship GitHub Actions workflows. You can drop a step like this into your own workflow or a Makefile:

```yaml
- name: Check MCP tool pins
  run: python3 tools/mcp_pin.py check mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
```

Exit 1 fails the job, which is the point. Re-pin only after you have read the diff.

## Limits

- If the server's code changes but the tool name, description, schema and annotations stay the same, the pin sees nothing. Version pins, reading the source and a sandbox cover that.
- This checks at the start of a session. A `list_changed` notification while the agent is running is your client's job.
- Only tools. Servers can also offer resources and prompts.
- Only stdio. Remote servers over HTTP need a different transport and, usually, auth.
- A server that answers differently to different callers cannot be ruled out from outside.

A pin is a smoke alarm, not a vault. The vault part is cutting down what the agent can reach. The free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=readme&utm_campaign=mcp-pin) walks through that.

## License

MIT. See the repo [LICENSE](../../LICENSE).

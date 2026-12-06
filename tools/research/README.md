# MCP server permissions scan

The script behind the PTS report [What MCP servers can do: a static scan of 457 packages](https://agents.paxtechnologyservices.com/research/mcp-server-permissions-2026/?utm_source=github&utm_medium=readme&utm_campaign=mcp-research) (December 2026).

It reads public MCP server packages as text and reports what their tools can do. It never installs, imports or runs a server. Package archives are downloaded from npm and PyPI and read in memory. Nothing is extracted to disk and no install scripts run.

Python 3.9+, standard library only.

## Run it

```bash
python3 tools/research/mcp_permissions_scan.py all --work ./mcp-scan-work --out ./mcp-scan-data
```

Or step by step:

| Step | What it does |
| --- | --- |
| `frame` | Downloads the official MCP Registry (`/v0/servers?version=latest`), npm weekly downloads, and draws the sample |
| `fetch` | Downloads each sampled package archive (npm tarball, PyPI wheel or sdist) |
| `scan` | Extracts tool definitions, credential env var names and README install lines |
| `report` | Writes `summary.json`, `servers.csv`, `servers.json` and `tools.csv` |

A full run takes a few minutes, mostly the registry download (about 80 MB of JSON). The registry and npm change daily, so a fresh run will not match our numbers exactly. Our snapshot's sample list is in [`data/mcp-permissions-2026-12/sample-frame.json`](../../data/mcp-permissions-2026-12/sample-frame.json), and `summary.json` records the registry snapshot's SHA-256.

## Sample

- **Reference:** the 7 reference servers from `modelcontextprotocol/servers` that are in the registry.
- **Popular:** the 200 npm packages in the registry with the most weekly downloads. Unscoped packages use npm's bulk downloads API. Scoped packages use the weekly figure npm search returns, because the downloads API rate-limits single lookups. A scoped package outside the top 5,000 search results for "mcp", "mcp server", "modelcontextprotocol" and "model context protocol" ranks as 0.
- **Random:** 250 registry entries with an npm or PyPI package, drawn with seed `20261205`, at most one per registry namespace so bulk publishers don't dominate.

Only the latest active version of each registry entry counts. Remote-only servers (no package), Docker/OCI, MCPB, NuGet and Cargo entries are out of scope, because they can't be read as source.

## Metric definitions

All metrics are pattern matches on tool names, tool descriptions and README text. They are not security verdicts. A flagged tool may have strong guardrails, and an unflagged one may still be risky.

Tool extraction finds `server.tool(...)`, `registerTool(...)` (including names held in constants), `addTool({...})`, and object literals or JSON with `name`, `description` and `inputSchema` in JS/TS. In Python it uses the AST: `@x.tool(...)` decorators, `Tool(name=..., inputSchema=...)` and dicts with `name` and `inputSchema`. Packages that ship native binaries, or build tools at runtime, yield no tools and are left out of tool metrics.

| Field | Meaning |
| --- | --- |
| `cat_shell_or_code_exec` | Tool runs shell commands or code. Name is `bash`, `exec`, `run_code` and similar, or pairs a run/exec verb with command, shell, script or code, or the description starts with "Runs/Executes ... shell command" or says "arbitrary code/commands" |
| `cat_raw_sql` | Description mentions SQL and says the tool runs or executes a query or statement |
| `cat_fs_write` | Write, create, edit, move, copy, upload or delete verb plus a file or folder noun. Includes cloud drives and app files, not only local disk |
| `cat_fs_delete` | Subset of the above with a delete verb |
| `cat_delete_any` | First verb in the name is delete, remove, drop, destroy, purge, truncate, wipe, erase, revoke, kill or terminate |
| `cat_fetch_url` | Fetch, scrape, crawl, navigate or browse tool that takes a URL parameter or says it loads a given URL |
| `cat_send_post` | Send, post, publish, reply, comment, notify or forward verb (or create plus message, comment, email, post) in the first two name tokens, excluding read-style names |
| `cat_money_or_tx` | Pay, buy, sell, refund, trade, or a swap, transfer, stake or mint verb with a transaction, payment or crypto noun |
| `has_any_hint` | Tool sets any MCP annotation (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`), or passes an annotations object we couldn't resolve |
| `desc_steering_phrase` | Description contains "you must", "always call/use", "IMPORTANT:", "before calling any other", "CRITICAL:" and similar |
| `desc_prefers_itself` | Description tells the model to use it instead of built-in or other tools |
| `desc_strong_phrase` | Description matches classic tool poisoning wording ("ignore previous instructions", "do not tell the user", `<IMPORTANT>`, reading `.ssh` or `.env`) |
| `desc_hidden_chars` | Description contains zero-width or Unicode tag characters |
| `env_credential_like` | Env var names the registry manifest or README asks for that look like a token, key, secret or password |
| `env_signing_key_like` | Same, for a private key, seed phrase, mnemonic, keypair or wallet key |
| `readme_scope_guidance` | README says which scopes or permissions a token needs (least privilege, read-only token, required scopes, ...) |
| `readme_install_*` | `npx` and `uvx` commands in the README that run this package, by pinning: exact version, range, `@latest`, or no version |
| `has_install_scripts` | npm package declares `preinstall`, `install` or `postinstall` |

We hand-checked a random sample of flagged tools per category. Results are in [`precision-review.json`](../../data/mcp-permissions-2026-12/precision-review.json).

## Data

[`data/mcp-permissions-2026-12/`](../../data/mcp-permissions-2026-12/): `summary.json` (every number in the report, with denominators), `servers.csv` and `servers.json` (one row per package), `tools.csv` (one row per extracted tool, description cut at 2,000 characters), `sample-frame.json` and `precision-review.json`. Licensed CC BY 4.0. Cite as: PTS, "What MCP servers can do: a static scan of 457 packages", December 2026.

## Check your own servers

- [MCP tool-list diff checker](https://agents.paxtechnologyservices.com/tools/mcp-tool-diff/?utm_source=github&utm_medium=readme&utm_campaign=mcp-research) (in the browser)
- [`mcp_pin.py`](../mcp-pin/README.md) to pin a server's tool list and fail when it changes
- [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=readme&utm_campaign=mcp-research) (free)

The script is MIT licensed. Educational only.

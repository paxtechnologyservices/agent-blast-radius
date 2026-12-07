# Changelog

## Unreleased

### Added

- Site: French version (`/fr/`) of the home page, the three tools and four top guides, with the language switcher, hreflang alternates, sitemap alternates and `llms.txt` entries, built the same way as `/es/` and `/pt/`.
- Site: Claude Code config generator, Codex config generator and README badges (`/tools/claude-code-config-generator/`, `/tools/codex-config-generator/`, `/badges/`). All client-side, with tests that parse every generated JSON and TOML file and check that the settings scanner rates generated Claude Code configs clean.

## 0.3.0 - 2026-12-05

### Added

- `mcp-server/`: `pts-agent-audit`, a read-only MCP server (stdio) with three local tools: `scan_claude_settings`, `diff_mcp_tools` and `classify_bitcoin_script`. It uses the logic from `tools/`, opens no network connections and reads or writes no files. Includes unit tests, parity tests against the CLI tools, an MCP protocol smoke test, install snippets for Claude Code, Codex and Cursor, and a `server.json` for the MCP Registry.
- `make test-mcp-server`.

## 0.2.0 - 2026-12-05

### Added

- Free CLI tools under `tools/`, each with a README, tests, and an installable git subdirectory:
  - `mcp_pin.py`: pin and diff the tool list an MCP stdio server advertises. New, removed, and changed tools fail the check. `--ignore-fields` and `--json` are supported.
  - `btc_script_type.py`: classify a Bitcoin scriptPubKey and say whether a public key is on-chain. Includes the verified vectors from the BIP-361 explainer.
  - `claude_settings_scan.py`: scan Claude Code settings files for risky keys and secret-like values, without printing the secrets. Rules checked against official docs on 2026-12-05.
- A "Free tools" section in the root README, with links to the site tools page and the free Gumroad checklists.

`classify_spk.py` remains as a compatibility wrapper around `btc_script_type.py`.

# Changelog

## 0.2.0 - 2026-12-05

### Added

- Free CLI tools under `tools/`, each with a README, tests, and an installable git subdirectory:
  - `mcp_pin.py`: pin and diff the tool list an MCP stdio server advertises. New, removed, and changed tools fail the check. `--ignore-fields` and `--json` are supported.
  - `btc_script_type.py`: classify a Bitcoin scriptPubKey and say whether a public key is on-chain. Includes the verified vectors from the BIP-361 explainer.
  - `claude_settings_scan.py`: scan Claude Code settings files for risky keys and secret-like values, without printing the secrets. Rules checked against official docs on 2026-12-05.
- A "Free tools" section in the root README, with links to the site tools page and the free Gumroad checklists.

`classify_spk.py` remains as a compatibility wrapper around `btc_script_type.py`.

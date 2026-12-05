# Claude Code settings scan

Scan Claude Code settings files for risky keys and secret-like values. Findings never include the secret itself, only the kind and the location in the file.

Rules were checked against official docs on 2026-12-05:

- [Settings files and precedence](https://code.claude.com/docs/en/settings)
- [All settings](https://code.claude.com/docs/en/settings-reference)
- [Configure permissions](https://code.claude.com/docs/en/permissions)
- [Sandboxing](https://code.claude.com/docs/en/sandboxing)
- [Permission modes](https://code.claude.com/docs/en/permission-modes)

Tools change fast, so recheck your version. Educational only, not a complete secret scanner. Python 3, standard library only. From PTS.

In-browser notes, when published: [agents.paxtechnologyservices.com/tools](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=readme&utm_campaign=claude-settings-scan).

## Install

```bash
curl -fsSL -o claude_settings_scan.py https://raw.githubusercontent.com/paxtechnologyservices/agent-blast-radius/v0.2.0/tools/claude_settings_scan.py
python3 claude_settings_scan.py --help
```

Or install from the git subdirectory:

```bash
pip install "git+https://github.com/paxtechnologyservices/agent-blast-radius.git@v0.2.0#subdirectory=tools/claude-settings-scan"
claude-settings-scan --help
```

## Usage

```bash
# current project: .claude/settings.json and .claude/settings.local.json
python3 claude_settings_scan.py

# one file
python3 claude_settings_scan.py --json .claude/settings.json

# also scan ~/.claude/settings.json
python3 claude_settings_scan.py --user
```

`--strict` treats info findings as a failure too.

## What it checks

- `.claude/settings.local.json` is tracked by git, or still in history. Official docs say this file is for personal overrides and should stay out of the repository. If it is tracked, Claude Code treats it as repository-supplied.
- The local file exists and is not ignored (if you created it by hand, add it to `.gitignore`).
- Secret-like patterns in any string, including `permissions.allow` rules and `env` values. Known shapes include GitHub tokens, AWS access keys, Slack tokens, PEM private keys and OpenAI-style keys. The value is never printed.
- `permissions.defaultMode` is `bypassPermissions` (docs: isolated containers and VMs only).
- `permissions.disableBypassPermissionsMode` is not set to `"disable"`.
- `sandbox.enabled` is not true (docs: the sandbox is off by default).
- `sandbox.allowUnsandboxedCommands` is true.
- No deny rule mentions `.env`. Official examples include `Read(./.env)` and `Read(./.env.*)`. Deny rules are not a complete block.

The starter file in this repo, `templates/claude-settings.json`, should scan clean.

## Example output

```text
ERROR   secret_like (permissions.allow[0])
        .claude/settings.local.json
        a github-pat pattern was found at permissions.allow[0]. The value is not printed. Rotate it if this file was ever committed or shared.
ERROR   tracked_local_settings
        .claude/settings.local.json
        .claude/settings.local.json is tracked by git. ...
1 error(s), 0 warning(s), 0 info
```

## Exit codes

| Code | Meaning |
| --- | --- |
| 0 | no error or warning findings |
| 1 | at least one error or warning |
| 2 | usage error |
| 3 | a settings file could not be read or was not valid JSON |

## CI usage

This repository does not ship GitHub Actions workflows. A scan of committed shared settings only (not `settings.local.json`, which should not be in the repo):

```yaml
- name: Scan Claude Code settings
  run: python3 tools/claude_settings_scan.py --json .claude/settings.json
```

## Limits

- Pattern checks miss secrets that do not look like the shapes above. Read the file yourself as well, and use a dedicated scanner such as gitleaks if you have one.
- The scanner does not rewrite history, rotate secrets, or edit your settings.
- It does not confirm that a deny rule actually blocks a path, and it does not start Claude Code.
- User and managed settings on other machines are out of reach unless you pass those files or use `--user` on this machine.

If a leaked value was a wallet key or seed phrase, moving funds comes first. The free [Don't Get Drained](https://paxtechservices.gumroad.com/l/dont-get-drained?utm_source=github&utm_medium=readme&utm_campaign=claude-settings-scan) guide covers the scam side. For a wider review of what an agent can reach, use the free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=readme&utm_campaign=claude-settings-scan).

## License

MIT. See the repo [LICENSE](../../LICENSE).

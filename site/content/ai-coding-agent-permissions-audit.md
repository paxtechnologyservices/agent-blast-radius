---
title: A 10-minute AI coding agent permissions audit
slug: ai-coding-agent-permissions-audit
date: 2026-12-03
updated: 2027-01-01
author: PTS
related: audit-cursorrules-claude-md-agents-md-prompt-injection,codex-config-toml-security-settings,stop-ai-agent-reading-env-secrets,what-can-your-coding-agent-read
description: A short audit of Claude Code permissions, Codex sandbox settings and Cursor ignore files, with official docs to check against.
---

Once you have mapped what your coding agent can reach, spend ten minutes on the settings that are supposed to hold it back. This audit is a pass over Claude Code, Codex and Cursor, using only checks you can do on your machine and confirm in official docs.

Setting names were checked on December 3, 2026. Tools change fast. If a key does not match your version, trust the vendor docs over this page.

You will need the folder where you start the agent, and the settings files for each tool you actually use. Skip any tool you do not have. For the inventory that lists accounts and env names, use the [15-minute inventory](/articles/what-can-your-coding-agent-read.html).

## 1. Confirm where settings live

- Claude Code project settings: `.claude/settings.json`. User settings: `~/.claude/settings.json`. Local overrides: `.claude/settings.local.json` ([settings files and precedence](https://code.claude.com/docs/en/settings)).
- Codex user config: `~/.codex/config.toml`. Project overrides: `.codex/config.toml`, loaded only when the project is trusted ([config basics](https://developers.openai.com/codex/config-basic)).
- Cursor ignore file: `.cursorignore` at the project root. Global ignore patterns live in Cursor user settings ([ignore file](https://cursor.com/docs/reference/ignore-file)). Also look at `.cursor/mcp.json` or `~/.cursor/mcp.json` for MCP servers.

Write down which of those files exist. A missing file means you are on defaults, not on a locked-down profile.

## 2. Claude Code: five settings to read out loud

Open the project or user `settings.json` and check:

1. `permissions.deny` includes your secret files (`.env`, `.env.*`, key directories) and the destructive commands you refuse to let an agent run. Remember the documented limit: deny rules are not a complete block, and a `Bash(curl *)` rule does not match `/usr/bin/curl` or `sh -c 'curl …'` ([settings reference](https://code.claude.com/docs/en/settings-reference)).
2. `permissions.ask` covers `git push`, cloud CLIs, `kubectl`, `terraform apply`, `npm publish` and other actions you want to see first.
3. `permissions.disableBypassPermissionsMode` is set to `"disable"` if you want bypass-permissions mode blocked, including the `--dangerously-skip-permissions` flag.
4. `sandbox.enabled` is `true`. The sandbox is off by default. If you need the session to fail closed when the sandbox cannot start, also set `sandbox.failIfUnavailable` to `true`.
5. `sandbox.filesystem.denyRead` includes credential paths. With the sandbox on, reads still include `~/.ssh` and `~/.aws/credentials` unless you deny them ([sandboxing](https://code.claude.com/docs/en/sandboxing)).

Also scan `.claude/settings.local.json`. That is where "don't ask again" approvals are saved ([permissions](https://code.claude.com/docs/en/permissions)). Make sure it is gitignored, and remove any approval you do not remember giving.

## 3. Codex: sandbox, approval and the retired setting

Open `~/.codex/config.toml` and check:

1. `sandbox_mode` is `read-only` or `workspace-write`, not `danger-full-access` ([sandboxing](https://developers.openai.com/codex/sandboxing)).
2. `approval_policy` is `on-request` for interactive work, not `never`, unless you are in a throwaway environment.
3. If you use `workspace-write`, confirm `[sandbox_workspace_write]` has `network_access = false` unless you have a clear reason to open it.
4. Search the file for `approval_policy = "untrusted"`. That value is retired and can prevent Codex from starting. Remove it ([agent approvals and security](https://developers.openai.com/codex/agent-approvals-security)).
5. List every `[mcp_servers.*]` entry. For each one, write down the account or token scope it can reach.

A starter config is in the [open-source starter repo](https://github.com/paxtechnologyservices/agent-blast-radius).

## 4. Cursor: ignore file, terminal and MCP

1. Confirm `.cursorignore` exists if you have secrets that are not already covered by `.gitignore` or by Cursor's default list (which includes `.env*`).
2. Read the ignore patterns. Cursor blocks Agent, Tab and `@` mentions for those paths. It does not block the terminal or MCP tools ([ignore file](https://cursor.com/docs/reference/ignore-file)).
3. Check your MCP config and write down each server's scope, the same way you would for Codex or Claude Code. The [MCP server security checklist](/articles/mcp-server-security-checklist.html) covers inventory, pinning, credentials and isolation.
4. Keep terminal command approval on unless you are in a disposable workspace. Cursor's [agent security](https://cursor.com/docs/agent/security) docs describe run modes as best-effort guardrails, not a hard security boundary, and note that workspace trust is disabled by default.

If a secret has to stay in the repo folder, ignore files are not enough. Use filesystem permissions, a secrets manager, or a dedicated environment that never sees production credentials.

Approval covers one intended action. If that action times out, the agent still needs to know whether it already happened. See [what to do when an AI coding agent's tool call times out](/articles/safe-retries-idempotent-writes-ai-coding-agents.html).

## 5. A 60-second live check

In a non-production copy of the project:

- Ask the agent to read `.env` or a credentials file you have denied or ignored. You want a denial, a permission prompt or a sandbox error, not the contents.
- Ask it to run `git status` (should be fine) and then a `git push` or a cloud CLI command (should prompt, or be denied).
- If you use Claude Code, confirm you cannot switch into bypass-permissions mode when `disableBypassPermissionsMode` is set to `"disable"`.

If any of those fail open, fix the settings before you go back to a project that holds real keys. More detail on the controls themselves is in [How to stop your AI coding agent reading .env and secrets](/articles/stop-ai-agent-reading-env-secrets.html).

## 6. Put a reminder on the calendar

Rerun this audit when you add an agent, an MCP server or a cloud account, and once a month otherwise. The blast radius changes when the logged-in accounts change, even if the settings file does not. When you pull in an unfamiliar repo, pair this with an [audit of .cursorrules, CLAUDE.md and AGENTS.md for hidden prompt injection](/articles/audit-cursorrules-claude-md-agents-md-prompt-injection.html).

## Get the worksheet

PTS publishes a free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1) with a 9-page worksheet and the starter files. Download it on Gumroad. This site has no forms and does not collect email.

If you also use AI tools for IT and security reviews, the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19) has ready-to-use prompts for triage, config checks and write-ups, with data markers around untrusted text.

If the rest of the team uses chat tools, note-takers and browser extensions too, [AI at Work, Locked Down](https://paxtechservices.gumroad.com/l/ai-at-work-locked-down?utm_source=site&utm_medium=article&utm_campaign=ai-at-work) (from $49) is an editable AI acceptable use policy, a tool inventory and risk scorecard, and a 30-day rollout checklist for small teams.

For the full course that goes beyond the 10-minute audit, including secrets, untrusted repos, MCP servers and reviewing agent code, see Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

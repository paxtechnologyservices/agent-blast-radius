---
title: How to stop your AI coding agent reading .env and secrets
slug: stop-ai-agent-reading-env-secrets
date: 2026-12-03
updated: 2026-12-29
author: PTS
related: claude-code-bash-sandbox-security-settings,codex-config-toml-security-settings,audit-cursorrules-claude-md-agents-md-prompt-injection,what-can-your-coding-agent-read,ai-coding-agent-permissions-audit,mcp-server-security-checklist
description: Deny lists, ignore files and sandboxes for Claude Code, Codex and Cursor, including what each control does not block.
---

The usual leak is boring. A `.env` file sits in the project, a local settings file has an API token, or an agent runs a shell command that can read whatever your user can read. You do not need a new product to shrink that. You need the controls your tools already ship, used on purpose, with a clear view of their limits.

This is a practical pass for Claude Code, Codex and Cursor. Setting names were checked against official docs on December 3, 2026. Check your version before you copy anything into production, and test on a non-production project first.

## Start with git, so secrets never leave the laptop

Apiiro found more than 100,000 Claude Code `.claude/settings.local.json` files in public GitHub repos, with about 1,100 holding secrets, as [reported by Ars Technica on Nov 9, 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/). Claude Code writes some "don't ask again" approvals to that local file ([permissions](https://code.claude.com/docs/en/permissions)).

Add this to `.gitignore` today:

```text
.claude/settings.local.json
.env
.env.*
!.env.example
```

That stops a commit. It does not stop an agent that is already running in the folder. The next layers are deny rules, ignore files and a sandbox.

## Claude Code: deny the files, then turn the sandbox on

In `.claude/settings.json` (or your user settings in `~/.claude/settings.json`), you can deny reads of secret files and some dangerous commands. Anthropic's settings reference shows this pattern ([settings reference](https://code.claude.com/docs/en/settings-reference)):

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(./config/credentials.json)",
      "Bash(curl *)"
    ]
  }
}
```

Two limits matter, and they come from the same docs:

- Deny rules "aren't a complete block." They apply to built-in file tools and to some Bash commands such as `cat .env`. They do not apply to a script that opens files itself, or to a command that reads files without naming them, such as `grep -r pattern .`.
- A Bash deny rule matches the command as Claude writes it. `Bash(curl *)` does not stop `/usr/bin/curl` or `sh -c 'curl …'`.

For OS-level enforcement, enable the sandbox ([sandboxing](https://code.claude.com/docs/en/sandboxing)). Where you put these entries matters, because sandbox paths resolve by their prefix ([sandbox path prefixes](https://code.claude.com/docs/en/settings-reference#sandbox-path-prefixes)). `~/` is your home directory and `/` is absolute, in any file. A `./` path or a bare path is relative to the project root in project settings, but relative to `~/.claude` in user settings.

So the project file can name the project's `.env` files:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["./.env", "./.env.*", "~/.ssh", "~/.aws/credentials"]
    }
  }
}
```

That block belongs in your project's `.claude/settings.json`, where `./.env` means `<project>/.env`. In `~/.claude/settings.json`, the same `./.env` would point inside `~/.claude`, so keep only the `~/` entries there:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["~/.ssh", "~/.aws/credentials"]
    }
  }
}
```

The `Read(./.env)` deny rules above are different. Permission rules treat `./path` as relative to the current directory, so they work in either file.

The sandbox is off by default. When it is on, writes are limited, but reads still include most of the machine, including `~/.ssh` and `~/.aws/credentials`, unless you add `filesystem.denyRead`. Network starts closed and goes through a proxy. Environment variables are inherited, including secrets already in the process environment.

The sandbox wraps shell commands only. Built-in file tools (Read, Edit, Write, WebFetch), MCP servers, hooks and several helper processes run outside it. Use deny rules for the file tools and the sandbox for the shell, together. For every sandbox setting and the four ways a command can still get out, see [Claude Code Bash sandboxing settings explained](/articles/claude-code-bash-sandbox-security-settings.html).

You can also set `permissions.disableBypassPermissionsMode` to `"disable"` so no one can enter bypass-permissions mode. With that key set, `--dangerously-skip-permissions` is ignored ([settings reference](https://code.claude.com/docs/en/settings-reference)).

A starter file that combines deny, ask, sandbox and bypass-disabled is in the [open-source starter repo](https://github.com/paxtechnologyservices/agent-blast-radius).

## Codex: sandbox first, network off unless you need it

User defaults live in `~/.codex/config.toml`. A cautious local setup is a workspace-write sandbox, approval on request, and no network inside that sandbox ([config basics](https://developers.openai.com/codex/config-basic), [sandboxing](https://developers.openai.com/codex/sandboxing)):

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

`workspace-write` lets the agent edit inside the workspace and run routine local commands inside that boundary. `on-request` asks when the agent needs to go beyond it. `danger-full-access` removes the filesystem and network boundaries and should stay off on any machine that holds real credentials.

If an older file still has `approval_policy = "untrusted"`, remove it. Codex and ChatGPT Work no longer support that value, and it can prevent the client from starting ([agent approvals and security](https://developers.openai.com/codex/agent-approvals-security)). The full list of risky keys is in [Codex config.toml security settings](/articles/codex-config-toml-security-settings.html).

## Cursor: ignore files help, and they are not a wall

Create a `.cursorignore` at the project root, using `.gitignore` syntax. Cursor uses it to block Agent, Tab and `@` mention access to those paths ([ignore file](https://cursor.com/docs/reference/ignore-file)).

```text
**/.env
**/.env.*
**/credentials.json
**/secrets.json
**/*.pem
**/*.key
```

Cursor already ignores `.env*` files by default, along with `.gitignore` entries. A `.cursorignore` is still worth adding for credentials, keys and secret folders that are not covered, and for a rule you can see in the repo.

The same docs, and Cursor's [agent security](https://cursor.com/docs/agent/security) page, are clear about the limit: the terminal and MCP tools are not blocked by `.cursorignore`. Treat ignore files as a context filter, not a security boundary. Keep approval prompts on for terminal commands, and be careful with run modes, which Cursor describes as best-effort guardrails rather than a hard boundary.

## A short order of operations

1. Add the `.gitignore` block, and check that `.env` and `.claude/settings.local.json` are not already in git history.
2. Put deny rules and a starter sandbox in your Claude Code settings, or the Codex config above, or a `.cursorignore` if that is your tool.
3. Run the [15-minute inventory](/articles/what-can-your-coding-agent-read.html) in the same terminal you use for the agent. Confirm the accounts and env names you expect, and only those.
4. Try a harmless prompt that asks the agent to read `.env`. You want a denial, a prompt, or a sandbox error, not the file contents.
5. Rerun when you add an MCP server, a cloud login or a new agent. The [permissions audit](/articles/ai-coding-agent-permissions-audit.html) is a 10-minute companion. For the servers themselves, use the [MCP server security checklist](/articles/mcp-server-security-checklist.html). When you clone an unfamiliar repo, also check [how to audit .cursorrules, CLAUDE.md and AGENTS.md for hidden prompt injection](/articles/audit-cursorrules-claude-md-agents-md-prompt-injection.html) before opening it.

Skip-all-prompts modes, including bypass-permissions or a full-access sandbox with approvals off, belong only inside a throwaway container or VM that holds no production credentials.

## Want the checklist and starter files?

The free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1) is a 9-page worksheet plus these starter files. It lives on Gumroad. This site does not collect email.

If your team also pastes logs or tickets into a chat tool, the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19) has a 12-question Safe to Paste? check that flags secrets before they go in, plus 40 prompts for jobs like log triage, phishing analysis and access reviews.

If your agent holds more than API keys, like a wallet key or signing power, [Agent Security When Agents Hold Keys](https://paxtechservices.gumroad.com/l/agent-security-keys-signing?utm_source=site&utm_medium=article&utm_campaign=agent-keys) ($12) is a plain-English playbook on session keys, spend limits and keeping those limits outside the model, with a 15-point checklist.

For the full hands-on course covering secrets, sandboxes, untrusted repos, MCP servers and reviewing agent code, see Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

---
title: What can your coding agent actually read? A 15-minute inventory for Claude Code and Codex
slug: what-can-your-coding-agent-read
date: 2026-12-03
updated: 2026-12-30
author: PTS
related: stop-ai-agent-reading-env-secrets,ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,mcp-server-security-checklist
description: Your coding agent inherits your terminal. Here is a 15-minute check of the keys, files and commands it can reach, and how to shrink them.
---

Your coding agent can do whatever your user account can do, from the folder you start it in. That is the whole risk in one sentence. If your terminal can read your cloud keys, push to `main` or drop a production table, so can an agent running in that terminal.

None of this means "don't use agents." It means deciding, on purpose, what the agent can touch. This takes about 15 minutes to map and 30 to fix. The same idea applies whether you use Claude Code, Codex or Cursor.

## Why bother

Three public reminders:

- Researchers audited 200 publicly deployed apps built with Claude Code and Lovable. 91% had at least one vulnerability ([arXiv 2606.23130](https://arxiv.org/abs/2606.23130)).
- Apiiro found more than 100,000 Claude Code `.claude/settings.local.json` files in public GitHub repos. About 1,100 of them held secrets such as API tokens and database passwords, as [reported by Ars Technica on Nov 9, 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/).
- One developer reported an agent running `drizzle-kit push --force` against their production database and wiping its tables ([anthropics/claude-code issue 27063](https://github.com/anthropics/claude-code/issues/27063)).

## Step 1: Map what it can reach

Run these in the same terminal and folder where you start your agent. They print names and identities only. Do not paste secret values into an AI chat, a ticket or a worksheet.

Who is the agent running as?

```bash
whoami
pwd
```

Which secrets sit in environment variables? Names only.

```bash
env | cut -d= -f1 | grep -iE 'key|token|secret|pass|auth|database_url|dsn'
```

Which cloud and code accounts are logged in? Skip any tool you do not have.

```bash
aws sts get-caller-identity
gcloud auth list
az account show --query user
gh auth status
kubectl config current-context
```

Which key files exist, and what variable names are in your `.env`?

```bash
ls -a ~/.ssh ~/.aws ~/.kube ~/.config/gcloud 2>/dev/null
ls -a | grep -E '^\.env'
grep -oE '^[A-Za-z_][A-Za-z0-9_]*' .env
```

Write down each account and role you find. A logged-in admin role is a big blast radius. Also list your MCP servers: run `/mcp` in a Claude Code session, look for `[mcp_servers.*]` in `~/.codex/config.toml`, or open `.cursor/mcp.json`. A longer pass over those servers is in the [MCP server security checklist](/articles/mcp-server-security-checklist.html).

A ready-to-run version of this inventory, which prints names only, is in the [open-source starter repo](https://github.com/paxtechnologyservices/agent-blast-radius).

## Step 2: Keep settings files out of git

The leaked files above are local settings files that ended up in public repos. Claude Code saves some "don't ask again" approvals to `.claude/settings.local.json` at the repository root ([Claude Code permissions](https://code.claude.com/docs/en/permissions)). Add this to your `.gitignore` today:

```text
.claude/settings.local.json
.env
.env.*
!.env.example
```

## Step 3: Set a safe default

For Claude Code, the project file `.claude/settings.json` can deny reads of key files and dangerous commands, ask before risky ones, turn the sandbox on, and disable bypass-permissions mode. Anthropic's own docs say deny rules are not a complete block: they apply to built-in file tools and to some Bash commands such as `cat .env`, but not to a script that opens files itself, or to a command that reads files without naming them, such as `grep -r pattern .`. For OS-level enforcement, enable the sandbox ([permissions](https://code.claude.com/docs/en/permissions), [settings reference](https://code.claude.com/docs/en/settings-reference), [sandboxing](https://code.claude.com/docs/en/sandboxing)).

The sandbox is off by default. Even when it is on, sandboxed commands can still read most of the machine by default, including credential files such as `~/.ssh` and `~/.aws/credentials`, unless you add `filesystem.denyRead`. The sandbox also wraps shell commands only. Built-in file tools, MCP servers and hooks run outside it.

A starter settings file is in the [open-source starter repo](https://github.com/paxtechnologyservices/agent-blast-radius). For a closer look at deny lists, ignore files and what they miss, see [How to stop your AI coding agent reading .env and secrets](/articles/stop-ai-agent-reading-env-secrets.html).

For Codex, a cautious start in `~/.codex/config.toml` is a workspace-write sandbox, approval on request and network access off:

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

Codex no longer supports `approval_policy = "untrusted"`. If an older config still has that value, remove it or the client may fail to start ([Codex config basics](https://developers.openai.com/codex/config-basic), [agent approvals and security](https://developers.openai.com/codex/agent-approvals-security)).

If you use Cursor, add a `.cursorignore` for secrets, and remember that the terminal and MCP tools are not blocked by that file. Details are in the permissions audit and in [Cursor's ignore file docs](https://cursor.com/docs/reference/ignore-file).

A deny list is a seatbelt, not a wall. The sandbox is what stops a process from reaching outside its box, so use both. Skip-all-prompts modes belong only inside a throwaway container or VM that holds no production credentials.

## Step 4: Rerun it monthly

Rerun the inventory whenever you add a new agent, an MCP server or a cloud account. Everything on the list should be something you recognize, with a token scoped to what it needs. A 10-minute pass over the settings themselves is in [A 10-minute AI coding agent permissions audit](/articles/ai-coding-agent-permissions-audit.html).

Setting names in this article were checked against official Claude Code, Codex and Cursor docs on December 3, 2026. Tools change fast, so check your version.

## Want the checklist?

PTS wrote a free 9-page checklist with a worksheet and the starter files: [Agent Blast Radius Checklist on Gumroad](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1).

For the chat side of the same problem, the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19) adds a Safe to Paste? check and 40 IT and security prompts that treat pasted text as data, each with a step to check the answer before you use it.

To run the same kind of inventory across every AI tool your team uses, not just coding agents, [AI at Work, Locked Down](https://paxtechservices.gumroad.com/l/ai-at-work-locked-down?utm_source=site&utm_medium=article&utm_campaign=ai-at-work) (from $49) has a tool inventory that scores each one Low, Medium or High, plus an editable AI acceptable use policy and a 30-day plan.

If you want a step-by-step course that takes you from this inventory through secrets, untrusted repos, MCP servers and code review, see Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

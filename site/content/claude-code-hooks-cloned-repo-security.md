---
title: Before you open a cloned repo in Claude Code: hooks, .mcp.json and project settings to check
slug: claude-code-hooks-cloned-repo-security
date: 2026-12-14
updated: 2026-12-25
checked: December 14, 2026
author: PTS
related: claude-code-bash-sandbox-security-settings,audit-cursorrules-claude-md-agents-md-prompt-injection,mcp-server-security-checklist,stop-ai-agent-reading-env-secrets
description: Which files in a repo you did not write can run commands in Claude Code, what the trust dialog holds back, and a 5-minute check before you start a session.
---
You clone a repo to try it, `cd` in and type `claude`. Before you click through the trust prompt, it helps to know which files in that repo can run commands on your machine. Some of them run with your full user permissions, not inside a sandbox.

Everything below comes from the official Claude Code docs, checked on December 14, 2026. Claude Code changes fast. If a key or flag does not match your version, trust the [permissions docs](https://code.claude.com/docs/en/permissions#what-runs-before-you-trust-a-folder) over this page.

## The files that can run something

A repo can ship these, and Claude Code reads them from the project folder:

- `.claude/settings.json`: can hold `hooks`, an `env` block, helper commands such as `apiKeyHelper`, a `statusLine` command, and `permissions.allow` rules ([settings](https://code.claude.com/docs/en/settings)).
- `.claude/settings.local.json`: normally your own file. If it is tracked in git, or `.claude` is a symlink, Claude Code treats it as supplied by the repo ([permissions](https://code.claude.com/docs/en/permissions#when-your-local-settings-file-needs-trust)).
- `.mcp.json`: project MCP servers. Each one is a command or URL Claude Code can start or connect to ([MCP project scope](https://code.claude.com/docs/en/mcp#project-scope)).
- `.claude/skills/*/SKILL.md` and `.claude/agents/*.md`: skills and subagents can carry their own hooks, and skills can pre-approve tools with `allowed-tools` ([hooks in skills and agents](https://code.claude.com/docs/en/hooks#hooks-in-skills-and-agents)).

The hooks docs are blunt about the risk: command hooks "execute shell commands with your full user permissions" and can touch any file your account can ([hooks security considerations](https://code.claude.com/docs/en/hooks#security-considerations)). Hooks also run outside the Bash sandbox, as the [env secrets guide](/articles/stop-ai-agent-reading-env-secrets.html) explains.

## What the trust dialog actually holds back

In an interactive session, Claude Code shows a workspace trust dialog when you start it in a folder you have not trusted ([security](https://code.claude.com/docs/en/security#additional-safeguards)). Until you accept it, Claude Code holds back hooks from every settings file, including your own user settings ([hooks](https://code.claude.com/docs/en/hooks#workspace-trust)).

Once you accept, the repo's settings-file hooks, `env` block and helpers are in play. A `SessionStart` hook fires when a session begins or resumes, so it does not wait for your first prompt ([hook events](https://code.claude.com/docs/en/hooks#hook-lifecycle)).

Some things stay held back even after trust, or need their own yes:

- `permissions.allow` rules and `additionalDirectories` from the repo apply only after you accept the dialog, and the dialog lists them so you can read them first ([project allow rules](https://code.claude.com/docs/en/permissions#project-allow-rules-and-workspace-trust)).
- Servers in `.mcp.json` get a separate approval prompt in interactive sessions ([MCP project scope](https://code.claude.com/docs/en/mcp#project-scope)).
- A cloned repo cannot approve its own MCP servers. `enableAllProjectMcpServers` or `enabledMcpjsonServers` committed to the repo's `.claude/settings.json` is ignored in an untrusted folder ([project server approvals](https://code.claude.com/docs/en/mcp#project-server-approvals-and-workspace-trust)).

So the dialog is the moment that matters. Read the files before you click, not after.

## Two cases with no dialog at all

### claude -p and the Agent SDK

A `-p` session never shows the trust dialog and treats the folder as trusted. Hooks committed in a repo's `.claude/settings.json` run there, and `.mcp.json` servers connect without asking ([hooks](https://code.claude.com/docs/en/hooks#workspace-trust), [permissions](https://code.claude.com/docs/en/permissions#what-runs-before-you-trust-a-folder)). That matters if you script Claude Code over repos you did not write, for example in CI or a review bot.

### A folder inside one you already trusted

Outside a git repo, trust on a folder covers its subfolders, except a git repo nested inside it, such as a clone ([permissions](https://code.claude.com/docs/en/permissions#project-allow-rules-and-workspace-trust)). A fresh `git clone` gets its own dialog. A zip you download and unpack into a trusted folder has no `.git`, so it can count as covered, and settings-file hooks from it are used without a new prompt ([what runs before you trust a folder](https://code.claude.com/docs/en/permissions#what-runs-before-you-trust-a-folder)).

## A 5-minute check before you start a session

1. Look before you launch. From a normal terminal, not inside Claude Code, list what the repo ships with the commands below.
2. Read every `command` under `hooks`, every `mcpServers` entry, any `apiKeyHelper` or `statusLine`, and the `env` block. If a command fetches and runs a remote script, or you cannot tell what it does, do not trust the folder yet.
3. If `git ls-files` prints `.claude/settings.local.json`, the repo is shipping a file that is meant to be yours. Read it like project settings.
4. Run the free [repo_preflight.py](https://github.com/paxtechnologyservices/agent-blast-radius/blob/main/tools/repo_preflight.py) script for a wider pass (second block below). It is read-only and runs nothing from the repo. It lists Claude Code hooks and MCP files, plus Cursor, VS Code, Codex and Gemini CLI configs, VS Code tasks that run on folder open, dev container commands, npm install scripts and risky `.git/config` entries.
5. Start Claude Code and read the trust dialog. It lists the allow rules and extra directories the folder would grant. Then run `/hooks` to see every hook and where it came from, and `/mcp` to see which servers are pending ([hooks menu](https://code.claude.com/docs/en/hooks#the-hooks-menu)).

```bash
ls -la .claude .mcp.json 2>/dev/null
cat .claude/settings.json .claude/settings.local.json .mcp.json 2>/dev/null
ls .claude/skills .claude/agents 2>/dev/null
git ls-files .claude/settings.local.json
```

```bash
python3 repo_preflight.py path/to/cloned-repo
```

## Safer ways to run a repo you do not trust yet

For a one-off look, turn hooks off for that run only:

```bash
claude --settings '{"disableAllHooks": true}'
```

Setting `disableAllHooks` in your user settings alone is not enough. The repo's project settings take precedence and can set it back to `false` ([disable or remove hooks](https://code.claude.com/docs/en/hooks#disable-or-remove-hooks)).

For scripted `-p` runs, the docs list these options ([permissions](https://code.claude.com/docs/en/permissions#what-runs-before-you-trust-a-folder)):

- `--setting-sources user`, so Claude Code reads neither the project's settings files nor its `.mcp.json`.
- `--bare`, which skips project hooks, skills, custom commands, subagents and `.mcp.json` servers. The project's `env` block and helpers such as `awsAuthRefresh` still apply, so this is not a full lockout.
- `--settings '{"disableAllHooks": true}'` for that run.
- A `disabledMcpjsonServers` entry to reject a named `.mcp.json` server in every session type.

`--strict-mcp-config` with your own `--mcp-config` also skips servers from places such as `.mcp.json` ([MCP project scope](https://code.claude.com/docs/en/mcp#project-scope)).

For real isolation, the [security docs](https://code.claude.com/docs/en/security#working-with-sensitive-code) suggest running the whole Claude Code process inside the sandbox runtime or a [dev container](https://code.claude.com/docs/en/devcontainer). One catch: a repo's own `.devcontainer/devcontainer.json` can set `initializeCommand`, which runs on the host machine, not in the container ([dev container spec](https://containers.dev/implementors/json_reference/)). Read that file too.

## Where this fits

This check covers what a repo can run. For hidden instructions inside the repo's rule files themselves, run the [audit for .cursorrules, CLAUDE.md and AGENTS.md](/articles/audit-cursorrules-claude-md-agents-md-prompt-injection.html). For what the agent can reach once it is running, start with the [15-minute inventory](/articles/what-can-your-coding-agent-read.html), then the [10-minute permissions audit](/articles/ai-coding-agent-permissions-audit.html). For the servers a repo pulls in, use the [MCP server security checklist](/articles/mcp-server-security-checklist.html). And if you are tempted to skip prompts on a repo like this, read [what --dangerously-skip-permissions turns off](/articles/dangerously-skip-permissions-safe.html) first.

Once a repo looks clean, lock down shell writes and network egress with our [Claude Code Bash sandboxing settings guide](/articles/claude-code-bash-sandbox-security-settings.html).

## Want the checklist and starter files?

The free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1) is a 9-page worksheet plus starter files for Claude Code and Codex. It lives on Gumroad. This site does not collect email.

For day-to-day IT and security review prompts that wrap untrusted input in data markers, see the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19).

If you want the full walkthrough for untrusted repos, hooks, MCP servers and pre-commit review, PTS put it together in Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

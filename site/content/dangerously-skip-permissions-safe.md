---
title: Is --dangerously-skip-permissions safe? Running Claude Code and Codex without prompts
slug: dangerously-skip-permissions-safe
date: 2026-12-03
updated: 2026-12-28
author: PTS
related: claude-code-bash-sandbox-security-settings,claude-code-hooks-cloned-repo-security,codex-config-toml-security-settings,ai-coding-agent-permissions-audit
description: What Claude Code's bypass mode and Codex's yolo flag actually turn off, what still protects you, and a safer way to get fewer prompts.
---

Short answer: not on your everyday machine. Both Anthropic and OpenAI say so in their own docs, and the reasons are specific. This guide shows what the "skip all prompts" switches turn off, what still applies, and how to cut the prompt fatigue without handing your whole account to the agent.

## What Claude Code's bypass mode does

Claude Code has several permission modes. The most permissive is `bypassPermissions`. Anthropic's table lists what runs without asking as "Everything" and the best use as "Isolated containers and VMs only" ([permission modes](https://code.claude.com/docs/en/permission-modes)).

You turn it on at launch, with `claude --permission-mode bypassPermissions` or the older flag `--dangerously-skip-permissions`. You cannot switch into it from a session that started without it.

The docs carry a plain warning: `bypassPermissions` "offers no protection against prompt injection or unintended actions." Prompt injection is when text the agent reads, such as a web page, an issue or a file in a repo you cloned, contains instructions the agent then follows. With prompts off, nothing stops it.

## What still applies in bypass mode

Not everything is switched off. According to the same page:

- Deny rules still block in every mode, including `bypassPermissions`.
- Allow rules have no effect in this mode, because everything is already allowed.
- Tools matched by an explicit ask rule still prompt.
- Recognized `rm` and `rmdir` removals of critical paths still prompt.

So a deny list in your settings is still worth having, even when you plan to run without prompts. Remember its limits: deny rules cover Claude's built-in tools and some shell commands, not every way a script can read a file. The sandbox is what enforces limits at the operating-system level ([how to set it up](/articles/claude-code-bash-sandbox-security-settings.html)). More on that in [How to stop your AI coding agent reading .env and secrets](/articles/stop-ai-agent-reading-env-secrets.html).

## Built-in guardrails around the switch

Claude Code adds a few guardrails of its own:

- On Linux and macOS it refuses to start in bypass mode as root or under `sudo`. That check is skipped inside a recognized sandbox. For autonomous runs in a container, Anthropic points to its dev container setup, which runs Claude Code as a non-root user ([dev container docs](https://code.claude.com/docs/en/devcontainer)).
- A repository cannot switch it on for you. If `"bypassPermissions"` is set as `defaultMode` in `.claude/settings.json` or `.claude/settings.local.json`, it does not take effect and the session starts in Manual mode.
- Administrators can block the mode entirely by setting `permissions.disableBypassPermissionsMode` to `"disable"` in managed settings.

## A middle path: fewer prompts without bypass

If your real problem is "too many prompts," Anthropic suggests auto mode instead. In auto mode a second model, the classifier, reviews actions in place of you, with background safety checks. The docs say that from Claude Code v2.1.283 it is the starting mode for interactive terminal and VS Code sessions, and earlier versions use it on certain paid plans. Check your version and your own mode with `Shift+Tab`.

Other options from the same page:

- `acceptEdits`: file edits and common filesystem commands run without asking, everything else still asks. A good fit when you are reviewing the diff anyway.
- `plan`: the agent explores and proposes, without editing your source.
- `dontAsk`: anything that would prompt is denied, which suits locked-down CI.

## What the Codex equivalent does

Codex has two separate layers: a sandbox mode (what it can technically do) and an approval policy (when it must ask). That split gives you a useful distinction ([agent approvals and security](https://developers.openai.com/codex/agent-approvals-security)).

- `--ask-for-approval never` (or `-a never`) only stops the questions. It works with every sandbox mode, so `--sandbox workspace-write --ask-for-approval never` still keeps the OS sandbox on.
- `--dangerously-bypass-approvals-and-sandbox`, alias `--yolo`, is different. The docs list it as "No sandbox; no approvals (not recommended)." It is the same as `--sandbox danger-full-access` with no prompts.

If you want fewer interruptions, change the approval side and keep the sandbox. The [Codex config.toml security settings](/articles/codex-config-toml-security-settings.html) guide covers which keys to set. The docs also describe a granular approval policy, which keeps some prompt categories interactive while rejecting the others, and an Auto-review mode that sends eligible approval requests to a reviewer agent instead of to you.

One more Codex rule worth knowing: destructive app or MCP tool calls always require approval when the tool advertises a destructive annotation, unless the tool advertises a read annotation.

## When no-prompt mode is reasonable

Both vendors point to the same place: an isolated environment. OpenAI notes that inside a container you may need `danger-full-access` because the Linux sandbox can fail to start under Docker, and then the container is your boundary. It also warns that a malicious project can exfiltrate anything available inside the dev container, including Codex credentials, so use that pattern only with trusted repositories.

Our checklist for a throwaway environment, based on those warnings:

1. Use a container or VM you can delete. Do not use your daily laptop session.
2. Put only the project folder in it. Do not mount `~/.ssh`, `~/.aws`, `~/.kube` or your cloud CLI config.
3. Give it a narrowly scoped, short-lived token for the one job, never an admin login or production credentials.
4. Keep the repo trusted. Do not point a no-prompt agent at code you just cloned from a stranger.
5. Limit outbound network access if you can, since that is how data leaves.
6. Review the result like any other pull request before it goes near `main`.

## Quick answer for your setup

- Everyday machine: stay in the default or auto mode, keep a deny list, turn the sandbox on.
- Want fewer prompts: try auto mode, `acceptEdits`, or Codex `on-request` with `workspace-write`.
- Unattended or batch work: a disposable container or VM, no production credentials, trusted repo only.

To see what your agent could reach today, run the [15-minute inventory](/articles/what-can-your-coding-agent-read.html). For the settings themselves, see the [10-minute permissions audit](/articles/ai-coding-agent-permissions-audit.html). If your agent also uses MCP servers, read the [MCP server security checklist](/articles/mcp-server-security-checklist.html).

Setting names and flags in this article were checked against official Claude Code and Codex docs on December 3, 2026. Tools change fast, so check your version.

## Want the checklist?

PTS wrote a free 9-page checklist with a worksheet and starter files for Claude Code and Codex: [Agent Blast Radius Checklist on Gumroad](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-5).

For structured IT and security review prompts that separate instructions from pasted data, see the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19).

If you want a step-by-step setup for sandboxes, secrets, untrusted repos and reviewing agent changes before they hit main, PTS covers it in Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

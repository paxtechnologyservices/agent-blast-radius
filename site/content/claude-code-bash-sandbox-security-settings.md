---
title: Claude Code Bash sandboxing settings explained: filesystem limits, allowedDomains and the 4 escape hatches
slug: claude-code-bash-sandbox-security-settings
date: 2026-12-25
updated: 2026-12-25
checked: December 25, 2026
author: PTS
related: dangerously-skip-permissions-safe,claude-code-hooks-cloned-repo-security,stop-ai-agent-reading-env-secrets,codex-config-toml-security-settings
description: How Claude Code Bash sandboxing works on macOS, Linux and WSL2, which credentials stay readable by default, and the four settings that close silent escape hatches.
---
Claude Code runs shell commands to install packages, run tests and inspect your repo. By default, Bash sandboxing is off, so any approved shell command can write anywhere your user account can write and connect to any host your machine can reach.

Turning sandboxing on is a big upgrade over approval prompts alone, because the operating system enforces write and network limits while the command runs. Still, Anthropic states plainly in the official docs that Bash sandboxing is not a security boundary. Four default behaviors let commands slip past it unless you close them in `~/.claude/settings.json`.

Everything below was checked against official Anthropic documentation on December 25, 2026, including [Bash sandboxing overview](https://code.claude.com/docs/en/sandboxing), [Set up Bash sandboxing](https://code.claude.com/docs/en/sandbox-setup) and [Bash sandboxing reference](https://code.claude.com/docs/en/sandbox-reference).

## What Bash sandboxing covers, and what runs outside it

Claude Code enforces the OS sandbox on three shell tools and any child processes or subagents they start:

- **Bash** (standard shell commands, builds and tests)
- **PowerShell** (when the PowerShell tool is enabled)
- **Monitor** (background commands streaming output to Claude)

Everything else runs outside the sandbox with your normal user permissions:

- Built-in file and web tools: `Read`, `Edit`, `Write`, `WebFetch` and `WebSearch` (governed by your permission rules, not the OS sandbox)
- Command hooks, local MCP servers, plugin LSP servers and monitors, status line commands and `apiKeyHelper` scripts
- Git commands Claude Code runs itself for features like worktrees
- Commands you type after `!` at the Claude Code prompt
- Any command in `sandbox.excludedCommands`, any unsandboxed retry, or any command run when the sandbox fails to start

Because hooks and local MCP servers run outside the sandbox, pair sandboxing with a quick repo check before opening unfamiliar code. See our guide on [checking hooks and .mcp.json in a cloned repo](/articles/claude-code-hooks-cloned-repo-security.html).

## Prerequisites and turning sandboxing on

- **macOS:** Nothing to install. macOS enforces the sandbox natively.
- **Linux and WSL2:** Install `bubblewrap` and `socat` first, then restart Claude Code:

```bash
sudo apt-get install bubblewrap socat
```

On Ubuntu, AppArmor can block `bubblewrap` from starting; check `/sandbox` (Dependencies tab) if it reports a missing prerequisite or AppArmor restriction. On Windows, run Claude Code inside WSL2 to use Bash sandboxing.

To turn sandboxing on for one project, run `/sandbox` inside Claude Code and choose a mode. That writes to `.claude/settings.local.json`:

- **Sandbox commands, with regular permissions (default):** Keeps your normal permission prompts while enforcing OS write and network limits.
- **Sandbox commands, with auto-allow:** Auto-approves most sandboxed Bash commands so you see fewer prompts (still prompts on ask rules such as `Bash(git push *)`). Note that in Claude Code v2.1.345 and later, auto-allow does not auto-approve commands in `auto` permission mode.

To turn sandboxing on across every project, set `sandbox.enabled` to `true` in `~/.claude/settings.json`.

## The 4 silent escape hatches to close

Turning on `"enabled": true` is only half the job. Four defaults let a command leave the sandbox or leak data unless you lock them down.

### 1. Unsandboxed retries after a blocked command

When a sandboxed command fails on a write or network block, Claude can ask to retry it outside the sandbox. In Manual permission mode you see a prompt with "unsandboxed" in the title. In `bypassPermissions` mode, `auto` mode, or when a command matches an allow rule like `Bash(curl *)`, that unsandboxed retry can run with no prompt at all.

**Fix:** Set `"allowUnsandboxedCommands": false` (or enable Strict sandbox mode on the Overrides tab of `/sandbox`). Commands you explicitly list in `excludedCommands` and commands you type after `!` can still run outside the sandbox.

### 2. Silent fallback when bubblewrap is missing

If sandboxing cannot start (for example, `bubblewrap` was removed or AppArmor blocked it), Claude Code falls back to running shell commands unsandboxed by default. Running `/status` shows a "Sandbox not running" line (Claude Code v2.1.327+), but you have to look.

**Fix:** Set `"failIfUnavailable": true` so Claude Code refuses to start rather than silently running without isolation.

### 3. Unlisted network hosts

The allowed domain list starts empty, which sounds like "no network." In reality, your permission mode decides what happens on unlisted hosts. In Manual mode you get a prompt; in `bypassPermissions` mode the command connects with no prompt.

**Fix:** Set `"strictAllowlist": true` under `sandbox.network`, and list only the specific hosts your build needs in `allowedDomains` (exact host like `registry.npmjs.org` or subdomain wildcard like `*.npmjs.org`). Avoid broad hosts like `github.com`, because a sandboxed command can exfiltrate anything it can read to any host on the allowlist. Also note that the sandbox network proxy checks hostnames (leaving room for domain fronting) and most database drivers ignore `HTTPS_PROXY` and fail inside the sandbox.

### 4. Credentials and home-folder files that stay readable

In Claude Code v2.1.341 and later, the sandbox hides several common credential locations from sandboxed commands by default: `~/.ssh` (except `known_hosts`, `allowed_signers` and up to 100 `*.pub` files), `~/.aws`, `~/.config/gcloud`, `~/.azure`, `~/.okta`, `~/.vault-token`, `~/.terraform.d/credentials.tfrc.json`, `~/.terraformrc`, `~/.gnupg` and Claude Code's own sign-in token files.

What stays **readable** by default inside sandboxed commands:

- `~/.npmrc`, `~/.kube/config`, GitHub CLI tokens, Git over HTTPS credentials and Docker config
- Exported environment variables in your shell, such as `GITHUB_TOKEN` or API keys
- Most of your home folder, plus API keys saved in `~/.claude.json`, macOS Keychain items and Windows profile credentials under WSL2
- In some Claude Desktop Code tab sessions, even the default hidden locations can stay readable unless you add explicit `sandbox.credentials.files` deny entries

**Fix:** Deny extra credential files and env vars in `sandbox.credentials`, enable `permissions.blockReadsOutsideWorkingDirectories: true` (Claude Code v2.1.257+), and add `Read(...)` deny rules for Claude's built-in Read tool (which runs outside the sandbox). For a deeper walkthrough of blocking `.env` and secret files across tools, see [how to stop an AI coding agent from reading .env secrets](/articles/stop-ai-agent-reading-env-secrets.html).

## A hardened ~/.claude/settings.json baseline

Start from this baseline and add only the registries or cache folders your project actually uses. Keep any `allowWrite` folder off your `$PATH` and away from shell startup files like `~/.bashrc`, and on Linux or WSL2 create each `allowWrite` folder before adding it.

```json
{
  "sandbox": {
    "enabled": true,
    "failIfUnavailable": true,
    "allowUnsandboxedCommands": false,
    "network": {
      "strictAllowlist": true,
      "allowedDomains": [
        "registry.npmjs.org",
        "pypi.org",
        "files.pythonhosted.org"
      ]
    },
    "credentials": {
      "files": [
        { "path": "~/.npmrc", "mode": "deny" },
        { "path": "~/.kube", "mode": "deny" }
      ],
      "envVars": [
        { "name": "GITHUB_TOKEN", "mode": "deny" }
      ]
    }
  },
  "permissions": {
    "blockReadsOutsideWorkingDirectories": true,
    "deny": [
      "Read(~/.aws/**)",
      "Read(~/.ssh/**)",
      "Read(~/.npmrc)",
      "Read(~/.kube/**)",
      "Read(**/.env)",
      "Read(**/.env.*)"
    ]
  }
}
```

Watch out for `.git` writes too: sandboxed commands cannot edit `.git/hooks` or `.git/config`, but they can still write to parts of `.git`. On an untrusted repository, do not rely on Bash sandboxing alone. Run Claude Code inside a disposable container or VM, as covered in [running coding agents without prompts safely](/articles/dangerously-skip-permissions-safe.html). If you also use OpenAI Codex, compare these keys with our [Codex config.toml security settings guide](/articles/codex-config-toml-security-settings.html).

## 2-minute check that your sandbox is actually enforcing

Open Claude Code in Manual permission mode inside a project folder (not your home directory) and ask it to run two probe commands:

```bash
touch ~/sandbox-probe
curl --noproxy '*' https://example.com
```

Approve the commands if prompted, and decline any offer to retry them unsandboxed. Expected results:

1. `touch ~/sandbox-probe` fails with `Read-only file system` on Linux and WSL2, or `Operation not permitted` on macOS.
2. `curl --noproxy '*' https://example.com` fails with `Could not resolve host`.

If `~/sandbox-probe` was created, delete it and run `/status` and `/sandbox` to see why the sandbox did not start.

## Frequently asked questions

### Is Claude Code Bash sandboxing enough for an untrusted repository?

No. Anthropic explicitly documents that Bash sandboxing is not a security boundary. Hooks, local MCP servers, built-in file tools and excluded commands run outside the sandbox. For an untrusted repo, run Claude Code inside a container or virtual machine with a network allowlist.

### Does Bash sandboxing block Claude's Read and Edit tools?

No. The OS sandbox only covers shell commands from the Bash, PowerShell and Monitor tools. Claude's built-in `Read`, `Edit` and `Write` tools run inside Claude Code itself and follow your `permissions` rules, which is why you should combine `sandbox.credentials` with `Read(...)` deny rules and `permissions.blockReadsOutsideWorkingDirectories: true`.

### Why did a command still reach the internet when allowedDomains was empty?

By default, unlisted hosts fall back to your permission mode, so Manual mode prompts you and `bypassPermissions` mode allows the connection silently. Set `sandbox.network.strictAllowlist` to `true` to refuse unlisted hosts with no prompt.

### What is the difference between auto-allow and auto mode?

Auto-allow (`sandbox.autoAllowBashIfSandboxed`) is a sandbox mode that skips approval prompts for most sandboxed Bash commands. Auto mode is a permission mode where a classifier reviews Claude's actions before they run. In Claude Code v2.1.345 and later, auto-allow does not bypass the classifier in auto mode.

## Want the checklist and starter files?

The free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1) is a 9-page worksheet plus starter config files for Claude Code and Codex. It lives on Gumroad. This site does not collect email.

For day-to-day IT and security review prompts that separate instructions from pasted logs and configs, see the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19).

If you want a step-by-step setup covering sandboxes, secrets, untrusted repos and pre-commit review, PTS put it together in Ship It Safe on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($39) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=article&utm_campaign=ship-it-safe) ($79).

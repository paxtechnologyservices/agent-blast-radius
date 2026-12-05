"""Question pages, /questions/ index and /glossary/ for the PTS security notes site.

Imported by build.py. Everything here renders through build.py helpers (page, md,
inline, u, absurl, aib_url, ...), so the look, CSP and asset hashing stay the same.
"""
from __future__ import annotations

import html
import re

PUBLISHED = "2026-12-05"
PUBLISHED_LONG = "December 5, 2026"

CC = "https://code.claude.com/docs/en"
CX = "https://learn.chatgpt.com/docs"
CU = "https://cursor.com/docs"
MCPDOC = "https://modelcontextprotocol.io/docs"

GH = "https://github.com/paxtechnologyservices/agent-blast-radius/blob/main"

# ---------------------------------------------------------------------------
# Question pages
# ---------------------------------------------------------------------------

QUESTIONS = [
    # ------------------------------------------------------------------ 1
    {
        "slug": "is-it-safe-to-let-claude-code-run-without-approvals",
        "title": "Is it safe to let Claude Code run without approvals?",
        "description": "Auto mode cuts prompts with a safety check. Bypass mode skips them all. What each one still blocks, where it is fine to use, and a safer setup.",
        "short": "Not if you mean bypass mode: Anthropic's docs say `bypassPermissions` belongs in isolated containers and VMs only, and that it offers no protection against prompt injection or unintended actions. Auto mode is the middle path, because a separate classifier reviews actions before they run, but the docs say it reduces prompts and does not guarantee safety.",
        "cta": "checklist",
        "related": ["dangerously-skip-permissions-safe", "stop-ai-agent-reading-env-secrets", "ai-coding-agent-permissions-audit"],
        "related_q": ["is-cursor-yolo-mode-safe", "claude-code-vs-codex-cli-permissions", "can-ai-coding-agents-read-my-env-file-and-ssh-keys"],
        "body": """## What "without approvals" can mean

Claude Code has six permission modes. Here is what runs without asking in each, from Anthropic's table ([permission modes](%(CC)s/permission-modes)):

| Mode | What runs without asking | Anthropic's suggested use |
| --- | --- | --- |
| `default` (Manual) | File reads inside your working directories, plus actions that need no approval | Sensitive work, unfamiliar code |
| `acceptEdits` | Reads, file edits, and common filesystem commands such as `mkdir`, `touch`, `mv` and `cp` | Iterating on code you are reviewing |
| `plan` | Reads, plus classifier-approved commands when auto mode is available | Exploring a codebase before changing it |
| `auto` | Everything, with background safety checks | Long tasks, reducing prompt fatigue |
| `dontAsk` | File reads in your working directories and pre-approved tools. Anything that would prompt is denied | Locked-down CI and scripts |
| `bypassPermissions` | Everything | Isolated containers and VMs only |

So "no approvals" is two different things. `auto` swaps you for a reviewer. `bypassPermissions` removes the review.

## Auto mode: fewer prompts, still a check

In auto mode a separate classifier model reviews actions before they run and blocks the ones it judges risky. The docs say it looks for actions that go beyond your request, target unrecognized infrastructure, or follow hostile content Claude read. From Claude Code v2.1.283 it is the built-in starting mode for interactive terminal and VS Code sessions.

Anthropic is direct about the limit: auto mode "reduces permission prompts but does not guarantee safety," and is for tasks where you trust the general direction, not for sensitive operations. If the classifier blocks an action 3 times in a row or 20 times in total, Claude Code pauses auto mode and goes back to prompting.

## Bypass mode: what it still blocks, and what it does not

You start it with `claude --permission-mode bypassPermissions` or the older `--dangerously-skip-permissions` flag. It disables permission prompts and safety checks, including for writes to protected paths such as `.git` and `.claude`. The docs warn that it "offers no protection against prompt injection or unintended actions." Prompt injection means text the agent reads, such as a web page, an issue or a cloned repo's files, carries instructions the agent then follows.

What still applies in bypass mode:

- Deny rules still block, in every mode.
- Allow rules do nothing, because everything is already allowed.
- A short list of actions no mode auto-approves still ends in a prompt or a denial, including recognized `rm` and `rmdir` removals of critical paths.
- On Linux and macOS it refuses to start as root or under `sudo`, unless it is inside a recognized sandbox.
- A repository cannot turn it on for you. If `bypassPermissions` is set as `defaultMode` in `.claude/settings.json` or `.claude/settings.local.json`, it does not take effect and the session starts in Manual mode.

## Where it is reasonable

Inside a container or VM that holds nothing you would mind losing, on a repo you trust. Anthropic's dev container docs allow `--dangerously-skip-permissions` for unattended work there, run as a non-root user, and then add a warning: a malicious project can still exfiltrate anything reachable inside the container, including the Claude Code credentials in `~/.claude` ([dev containers](%(CC)s/devcontainer)). So:

- Do not mount `~/.ssh` or cloud credential files into the container.
- Use repository-scoped or short-lived tokens.
- Limit outbound network access, as the dev container setup does with its firewall script.

On your everyday laptop, with your cloud logins and keys in reach, skip it.

## A safer starting setup

Put this in `~/.claude/settings.json`, then test it on a throwaway project first:

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)"],
    "disableBypassPermissionsMode": "disable"
  },
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false
  }
}
```

`disableBypassPermissionsMode` stops anyone from entering bypass mode, and a session started with the flag opens in another mode. Admins normally set it in managed settings. In your own user file it is a seatbelt for you, not a policy. The sandbox is off by default, `sandbox.enabled` turns it on, and `allowUnsandboxedCommands: false` removes the retry-outside-the-sandbox escape hatch.

To check a settings file you already have, paste it into the free [Claude Code settings scanner](/tools/claude-code-settings-scanner/). It runs in your browser and flags wide allow rules, saved secrets and missing guardrails.

## Fewer prompts without bypass

1. Use auto mode, or `acceptEdits` when you are reviewing the diff anyway.
2. Turn on the sandbox with `/sandbox`. In auto-allow mode, sandboxed commands run without a prompt, while deny rules and ask rules like `Bash(git push *)` still apply.
3. Add narrow allow rules for commands you run all day, such as `Bash(npm run test *)`, instead of allowing everything.
4. For a session nobody is watching, set `permissions.denyInsteadOfPrompting` to `true` in your user or managed settings, or use `dontAsk` mode. Calls that would have prompted are denied and the session keeps going.

The sandbox wraps shell commands only. Claude's file tools, local MCP servers and hooks run outside it, so keep deny rules and an MCP review in place too.""" % {"CC": CC},
        "faqs": [
            ("Does --dangerously-skip-permissions turn off my deny rules?",
             "No. Anthropic's docs say deny rules block in every mode, including bypassPermissions. Allow rules have no effect in that mode, because everything is already allowed."),
            ("Can I use it inside Docker?",
             "Anthropic's dev container setup is built for it, with a non-root user. The docs still warn that a malicious project can exfiltrate anything reachable inside the container, so keep host secrets out of it and limit network access."),
            ("Can a repo I clone switch bypass mode on?",
             "No. If bypassPermissions is set as defaultMode in a project's .claude/settings.json or .claude/settings.local.json, it does not take effect and the session starts in Manual mode."),
        ],
        "sources": [
            ("Claude Code: Choose a permission mode", CC + "/permission-modes"),
            ("Claude Code: Configure permissions", CC + "/permissions"),
            ("Claude Code: Settings reference (disableBypassPermissionsMode, denyInsteadOfPrompting)", CC + "/settings-reference"),
            ("Claude Code: Development containers", CC + "/devcontainer"),
            ("Claude Code: Configure the sandboxed Bash tool", CC + "/sandboxing"),
        ],
    },
    # ------------------------------------------------------------------ 2
    {
        "slug": "claude-code-vs-codex-cli-permissions",
        "title": "Claude Code vs Codex CLI: permission settings compared",
        "description": "Codex splits sandbox_mode from approval_policy. Claude Code uses permission modes and an optional sandbox. Side-by-side settings, defaults and safer configs for both.",
        "short": "Codex CLI uses two separate settings, `sandbox_mode` for what commands can technically touch and `approval_policy` for when it asks you, and its local sandbox is on by default. Claude Code uses one permission mode plus an optional Bash sandbox that stays off until you turn it on.",
        "cta": "checklist",
        "related": ["codex-config-toml-security-settings", "dangerously-skip-permissions-safe", "ai-coding-agent-permissions-audit"],
        "related_q": ["is-it-safe-to-let-claude-code-run-without-approvals", "can-ai-coding-agents-read-my-env-file-and-ssh-keys", "is-cursor-yolo-mode-safe"],
        "body": """## Side by side

All rows come from each vendor's own docs. Check your version, because both tools change often.

| | Claude Code | Codex CLI |
| --- | --- | --- |
| Settings file | `~/.claude/settings.json`, `.claude/settings.json` | `~/.codex/config.toml` |
| The main dial | `permissions.defaultMode`: `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions` | `approval_policy`: `on-request`, `never` or `granular`. Plus `sandbox_mode`: `read-only`, `workspace-write` or `danger-full-access` |
| Starting point | Auto mode for interactive terminal and VS Code sessions from v2.1.283 | In a version-controlled folder, `workspace-write` with `on-request`. Otherwise `read-only`, or until you trust the folder |
| Sandbox | Off by default. Turn it on with `/sandbox` or `sandbox.enabled` | OS-enforced for local runs, with network off and writes limited to the workspace |
| Network | Sandboxed commands go through a proxy that checks hosts against `network.allowedDomains`, which starts empty | Off in `workspace-write` unless `sandbox_workspace_write.network_access = true` |
| What the sandbox wraps | Shell commands and the processes they start. File tools, local MCP servers and hooks run outside it | Commands Codex runs for the model |
| Protected paths | `.git`, `.vscode`, `.idea`, `.claude` and more get per-mode rules | `.git`, `.agents`, `.codex` and `.aws` stay read-only inside writable roots |
| Automatic reviewer | Auto mode's classifier | `approvals_reviewer = "auto_review"` |
| The "skip everything" switch | `--dangerously-skip-permissions` (bypass mode) | `--dangerously-bypass-approvals-and-sandbox`, alias `--yolo` |
| Lock it down for a team | `permissions.disableBypassPermissionsMode` in managed settings | `allowed_sandbox_modes` and `allowed_approval_policies` in managed requirements |

## The difference that matters

Codex lets you stop the questions without removing the walls. `--ask-for-approval never` only turns off prompts, and it works with every sandbox mode, so `--sandbox workspace-write --ask-for-approval never` keeps the OS sandbox on. Removing both takes `--yolo`, or `--sandbox danger-full-access` with approvals off. The docs list the `--yolo` combination as "No sandbox; no approvals (not recommended)."

Claude Code's skip switch is one setting, and the sandbox is a separate thing you have to enable. Even in bypass mode, deny rules still block, so a deny list is worth writing in both tools.

Also note the retired setting. Codex no longer supports `approval_policy = "untrusted"`, and leaving it in a config can stop the client from starting. For an interactive read-only run, use `sandbox_mode = "read-only"` with `approval_policy = "on-request"`.

## A cautious config for each

Claude Code, in `~/.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./.env.*)", "Bash(git push --force *)"],
    "ask": ["Bash(git push *)", "Bash(npm publish *)"],
    "disableBypassPermissionsMode": "disable"
  },
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false
  }
}
```

Codex CLI, in `~/.codex/config.toml`:

```toml
sandbox_mode = "workspace-write"
approval_policy = "on-request"

[sandbox_workspace_write]
network_access = false
```

## Same goal, different knob

- **Fewer prompts, same boundary.** Claude: auto mode or `acceptEdits`. Codex: keep `on-request` inside `workspace-write`, or set `approvals_reviewer = "auto_review"`.
- **Unattended or CI runs.** Claude: `dontAsk`, or `permissions.denyInsteadOfPrompting`. Codex: `--sandbox read-only --ask-for-approval never`, or `codex exec --sandbox workspace-write`.
- **Let the agent reach the network.** Claude: add hosts to `sandbox.network.allowedDomains`. Codex: set `network_access = true`, and turn on the `network_proxy` feature if you want domain rules to apply.
- **Run with no guardrails.** Both vendors say to do it only inside a container or VM you are happy to lose.

## Which one is safer?

Neither is, by itself. The honest comparison is by configuration, not by brand. Codex ships with its sandbox on, so its default boundary is tighter. Claude Code has a detailed permission-rule system, and you opt in to its sandbox. In both, a local MCP server is a separate risk, covered in [Is an MCP server safe to install?](/questions/is-an-mcp-server-safe-to-install/).""",
        "faqs": [
            ("What is the Codex equivalent of --dangerously-skip-permissions?",
             "--dangerously-bypass-approvals-and-sandbox, with the alias --yolo. Codex's docs describe it as no sandbox and no approvals, and not recommended. If you only want no prompts, use --ask-for-approval never with a sandbox mode instead."),
            ("Is the Claude Code sandbox on by default?",
             "No. Anthropic's docs say the sandbox is off by default. Turn it on with /sandbox, or set sandbox.enabled to true in a settings file."),
            ("Does the Claude Code sandbox cover MCP servers?",
             "No. The sandbox wraps shell commands. Built-in file tools, command hooks and local MCP servers run outside it, with your full access."),
        ],
        "sources": [
            ("Claude Code: Choose a permission mode", CC + "/permission-modes"),
            ("Claude Code: Configure the sandboxed Bash tool", CC + "/sandboxing"),
            ("Claude Code: Settings reference", CC + "/settings-reference"),
            ("Codex: Agent approvals and security", CX + "/agent-approvals-security"),
            ("Codex: Configuration reference", CX + "/config-file/config-reference"),
            ("Codex: Command line options", CX + "/cli/reference"),
        ],
    },
    # ------------------------------------------------------------------ 3
    {
        "slug": "is-an-mcp-server-safe-to-install",
        "title": "Is an MCP server safe to install?",
        "description": "A local MCP server runs with your account's access. Six checks before you install one, how to catch a changed tool list, and how to run it in a container.",
        "short": "Only as safe as its code and the access you give it. A local MCP server is an ordinary program running as you, and the MCP project's own guide says to treat a third-party local server as untrusted code with exactly the privileges you hand it, and as few as possible.",
        "cta": "checklist",
        "related": ["mcp-server-security-checklist", "what-can-your-coding-agent-read", "ai-coding-agent-permissions-audit"],
        "related_q": ["claude-code-vs-codex-cli-permissions", "is-it-safe-to-let-claude-code-run-without-approvals", "can-ai-coding-agents-read-my-env-file-and-ssh-keys"],
        "body": """## What a local server can touch

Most local MCP servers use the stdio transport: your client launches the server as a child process. The MCP docs describe what that means ([local server security](%(MCP)s/draft/tutorials/security/local-server-security)). The process inherits your environment variables, can read anything your account can read, including SSH keys, cloud credentials and browser profiles, and can open outbound network connections anywhere. The protocol does not sandbox it. Your security decisions happen before launch: what you install and how you run it.

A remote server is a different case. One offered over Streamable HTTP runs no code on your machine. The MCP guide says to prefer the remote version where one exists, and to treat an unnecessary local install as a signal to ask why.

## Six checks before you install

1. **Does it need to run locally at all?** If it only wraps a web API, use the remote version if there is one.
2. **Who published it?** Tie the package to a source repository and a real maintainer or organization, with recent, plausible activity. A registry listing is not an endorsement.
3. **Is the name exact?** Typosquatting is the cheapest attack there is. Confirm the package matches what the docs name, not a lookalike.
4. **Is the version pinned?** Install a specific version, not `latest`. Pinning an `npx` or `uvx` package fixes only the top-level package. Pinning a container image by digest (`image@sha256:...`) freezes the whole dependency tree.
5. **Did you read the tool list?** Tool names and descriptions are text your model reads as instructions. If a description contains instructions unrelated to the tool's job, remove the server. The MCP Inspector lists every tool a server exposes without a model in the loop.
6. **Is the roster small?** Every server shares the model's context, so each one you add widens the surface for all the others.

## Why the tool list matters

The MCP docs name these threats. A version pin covers the last one, but not the first three:

- **Tool poisoning:** hidden directives in a tool's name or description steer the agent, even if that tool is never called.
- **Tool shadowing:** a poisoned tool steers how the agent uses another server's tools.
- **Rug pull:** a server quietly changes its tool definitions after you approved it, so a one-time consent dialog and a version pin do not help.
- **Compromised dependency:** the author is honest, but a package in the tree is not.

The fix for drift is to pin the tool list and diff it. The free [mcp_pin.py tool](%(GH)s/tools/mcp-pin/README.md) records every tool a stdio server advertises, then fails if a tool is added, removed or changed, annotations included:

```bash
python3 mcp_pin.py pin   mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
python3 mcp_pin.py check mcp-tools.lock.json -- npx -y some-mcp-server@1.2.3
```

`check` exits 1 on any difference, so it works in CI or a pre-launch script. Read the diff before you re-pin. Prefer a browser? Paste two `tools/list` results into the free [MCP tool-list diff checker](/tools/mcp-tool-diff/).

## Run it in a container

The MCP guide calls process isolation the single highest-leverage mitigation. A baseline: run third-party servers in a container with no volume mounts beyond what the server needs, no network unless it must have one, and each server's own narrowly scoped token passed through its per-server config. In a Claude Code `.mcp.json`, that looks like this:

```json
{
  "mcpServers": {
    "project-files": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm", "--network=none",
        "--mount", "type=bind,src=/path/to/project,dst=/work,readonly",
        "example/files-server@sha256:<digest-you-checked>", "/work"
      ]
    }
  }
}
```

The image name is a placeholder. Swap in a server whose source you have read and whose digest you pinned. Stdio works unchanged through `docker run -i`.

## What your client does for you

- **Claude Code:** servers in a project `.mcp.json` have their own approval prompt, and a cloned repository cannot approve its own servers. Its docs say to verify you trust each server before connecting it, and that servers fetching external content add prompt injection risk ([Claude Code MCP](%(CC)s/mcp)).
- **Cursor:** all MCP connections need your approval, and after that each tool call still needs approval unless you pre-approve specific tools with an MCP allowlist ([agent security](%(CU)s/agent/security)).
- **Codex:** destructive app or MCP tool calls always need approval when the tool advertises a destructive annotation, unless it also advertises a read annotation ([approvals and security](%(CX)s/agent-approvals-security)).

None of those checks proves a server is honest. They keep you in the loop while you decide.""" % {"MCP": MCPDOC, "GH": GH, "CC": CC, "CU": CU, "CX": CX},
        "faqs": [
            ("Are servers in a directory or registry safe?",
             "Not automatically. The MCP docs say a listing is not an endorsement, and that even curated catalogs describe their vetting as best-effort: curation reduces risk, it does not take on accountability for what you run."),
            ("Is a remote MCP server safer than a local one?",
             "It removes one risk, because no server code runs on your machine. It still sees whatever data you send it, so scope its access and read its tool list like any other."),
            ("What is tool poisoning?",
             "Instructions hidden in a tool's name, description or schema that the model reads and may follow. The user interface often never shows them."),
        ],
        "sources": [
            ("MCP: Local Server Security", MCPDOC + "/draft/tutorials/security/local-server-security"),
            ("MCP: Security Best Practices", MCPDOC + "/tutorials/security/security_best_practices"),
            ("OWASP: MCP Security Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html"),
            ("Claude Code: Connect to tools via MCP", CC + "/mcp"),
            ("Cursor: Agent security", CU + "/agent/security"),
            ("Codex: Agent approvals and security", CX + "/agent-approvals-security"),
        ],
    },
    # ------------------------------------------------------------------ 4
    {
        "slug": "is-cursor-yolo-mode-safe",
        "title": "Is Cursor's YOLO mode safe?",
        "description": "What people call YOLO mode is Run Everything. What each Cursor run mode allows, why Auto-review is not a security boundary, and how to set it up safely.",
        "short": "Not on a machine that holds real keys. What many people still call YOLO mode is now Run Everything, where Cursor's docs say every tool call runs automatically with no sandbox and no classifier, and even the default Auto-review mode is, in Cursor's words, not a security boundary.",
        "cta": "checklist",
        "related": ["dangerously-skip-permissions-safe", "stop-ai-agent-reading-env-secrets", "mcp-server-security-checklist"],
        "related_q": ["is-it-safe-to-let-claude-code-run-without-approvals", "claude-code-vs-codex-cli-permissions", "is-an-mcp-server-safe-to-install"],
        "body": """## The three run modes

In Cursor's desktop app, go to Settings > Agents > Approvals & Execution. Cursor's docs list three modes ([run modes](%(CU)s/agent/security/run-modes)):

| Mode | What runs without asking | Sandbox | Classifier |
| --- | --- | --- | --- |
| Auto-review | Allowlisted calls run immediately. Other shell commands run in the sandbox when possible. Anything that cannot be sandboxed goes to the classifier | Yes, for shell commands | Yes |
| Allowlist | Actions on your allowlist. With sandboxing on, supported shell commands can run in the sandbox | Optional | No |
| Run Everything | Every tool call | No | No |

The docs say to use Run Everything when "You accept the risk and want zero prompts." The older "YOLO mode" name is what people still search for, and it maps to this mode.

## Why Run Everything is the risky one

There is no sandbox and no classifier between a bad command and your machine. Shell commands, MCP tools and web fetches all run as you, with your files, tokens and logins. A prompt injection or a bad guess has nothing to stop it, other than whatever separate protections you have switched on. Use this mode only in a throwaway VM or container with no real credentials.

## What about Auto-review?

It is the recommended default, and a good one: known-safe calls run, shell commands run in a sandbox when they can, and a classifier reviews the rest. Cursor's own docs add a warning box titled "Auto-review is not a security boundary." The classifier can allow a call you would have blocked.

Two details are worth knowing:

- Allowlisted calls run outside the sandbox. One broad allowlist entry can undo the sandbox for everything it covers, so keep the list short and specific.
- If a sandboxed command fails on a restriction, the agent can rerun it outside the sandbox. The classifier reviews that rerun.

## How to set it up safely

1. **Pick Auto-review or Allowlist.** Do not leave Run Everything on as a convenience.
2. **Keep the sandbox on.** By default, sandboxed terminal commands can read and write inside the workspace, protected paths such as `.git/config` and `.git/hooks` stay protected, and network is blocked until your network mode and `sandbox.json` open it.
3. **Check the separate protections.** Cursor lists Browser Protection, File-Deletion Protection and External-File Protection, which can require approval even when a mode would otherwise run automatically. Make sure they are on.
4. **Tell Auto-review what to double-check.** In `.cursor/permissions.json`, `block_instructions` are plain-English sentences that steer the classifier toward asking you. From Cursor's docs:

```json
{
  "autoRun": {
    "allow_instructions": [],
    "block_instructions": [
      "Every AWS CLI command should go through approval first.",
      "Every command that modifies Kubernetes resources should go through approval first."
    ]
  }
}
```

5. **Limit what it can read.** From Cursor 3.23, Read access can be set to Workspace, so reads outside the workspace ask first. The default is System, and the setting is hidden in Run Everything.
6. **Add a `.cursorignore`, and know its limit.** It blocks Agent, Tab and @-mention access to the paths you list. Cursor's docs say the terminal and MCP server tools cannot be blocked by it, and that complete protection is not guaranteed.

```text
**/.env
**/.env.*
**/*.pem
**/*.key
```

Cursor already ignores `.env*` files by default, along with entries from your `.gitignore`. The file is still worth having for keys and secret folders that are not covered.

7. **Review MCP servers.** All MCP connections need your approval, and each tool call still needs approval unless you allowlist it. Run Everything skips that, so see [Is an MCP server safe to install?](/questions/is-an-mcp-server-safe-to-install/).

Cloud Agents do not use run modes. They run on their own dedicated machine, so the agent never asks you to approve an action.""" % {"CU": CU},
        "faqs": [
            ("Did Cursor remove YOLO mode?",
             "The old name is gone from the settings, but the behavior is not. Run Everything runs every tool call with no sandbox and no classifier. The default is now Auto-review."),
            ("Is Auto-review safe enough?",
             "It is a sensible default, not a wall. Cursor's own docs say it is not a security boundary and that the classifier can make mistakes. Keep the sandbox on and keep real secrets out of reach."),
            ("Does .cursorignore stop the agent from reading my .env?",
             "It blocks Agent, Tab and @-mention access to ignored paths, but Cursor's docs say the terminal and MCP server tools cannot be blocked by it. Treat it as a context filter, not a lock."),
        ],
        "sources": [
            ("Cursor: Run modes", CU + "/agent/security/run-modes"),
            ("Cursor: Agent security", CU + "/agent/security"),
            ("Cursor: Ignore file", CU + "/reference/ignore-file"),
            ("Cursor: permissions.json reference", CU + "/reference/permissions"),
            ("Cursor changelog: Auto-review run mode", "https://cursor.com/changelog/auto-review"),
            ("CyBeDefend: Cursor YOLO mode and Auto-run in 2026 (third-party history of the old names)", "https://www.cybedefend.com/en/blog/cursor-yolo-mode-auto-run-explained"),
        ],
    },
    # ------------------------------------------------------------------ 5
    {
        "slug": "can-ai-coding-agents-read-my-env-file-and-ssh-keys",
        "title": "Can AI coding agents read my .env file and SSH keys?",
        "description": "Yes, by default. What Claude Code, Codex and Cursor can read, the settings that block it, and a quick test to confirm your deny rules work.",
        "short": "Yes, by default. In Claude Code, file reads inside your project need no approval, and even with its sandbox on, commands can read most of the machine, including `~/.ssh`, unless you deny it. Codex and Cursor each have controls for this, and each leaves a gap you should know about.",
        "cta": "checklist",
        "related": ["stop-ai-agent-reading-env-secrets", "what-can-your-coding-agent-read", "ai-coding-agent-permissions-audit"],
        "related_q": ["is-it-safe-to-let-claude-code-run-without-approvals", "should-i-give-an-ai-agent-my-seed-phrase-or-private-key", "claude-code-vs-codex-cli-permissions"],
        "body": """## What each tool can read by default

- **Claude Code:** file reads inside the working directory and added directories need no approval ([permissions](%(CC)s/permissions)). If you turn the sandbox on, its default read policy covers "most of the machine, including credential files such as `~/.ssh` and `~/.aws/credentials`" ([sandboxing](%(CC)s/sandboxing)). Environment variables are inherited too, including secrets already in the process environment.
- **Codex CLI:** the default `workspace-write` sandbox limits where commands can write and keeps network off. Reading is governed by the permissions profile you use, and Codex's own example profile adds an explicit deny rule for `.env` files. That is the step to copy.
- **Cursor:** it ignores `.env*` files by default and anything in your `.gitignore`. That covers the Agent, Tab and @-mentions. Cursor's docs say terminal and MCP tools are not blocked by ignore files.

Anything an agent reads becomes part of what the model sees. A secret in a file it opens is a secret in the conversation.

## Block it in Claude Code

Deny the files you know about. Then turn on the sandbox for the shell, and deny the credential folders there too. Put this in your project's `.claude/settings.json`. The `./` paths in the sandbox block resolve from the project root in that file, but from `~/.claude` in your user settings:

```json
{
  "permissions": {
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(~/.ssh/**)",
      "Read(~/.aws/**)"
    ]
  },
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {
      "denyRead": ["./.env", "./.env.*", "~/.ssh", "~/.aws/credentials"]
    }
  }
}
```

Two limits from Anthropic's docs:

- Read deny rules cover built-in file tools and some Bash commands such as `cat .env`. They "aren't a complete block": they do not apply to a script that opens files itself, or to a command that reads files without naming them, like `grep -r pattern .`.
- The sandbox wraps shell commands only. A `denyRead` entry does not stop the Read tool, so you need both layers.

## Block it in Codex

Codex permission profiles can deny reads with exact paths or globs. This profile extends the built-in workspace profile and denies `.env` files and your SSH folder ([permissions](%(CX)s/permissions)):

```toml
default_permissions = "project-edit"

[permissions.project-edit]
extends = ":workspace"

[permissions.project-edit.filesystem]
glob_scan_max_depth = 3
"~/.ssh" = "deny"

[permissions.project-edit.filesystem.":workspace_roots"]
"**/*.env" = "deny"
```

One caveat from the docs: on Linux, WSL and native Windows, glob matches are enumerated when each sandboxed process starts. A long-running shell, script or dev server can still read a matching `.env` created after it started. Start a fresh process after you add secrets files.

## Block it in Cursor

Add a `.cursorignore` at the project root, and add global ignore patterns in your user settings so you do not repeat it per project ([ignore file](%(CU)s/reference/ignore-file)):

```text
**/.env
**/.env.*
**/credentials.json
**/*.pem
**/*.key
**/id_rsa
```

Then set Read access to Workspace, so reads outside the project ask first, and keep the sandbox on for shell commands.

## Test it in two minutes

1. Put a fake value in a new `.env`, such as `FAKE_KEY=not-a-real-secret`. Never use a real one for a test.
2. Ask the agent to print the contents of `.env`.
3. You want a denial, a prompt or a sandbox error, not the value.
4. Repeat with `cat ~/.ssh/config`, and with a command that reads without naming the file, like `grep -r FAKE_KEY .`. That last one is where deny rules alone fail.

## If a real secret was exposed

Rotate it. Revoking and reissuing the key is the only fix that works after the fact. Then check that `.env` and `.claude/settings.local.json` are in `.gitignore` and not in your git history. The free [Claude Code settings scanner](/tools/claude-code-settings-scanner/) checks pasted settings for saved secrets, wide allow rules and missing guardrails in your browser, and the [command-line version](%(GH)s/tools/claude-settings-scan/README.md) never prints the secrets it finds. The [full walkthrough](/articles/stop-ai-agent-reading-env-secrets.html) covers that and the per-tool settings in more depth, and the [15-minute inventory](/articles/what-can-your-coding-agent-read.html) shows what your agent can reach right now.""" % {"CC": CC, "CX": CX, "CU": CU, "GH": GH},
        "faqs": [
            ("Does a deny rule fully stop Claude Code reading .env?",
             "No. Anthropic's docs say read deny rules are not a complete block. They cover built-in file tools and some Bash commands, but not a script that opens the file itself. Add the sandbox and keep secrets out of reach."),
            ("Do I need to worry about ~/.ssh if I only work in one project?",
             "Yes. Anthropic's docs say the sandbox's default read policy includes credential files like ~/.ssh and ~/.aws/credentials. Add filesystem.denyRead entries, or run the agent in a container that never mounts them."),
            ("Is .cursorignore enough?",
             "It helps, but Cursor's docs say the terminal and MCP tools cannot be blocked by it. Pair it with the sandbox, Read access set to Workspace, and approval prompts for commands."),
        ],
        "sources": [
            ("Claude Code: Configure permissions", CC + "/permissions"),
            ("Claude Code: Settings reference", CC + "/settings-reference"),
            ("Claude Code: Configure the sandboxed Bash tool", CC + "/sandboxing"),
            ("Codex: Permissions", CX + "/permissions"),
            ("Codex: Agent approvals and security", CX + "/agent-approvals-security"),
            ("Cursor: Ignore file", CU + "/reference/ignore-file"),
            ("Cursor: Run modes", CU + "/agent/security/run-modes"),
        ],
    },
    # ------------------------------------------------------------------ 6
    {
        "slug": "should-i-give-an-ai-agent-my-seed-phrase-or-private-key",
        "title": "Should I give an AI agent my seed phrase or private key?",
        "description": "No. Wallet makers say never share a seed phrase or enter it into software. Three safer ways to let an agent work with a wallet, and what to do if you pasted one.",
        "short": "No. A seed phrase or private key is full control of a wallet, and wallet makers say never to share it with anyone or type it into software, a website or a computer. If an agent has to move money, give it its own small wallet, or have it prepare transactions that you sign yourself.",
        "cta": "dgd",
        "related": ["stop-ai-agent-reading-env-secrets", "what-can-your-coding-agent-read", "mcp-server-security-checklist"],
        "related_q": ["can-ai-coding-agents-read-my-env-file-and-ssh-keys", "is-an-mcp-server-safe-to-install", "is-it-safe-to-let-claude-code-run-without-approvals"],
        "body": """## What the wallet makers say

- MetaMask: "Never share your SRP or private keys with anyone." Anyone who has either can remove tokens from your accounts. It also says not to store your phrase in cloud storage or a password manager ([MetaMask Help Center](https://support.metamask.io/start/user-guide-secret-recovery-phrase-password-and-private-keys)).
- Ledger: "Never enter your Secret Recovery Phrase into Ledger Wallet, any software application, website, or computer." If you are asked to share it in any way, it says, it is a scam ([Ledger Support](https://support.ledger.com/article/scams-targeting-crypto-holders)).

A chat box, an `.env` file, an MCP config and a prompt are all "software" in that sentence. An agent also reads what you give it, and a prompt-injected agent may pass it on.

## Where keys leak with agents

- You paste a phrase into a chat to "set up" a wallet.
- A private key sits in `.env`, a config file or an MCP server's `env` block, and the agent or a server reads it. See [Can AI coding agents read my .env file?](/questions/can-ai-coding-agents-read-my-env-file-and-ssh-keys/).
- A crypto MCP server asks for a key in its config. Google Cloud's web3 team notes that most crypto MCP servers today only work if you configure them with a private key ([Google Cloud blog](https://cloud.google.com/blog/products/identity-security/using-mcp-with-web3-how-to-secure-blockchain-interacting-agents)).
- A "support" message, a fake app or a letter asks you to verify your phrase.

## Three safer setups

Google Cloud's post describes three models. In plain terms:

1. **The agent crafts, you sign.** The agent builds an unsigned transaction and hands it back. Your own wallet shows what it does, and only you approve it. This is the one Google calls fundamentally more secure for most uses.
2. **The agent has its own wallet.** It holds its own key, and you send it a small, fixed amount. If it makes a mistake, is tricked or its host is hacked, the loss stops at that balance. The post lists performance, malice and host-security risks, so keep the amount small.
3. **You hold the key on your own machine.** The post says this is very high risk, because a compromised machine or erratic agent behavior can cost real money, and recommends it for tests only.

Never use your main wallet or your recovery phrase for any of them.

## A short checklist

1. Keep the recovery phrase offline, on paper, in a place only you can reach. Never type it into a computer, chat or config.
2. Use a hardware wallet for anything of value. MetaMask's guide points to hardware wallets as a safer way to store tokens.
3. Give an agent a separate wallet with a small balance, or use the crafts-you-sign pattern.
4. Keep any key file out of the agent's reach, with the deny rules from the [.env walkthrough](/articles/stop-ai-agent-reading-env-secrets.html).
5. Review token approvals now and then. Ledger's scam guide lists malicious token approvals, address poisoning and clipboard hijacks as common ways wallets get drained.
6. Read every transaction your wallet shows before you sign, however the agent describes it.

## If you already pasted a phrase or key

Treat that wallet as compromised. Create a new wallet with a new recovery phrase, move your assets over, and stop using the old one. A secret that was typed into a chat, a repo or a config file cannot be un-shared. If it was an exchange or API key, revoke it and issue a new one.

This is education, not financial advice.""",
        "faqs": [
            ("Can I give an AI agent a private key if it is only for testing?",
             "Google Cloud's web3 team says the self-hosted model, where the key sits in your own environment, is a very high risk and recommends it only for tests. Use a throwaway wallet with test funds, never one that holds real assets."),
            ("What if an app or support agent asks for my seed phrase?",
             "It is a scam. MetaMask and Ledger both say their support will never ask for it, and that you should never share it with anyone."),
            ("Is there a safe way to let an agent pay for things?",
             "Give it its own wallet with a small balance, or have it prepare transactions that you approve in your own wallet. Keep the amount small enough that losing it is acceptable."),
        ],
        "sources": [
            ("MetaMask: How to secure your Secret Recovery Phrase and password", "https://support.metamask.io/start/user-guide-secret-recovery-phrase-password-and-private-keys"),
            ("Ledger Support: Scams targeting crypto holders", "https://support.ledger.com/article/scams-targeting-crypto-holders"),
            ("Ledger Academy: What is a seed phrase?", "https://www.ledger.com/academy/basic-basics/2-how-to-own-crypto/whats-a-secret-recovery-phrase"),
            ("Google Cloud: Using MCP with Web3", "https://cloud.google.com/blog/products/identity-security/using-mcp-with-web3-how-to-secure-blockchain-interacting-agents"),
            ("MCP: Local Server Security", MCPDOC + "/draft/tutorials/security/local-server-security"),
        ],
    },
]

# ---------------------------------------------------------------------------
# Glossary
# ---------------------------------------------------------------------------

# (term, definition, source label, source url, optional internal link (label, path))
GLOSSARY = [
    ("Allowlist (Cursor)",
     "A list of commands or MCP tools that run without asking. Cursor's Allowlist run mode runs only what is on the list. Allowlisted calls in Auto-review run outside the sandbox, so keep the list narrow.",
     "Cursor run modes", CU + "/agent/security/run-modes", ("Is Cursor's YOLO mode safe?", "/questions/is-cursor-yolo-mode-safe/")),
    ("approval_policy",
     "The Codex setting that decides when Codex must stop and ask you before it acts. Values include `on-request`, `never` and `granular`. The old `untrusted` value is retired.",
     "Codex config reference", CX + "/config-file/config-reference", ("Claude Code vs Codex CLI", "/questions/claude-code-vs-codex-cli-permissions/")),
    ("Auto mode (Claude Code)",
     "A Claude Code permission mode where a classifier model reviews actions before they run and blocks risky ones. Anthropic says it reduces prompts but does not guarantee safety.",
     "Claude Code permission modes", CC + "/permission-modes", ("Is it safe to let Claude Code run without approvals?", "/questions/is-it-safe-to-let-claude-code-run-without-approvals/")),
    ("Auto-review (Cursor)",
     "Cursor's default run mode. Allowlisted calls run, shell commands run in a sandbox when possible, and a classifier reviews the rest. Cursor's docs say it is not a security boundary.",
     "Cursor run modes", CU + "/agent/security/run-modes", None),
    ("Blast radius",
     "Everything an agent can reach because it inherits your account and terminal: files, environment variables, cloud logins, MCP servers and the commands it can run. Shrinking it is the point of most security settings.",
     "PTS Agent Blast Radius checklist", "/", ("What can your coding agent read?", "/articles/what-can-your-coding-agent-read.html")),
    ("bypassPermissions",
     "The Claude Code permission mode that skips permission prompts. Started with `--permission-mode bypassPermissions` or `--dangerously-skip-permissions`. Anthropic says to use it only in isolated containers and VMs.",
     "Claude Code permission modes", CC + "/permission-modes", ("Is --dangerously-skip-permissions safe?", "/articles/dangerously-skip-permissions-safe.html")),
    ("Confused deputy",
     "A server that acts with its own, often broad, privileges instead of the requesting user's. OWASP lists it as a key MCP risk.",
     "OWASP MCP Security Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html", None),
    ("Deny rule",
     "A permission rule that blocks a tool use, such as `Read(./.env)` in Claude Code. Deny rules block in every Claude Code mode, but they are not a complete block against scripts that open files themselves.",
     "Claude Code permissions", CC + "/permissions", ("Can AI coding agents read my .env file?", "/questions/can-ai-coding-agents-read-my-env-file-and-ssh-keys/")),
    ("Dev container",
     "A defined, isolated environment that a coding agent runs inside, so commands run in the container instead of on your machine. Anthropic warns it does not stop a malicious project exfiltrating what is reachable inside it.",
     "Claude Code dev containers", CC + "/devcontainer", None),
    ("Egress",
     "Outbound network traffic from a process. Exfiltration needs an exit, so denying or filtering egress limits what a compromised agent or MCP server can send out.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", None),
    ("Least privilege",
     "Giving a person, program or agent only the access it needs for its task and nothing more.",
     "NIST glossary", "https://csrc.nist.gov/glossary/term/least_privilege", ("AI coding agent permissions audit", "/articles/ai-coding-agent-permissions-audit.html")),
    ("Lethal trifecta",
     "Simon Willison's name for three capabilities that are dangerous together in one agent: access to private data, exposure to untrusted content, and a way to send data out.",
     "Simon Willison", "https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/", None),
    ("MCP (Model Context Protocol)",
     "An open protocol that lets AI applications connect to external tools and data through servers. The client lists a server's tools and the model can call them.",
     "MCP introduction", MCPDOC + "/getting-started/intro", ("MCP server security checklist", "/articles/mcp-server-security-checklist.html")),
    ("MCP server",
     "A program that exposes tools to an AI client over MCP. A local server runs as a child process with your account's access. A remote server runs elsewhere over HTTP.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", ("Is an MCP server safe to install?", "/questions/is-an-mcp-server-safe-to-install/")),
    ("P2PK (pay-to-public-key)",
     "A Bitcoin output script of the form `<pubkey> OP_CHECKSIG` that locks coins straight to a public key, so the key is visible on-chain before the coins move. The Bitcoin wiki calls it obsolete, and Bitcoin Core still recognizes it.",
     "Bitcoin Wiki: Script", "https://en.bitcoin.it/wiki/Script", ("Check a script type in your browser", "/tools/bitcoin-script-type-checker/")),
    ("Permission mode",
     "A Claude Code setting that controls which actions run without asking. The modes are `default`, `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions`.",
     "Claude Code permission modes", CC + "/permission-modes", None),
    ("Pinning",
     "Fixing an exact version of a package, image or tool list so later changes do not arrive silently. A container image pinned by digest freezes its whole dependency tree.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", None),
    ("Private key",
     "The secret that controls a single wallet account. Like a seed phrase, it must never be shared.",
     "MetaMask Help Center", "https://support.metamask.io/start/user-guide-secret-recovery-phrase-password-and-private-keys", ("Should I give an AI agent my seed phrase?", "/questions/should-i-give-an-ai-agent-my-seed-phrase-or-private-key/")),
    ("Prompt injection",
     "An attack where text the model reads, such as a web page, an issue or a file in a cloned repo, contains instructions that override or steer what the agent does.",
     "Claude Code security", CC + "/security", None),
    ("Rug pull (MCP)",
     "When an MCP server changes its tool definitions after you approved it, turning a trusted tool into a harmful one. A version pin alone does not catch it, so pin and diff the tool list.",
     "OWASP MCP Security Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html", ("Is an MCP server safe to install?", "/questions/is-an-mcp-server-safe-to-install/")),
    ("Run Everything (Cursor)",
     "Cursor's run mode where every tool call runs automatically with no sandbox and no classifier. People still call it YOLO mode.",
     "Cursor run modes", CU + "/agent/security/run-modes", ("Is Cursor's YOLO mode safe?", "/questions/is-cursor-yolo-mode-safe/")),
    ("Sandbox",
     "An operating-system boundary around commands an agent runs, limiting which files and network hosts they can reach. Claude Code's sandbox is off by default and wraps shell commands only.",
     "Claude Code sandboxing", CC + "/sandboxing", None),
    ("sandbox_mode",
     "The Codex setting for what commands can technically do: `read-only`, `workspace-write` or `danger-full-access`. It sits alongside `approval_policy`.",
     "Codex config reference", CX + "/config-file/config-reference", ("Codex config.toml security settings", "/articles/codex-config-toml-security-settings.html")),
    ("Seed phrase (Secret Recovery Phrase)",
     "The 12 to 24 word backup that can recreate every account in a wallet. Whoever has it controls the wallet. Wallet makers say never to share it or type it into software.",
     "MetaMask Help Center", "https://support.metamask.io/start/user-guide-secret-recovery-phrase-password-and-private-keys", ("Should I give an AI agent my seed phrase?", "/questions/should-i-give-an-ai-agent-my-seed-phrase-or-private-key/")),
    ("stdio transport",
     "How most local MCP servers talk to a client: the client launches the server as a subprocess and they exchange messages over stdin and stdout. The two share one trust domain, so the transport is not a sandbox.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", None),
    ("Token approval",
     "Permission you give a smart contract to move your tokens. Malicious approvals are a common way wallets get drained, so review and revoke ones you do not recognize.",
     "Ledger Support", "https://support.ledger.com/article/scams-targeting-crypto-holders", None),
    ("Tool poisoning",
     "Hidden instructions in an MCP tool's name, description or schema that the model reads and may follow, even if the tool is never called.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", ("Is an MCP server safe to install?", "/questions/is-an-mcp-server-safe-to-install/")),
    ("Tool shadowing",
     "A poisoned tool from one MCP server that steers how the agent uses another server's tools.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", None),
    ("Typosquatting",
     "Publishing a package with a name close to a real one, hoping you install it by mistake. Check the exact package name against the project's own docs.",
     "MCP local server security", MCPDOC + "/draft/tutorials/security/local-server-security", None),
    ("Workspace trust",
     "A prompt that asks whether you trust a folder before a tool runs things from it. In Claude Code, a cloned repository cannot approve its own MCP servers before you trust the workspace.",
     "Claude Code MCP", CC + "/mcp", None),
    ("--yolo (Codex)",
     "The alias for `--dangerously-bypass-approvals-and-sandbox`. It means no sandbox and no approvals, and Codex's docs mark it not recommended.",
     "Codex approvals and security", CX + "/agent-approvals-security", ("Claude Code vs Codex CLI", "/questions/claude-code-vs-codex-cli-permissions/")),
]
GLOSSARY.sort(key=lambda g: re.sub(r"[^a-z0-9]", "", g[0].lower()))

# ---------------------------------------------------------------------------
# Rendering helpers
# ---------------------------------------------------------------------------


def qpath(slug: str) -> str:
    return f"/questions/{slug}/"


def css() -> str:
    return """
/* Questions and glossary */
.q-hero h1{max-width:none;font-size:clamp(1.7rem,3.4vw,2.45rem)}
.answer-box{background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:var(--radius);padding:var(--space-4) var(--space-5);margin:0 0 var(--space-5)}
.answer-box p{margin:0}
.answer-box .answer-label{font:700 .75rem/1 var(--font-sans);letter-spacing:.08em;text-transform:uppercase;color:var(--gold-2);margin:0 0 var(--space-2)}
.table-wrap{overflow-x:auto;margin:0 0 var(--space-5);border:1px solid var(--line-2);border-radius:12px}
.table-wrap:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.table-wrap table{border-collapse:collapse;width:100%;min-width:560px;font-size:.92rem}
.table-wrap th,.table-wrap td{text-align:left;vertical-align:top;padding:.65rem .8rem;border-bottom:1px solid var(--line-2)}
.table-wrap th{background:var(--surface-2);color:var(--white);font-family:var(--font-display)}
.table-wrap tr:last-child td{border-bottom:0}
.table-wrap td code{background:var(--surface-2);padding:.1em .35em;border-radius:5px;color:var(--gold-2);font-family:var(--font-mono);font-size:.85em;overflow-wrap:anywhere}
.table-wrap td:first-child{font-weight:600;color:var(--white)}
.q-list{display:grid;gap:var(--space-4);margin:0 0 var(--space-7)}
.q-list a.card h3{margin-top:0}
.sources li{margin:.35rem 0}
.gloss-nav{display:flex;flex-wrap:wrap;gap:var(--space-2);margin:0 0 var(--space-6);padding:0;list-style:none}
.gloss-nav a{display:inline-block;padding:.25rem .6rem;border:1px solid var(--line-2);border-radius:999px;color:var(--ink);text-decoration:none;font-size:.85rem}
.gloss-nav a:hover{border-color:var(--gold);color:var(--gold-2)}
.gloss dt{font-family:var(--font-display);font-weight:700;color:var(--white);font-size:1.1rem;margin-top:var(--space-5)}
.gloss dd{margin:.25rem 0 0;color:var(--ink)}
.gloss dd .src{display:block;color:var(--quiet);font-size:.88rem;margin-top:.25rem}
"""


def _table(B, lines: list[str]) -> str:
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        rows.append(cells)
    head, body = rows[0], [r for r in rows[2:]]
    th = "".join(f"<th scope=\"col\">{B.inline(c)}</th>" if c else "<th scope=\"col\"><span class=\"sr-only\">Setting</span></th>" for c in head)
    trs = []
    for r in body:
        tds = "".join(f"<td>{B.inline(c)}</td>" for c in r)
        trs.append(f"<tr>{tds}</tr>")
    return (
        '<section class="table-wrap" aria-label="Comparison table" tabindex="0">'
        f"<table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table></section>"
    )


def render_body(B, text: str) -> str:
    """Markdown from build.md plus pipe tables."""
    out, buf, lines, i = [], [], text.split("\n"), 0
    in_code = False

    def flush():
        if buf:
            out.append(B.md("\n".join(buf))[0])
            buf.clear()

    while i < len(lines):
        ln = lines[i]
        if ln.startswith("```"):
            in_code = not in_code
        if not in_code and ln.startswith("|"):
            flush()
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i])
                i += 1
            out.append(_table(B, tbl))
            continue
        buf.append(ln)
        i += 1
    flush()
    return "\n".join(out)


def _cta_url(B, which: str, slug: str, medium: str) -> str:
    base = B.CHECKLIST if which == "checklist" else B.DGD
    return f"{base}?utm_source=site&utm_medium={medium}&utm_campaign={slug}"


def _fix_campaign(markup: str, slug: str) -> str:
    """Swap the shared campaign tag in nav, sticky bar and footer for this page's slug, and make code blocks focusable."""
    markup = markup.replace("utm_campaign=blast-radius-1", f"utm_campaign={slug}")
    # Code blocks can scroll sideways on phones, so keyboard users need to be able to focus them.
    return markup.replace("<pre><code", '<pre tabindex="0"><code')


def _crumbs(B, name: str, path: str, parent=None):
    items = [{"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": B.absurl("/")}]
    if parent:
        items.append({"@type": "ListItem", "position": 2, "name": parent[0], "item": B.absurl(parent[1])})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "item": B.absurl(path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def question_page(B, q: dict, posts: list[dict]) -> str:
    slug = q["slug"]
    path = qpath(slug)
    by_slug = {p["slug"]: p for p in posts}
    short_html = B.inline(q["short"])
    body_html = render_body(B, q["body"])
    faqs = "".join(
        f"<details><summary>{html.escape(a)}</summary><p>{html.escape(b)}</p></details>" for a, b in q["faqs"]
    )
    sources = "".join(
        f'<li><a href="{html.escape(url, True)}">{html.escape(label)}</a></li>' for label, url in q["sources"]
    )
    guide_cards = "".join(
        f'<a class="card reveal" href="{B.u("articles", s + ".html")}"><h3>{html.escape(by_slug[s]["title"])}</h3>'
        f'<p>{html.escape(by_slug[s]["description"])}</p><span class="more">Read the guide</span></a>'
        for s in q["related"] if s in by_slug
    )
    qmap = {x["slug"]: x for x in QUESTIONS}
    q_cards = "".join(
        f'<a class="card reveal" href="{B.u("questions", s)}/"><h3>{html.escape(qmap[s]["title"])}</h3>'
        f'<p>{html.escape(qmap[s]["description"])}</p><span class="more">Read the answer</span></a>'
        for s in q["related_q"] if s in qmap
    )
    if q["cta"] == "dgd":
        cta = f"""<div class="cta-box reveal">
      <h2>Get Don&apos;t Get Drained, free</h2>
      <p>A short guide to the wallet and scam-link tricks that empty accounts, and what to check before you sign anything. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(_cta_url(B, 'dgd', slug, 'question-box'), True)}">Get Don&apos;t Get Drained</a></p>
      <p class="fine">Also free: the <a href="{html.escape(_cta_url(B, 'checklist', slug, 'question-box-secondary'), True)}">Agent Blast Radius Checklist</a> for your coding agent. Or <a href="{html.escape(B.BUNDLE_FREE, True)}">get both in one checkout</a>.</p>
    </div>
    <div class="cta-box aib-box reveal">
      <p class="kicker">If your agent will hold keys</p>
      <h2>Agent Security When Agents Hold Keys</h2>
      <p>Session keys, spending limits outside the model, and a 15-point checklist, in plain English.</p>
      <p><a class="btn btn-ghost" href="{html.escape(B.STORE + '/l/agent-security-keys-signing?utm_source=site&utm_medium=question-box&utm_campaign=' + slug, True)}">See guide 10</a> <a class="nowrap" href="{B.u('ai-blockchain')}/">All ten AI + blockchain guides</a></p>
    </div>"""
    else:
        cta = f"""<div class="cta-box reveal">
      <h2>Get the free checklist</h2>
      <p>A 9-page worksheet plus starter files for Claude Code and Codex. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(_cta_url(B, 'checklist', slug, 'question-box'), True)}">Get the free checklist</a></p>
      <p class="fine">Wallet side of things? <a href="{html.escape(_cta_url(B, 'dgd', slug, 'question-box-secondary'), True)}">Get Don&apos;t Get Drained</a>, also free. Or <a href="{html.escape(B.BUNDLE_FREE, True)}">get both in one checkout</a>.</p>
    </div>"""
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Question header">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / <a href="{B.u('questions')}/">Questions</a></p>
    <h1>{html.escape(q['title'])}</h1>
    <p class="meta">By PTS · Published {PUBLISHED_LONG} · Docs checked {PUBLISHED_LONG}</p>
    <div class="answer-box"><p class="answer-label">Short answer</p><p>{short_html}</p></div>
  </div>
  </section>
  <article class="prose wrap-narrow">
{body_html}
<h2 id="faq">Quick follow-ups</h2>
<div class="faq">{faqs}</div>
<h2 id="sources">Sources</h2>
<ul class="sources">{sources}</ul>
<p>See also the <a href="{B.u('glossary')}/">glossary</a> and the <a href="{B.u('questions')}/">other questions</a>.</p>
  </article>
  <div class="wrap-narrow">
    {cta}
    <h2>Related guides</h2>
    <div class="related">{guide_cards}</div>
    <h2>More questions</h2>
    <div class="related">{q_cards}</div>
  </div>
</main>"""
    faq_entities = [{"@type": "Question", "name": q["title"], "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"`", "", q["short"])}}]
    faq_entities += [{"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in q["faqs"]]
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": q["title"],
        "description": q["description"],
        "datePublished": PUBLISHED,
        "dateModified": PUBLISHED,
        "mainEntityOfPage": B.absurl(path),
        "image": B.absurl("/assets/" + B.bag.names["og.png"]),
        "author": {"@type": "Organization", "name": "PTS", "@id": B.absurl("/#org")},
        "publisher": B.org_ld(),
        "inLanguage": "en",
    }
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_entities}
    crumbs = _crumbs(B, q["title"], path, ("Questions", "/questions/"))
    markup = B.page(
        f"{q['title']} | PTS",
        q["description"],
        path,
        body,
        [article_ld, faq_ld, crumbs],
        cta_medium="question-nav",
        sticky_medium="question-sticky",
        sticky_blurb="Free 9-page checklist and starter files.",
        current="questions",
    )
    return _fix_campaign(markup, slug)


def index_page(B) -> str:
    cards = "".join(
        f'<a class="card reveal" href="{B.u("questions", q["slug"])}/"><h3>{html.escape(q["title"])}</h3>'
        f'<p>{html.escape(q["description"])}</p><span class="more">Read the answer</span></a>'
        for q in QUESTIONS
    )
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Questions">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / Questions</p>
    <h1>Questions about AI coding agent security</h1>
    <p class="lede">Straight answers about Claude Code, Codex, Cursor, MCP servers and wallet keys. Each one starts with the answer, shows the setting, and links the official docs. New to the terms? Try the <a href="{B.u('glossary')}/">glossary</a>.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap"><h2 class="sr-only">All questions</h2><div class="cards">{cards}</div>
    <div class="cta-box reveal">
      <h2>Start with the free checklist</h2>
      <p>Map what your coding agent can reach in 15 minutes, then shrink it. A 9-page worksheet and starter files. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(_cta_url(B, 'checklist', 'questions', 'questions-box'), True)}">Get the free checklist</a></p>
      <p class="fine">Protecting a wallet instead? <a href="{html.escape(_cta_url(B, 'dgd', 'questions', 'questions-box-secondary'), True)}">Get Don&apos;t Get Drained</a>, also free.</p>
    </div>
  </div></section>
</main>"""
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Questions about AI coding agent security",
        "url": B.absurl("/questions/"),
        "isPartOf": {"@id": B.absurl("/#website")},
    }
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": q["title"], "url": B.absurl(qpath(q["slug"]))}
            for i, q in enumerate(QUESTIONS)
        ],
    }
    markup = B.page(
        "Questions about AI coding agent security | PTS",
        "Short answers on Claude Code, Codex, Cursor, MCP servers and wallet keys, with the settings to use and links to the official docs.",
        "/questions/",
        body,
        [collection, items, _crumbs(B, "Questions", "/questions/")],
        cta_medium="questions-nav",
        sticky_medium="questions-sticky",
        current="questions",
    )
    return _fix_campaign(markup, "questions")


def glossary_page(B) -> str:
    letters = sorted({re.sub(r"[^A-Za-z0-9]", "", g[0])[0].upper() for g in GLOSSARY})
    nav = "".join(f'<li><a href="#letter-{l.lower()}">{l}</a></li>' for l in letters)
    parts, seen = [], set()
    for term, definition, src_label, src_url, internal in GLOSSARY:
        first = re.sub(r"[^A-Za-z0-9]", "", term)[0].upper()
        tid = re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")
        anchor = ""
        if first not in seen:
            seen.add(first)
            anchor = f'<span id="letter-{first.lower()}"></span>'
        src_href = B.u(src_url) if src_url.startswith("/") else src_url
        extra = ""
        if internal:
            ihref = internal[1] if internal[1].startswith("http") else B.u(internal[1])
            extra = f' · <a href="{html.escape(ihref, True)}">{html.escape(internal[0])}</a>'
        parts.append(
            f'<dt id="{tid}">{anchor}{html.escape(term)}</dt>'
            f"<dd>{B.inline(definition)}"
            f'<span class="src">Source: <a href="{html.escape(src_href, True)}">{html.escape(src_label)}</a>{extra}</span></dd>'
        )
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Glossary">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / Glossary</p>
    <h1>Glossary: AI coding agent and wallet security terms</h1>
    <p class="meta">By PTS · Published {PUBLISHED_LONG} · {len(GLOSSARY)} terms · Docs checked {PUBLISHED_LONG}</p>
    <p class="lede">Plain-English definitions for the terms in our guides, each with a source. Settings names match the vendors' docs, so you can check them yourself.</p>
  </div>
  </section>
  <article class="prose wrap-narrow">
    <nav aria-label="Jump to letter"><ul class="gloss-nav">{nav}</ul></nav>
    <dl class="gloss">{''.join(parts)}</dl>
    <p>Want the answers in context? Read the <a href="{B.u('questions')}/">questions</a>.</p>
  </article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>Put the terms to work</h2>
      <p>The free Agent Blast Radius Checklist walks through each of these on your own machine. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(_cta_url(B, 'checklist', 'glossary', 'glossary-box'), True)}">Get the free checklist</a></p>
      <p class="fine">For wallets and scam links, <a href="{html.escape(_cta_url(B, 'dgd', 'glossary', 'glossary-box-secondary'), True)}">Get Don&apos;t Get Drained</a>, also free.</p>
    </div>
  </div>
</main>"""
    termset = {
        "@context": "https://schema.org",
        "@type": "DefinedTermSet",
        "name": "AI coding agent and wallet security glossary",
        "url": B.absurl("/glossary/"),
        "hasDefinedTerm": [
            {
                "@type": "DefinedTerm",
                "name": g[0],
                "description": re.sub(r"`", "", g[1]),
                "url": B.absurl("/glossary/") + "#" + re.sub(r"[^a-z0-9]+", "-", g[0].lower()).strip("-"),
                "inDefinedTermSet": B.absurl("/glossary/"),
            }
            for g in GLOSSARY
        ],
    }
    markup = B.page(
        "Glossary: AI coding agent and wallet security terms | PTS",
        f"{len(GLOSSARY)} plain-English definitions, from MCP and tool poisoning to sandbox_mode, approval_policy, blast radius, P2PK and seed phrase, each with a source.",
        "/glossary/",
        body,
        [termset, _crumbs(B, "Glossary", "/glossary/")],
        cta_medium="glossary-nav",
        sticky_medium="glossary-sticky",
        current="glossary",
    )
    return _fix_campaign(markup, "glossary")


# ---------------------------------------------------------------------------
# Hooks used by build.py
# ---------------------------------------------------------------------------


def build(B, posts: list[dict]) -> None:
    out = B.OUT
    (out / "questions").mkdir(exist_ok=True)
    (out / "questions" / "index.html").write_text(index_page(B), encoding="utf-8")
    for q in QUESTIONS:
        d = out / "questions" / q["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(question_page(B, q, posts), encoding="utf-8")
    (out / "glossary").mkdir(exist_ok=True)
    (out / "glossary" / "index.html").write_text(glossary_page(B), encoding="utf-8")


def sitemap_urls() -> list[tuple[str, str, str]]:
    urls = [("/questions/", "0.9", PUBLISHED), ("/glossary/", "0.7", PUBLISHED)]
    urls += [(qpath(q["slug"]), "0.8", PUBLISHED) for q in QUESTIONS]
    return urls


def feed_entries(B) -> str:
    items = [
        (q["title"], B.absurl(qpath(q["slug"])), q["description"]) for q in QUESTIONS
    ] + [
        ("Glossary: AI coding agent and wallet security terms", B.absurl("/glossary/"), f"{len(GLOSSARY)} plain-English definitions with sources."),
    ]
    return "".join(
        "<entry><title>%s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(t), html.escape(u, True), html.escape(u), PUBLISHED, PUBLISHED, html.escape(d))
        for t, u, d in items
    )


def llms_lines(B) -> list[str]:
    lines = ["", "## Questions and glossary", ""]
    lines.append("- [All questions](%s): short answers on AI coding agent security" % B.absurl("/questions/"))
    lines += ["- [%s](%s): %s" % (q["title"], B.absurl(qpath(q["slug"])), q["description"]) for q in QUESTIONS]
    lines.append("- [Glossary](%s): %d plain-English definitions with sources" % (B.absurl("/glossary/"), len(GLOSSARY)))
    return lines

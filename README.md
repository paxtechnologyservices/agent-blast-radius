# Agent blast radius starter files

[![Listed on mcpservers.org](https://mcpservers.org/badge.svg)](https://mcpservers.org/servers/github-com-paxtechnologyservices-agent-blast-radius-tree-main-mcp-server)

Small, safe-by-default starter files for people using Claude Code or Codex, from PTS (IT consulting and security since 2017, @paxtechservices).

Your coding agent can do whatever your user account can do, from the folder you start it in. These files help you decide, on purpose, what it can touch.

## What is here

- `inventory.sh`: prints names and identities only (no secret values) so you can see what your agent could reach. Read it before you run it.
- `templates/claude-settings.json`: a starter `.claude/settings.json` for a project. Denies reads of common key files and some destructive commands, asks before risky ones, turns the sandbox on, and disables bypass-permissions mode.
- `templates/codex-config.toml`: a starter `~/.codex/config.toml` with a workspace-write sandbox, approval on request and network off.
- `templates/gitignore-agent-block.txt`: lines to add to `.gitignore` so local agent settings and env files do not get committed.

## How to use it

1. Run `./inventory.sh` in the folder where you start your agent. Write down every account and role it shows.
2. Add the `.gitignore` block today.
3. Copy the settings template for your tool and edit it for your project.
4. Test on a non-production project first. Rerun monthly, and whenever you add an agent, an MCP server or a cloud account.

A deny list is a seatbelt, not a wall. The sandbox is what stops a process reaching outside its box, so use both. Skip-all-prompts modes belong only in a throwaway container or VM that holds no production credentials.

## Sources and limits

- Setting names were checked against Anthropic and OpenAI docs on Nov 27, 2026. Tools change fast, so check your version: [Claude Code permissions](https://code.claude.com/docs/en/permissions), [sandboxing](https://code.claude.com/docs/en/sandboxing), [Codex config](https://developers.openai.com/codex/config-basic).
- Why this matters: Apiiro found 100,000+ Claude Code `settings.local.json` files in public repos, about 1,100 holding secrets ([Ars Technica, Nov 9, 2026](https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/)).
- Educational only, not legal advice. Not affiliated with Anthropic, OpenAI or Cursor.

## Free tools

Small Python 3 CLIs, no extra packages. Details and install notes are in [`tools/README.md`](tools/README.md). In-browser versions, when published, live on the [tools page](https://agents.paxtechnologyservices.com/tools/?utm_source=github&utm_medium=repo&utm_campaign=readme).

- [MCP pin](tools/mcp-pin/README.md): pin an MCP server's tool list and fail if it changes, including new tools.
- [Bitcoin script type](tools/btc-script-type/README.md): classify a scriptPubKey and say whether a public key is on-chain.
- [Claude Code settings scan](tools/claude-settings-scan/README.md): check settings files for risky keys and secret-like values, without printing the secrets.
- [Repo preflight](tools/repo_preflight.py): read-only check of a cloned or downloaded folder for files that make your coding agent, editor or git run a command (MCP configs, hooks, folder-open tasks, devcontainer, `.git/config`).
- [pts-agent-audit](mcp-server/README.md): an MCP server that gives your agent all three checks as read-only tools. No network, no file access.

In-browser generators and badges (nothing is uploaded, everything runs on the page):

- [Claude Code config generator](https://agents.paxtechnologyservices.com/tools/claude-code-config-generator/?utm_source=github&utm_medium=repo&utm_campaign=readme): pick your project and risk choices, copy a `.claude/settings.json` with deny rules, a sandbox and a network allowlist.
- [Codex config generator](https://agents.paxtechnologyservices.com/tools/codex-config-generator/?utm_source=github&utm_medium=repo&utm_campaign=readme): pick a sandbox, approval and network setting, copy a `config.toml` and an optional rules file.
- [README badges](https://agents.paxtechnologyservices.com/badges/?utm_source=github&utm_medium=repo&utm_campaign=readme): static, self-declared badges like `MCP tools: pinned` and `deny rules: on`.

Free guides that go with them:

- [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=repo&utm_campaign=free-tools)
- [Don't Get Drained](https://paxtechservices.gumroad.com/l/dont-get-drained?utm_source=github&utm_medium=repo&utm_campaign=free-tools)

## Guides

Plain-English guides with official-doc links, on the [PTS security notes site](https://agents.paxtechnologyservices.com/guides/?utm_source=github&utm_medium=repo&utm_campaign=readme):

- [What can your coding agent actually read?](https://agents.paxtechnologyservices.com/articles/what-can-your-coding-agent-read.html?utm_source=github&utm_medium=repo) A 15-minute inventory for Claude Code and Codex.
- [How to stop your AI coding agent reading .env and secrets](https://agents.paxtechnologyservices.com/articles/stop-ai-agent-reading-env-secrets.html?utm_source=github&utm_medium=repo)
- [A 10-minute AI coding agent permissions audit](https://agents.paxtechnologyservices.com/articles/ai-coding-agent-permissions-audit.html?utm_source=github&utm_medium=repo)
- [An MCP server security checklist](https://agents.paxtechnologyservices.com/articles/mcp-server-security-checklist.html?utm_source=github&utm_medium=repo)
- [Is --dangerously-skip-permissions safe?](https://agents.paxtechnologyservices.com/articles/dangerously-skip-permissions-safe.html?utm_source=github&utm_medium=repo)
- [Codex config.toml security settings explained](https://agents.paxtechnologyservices.com/articles/codex-config-toml-security-settings.html?utm_source=github&utm_medium=repo)

## More

- Free 9-page checklist with a worksheet: [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=repo&utm_campaign=blast-radius-1)
- Found something wrong or out of date? Please open an issue. Tools change fast and we recheck against the official docs.

## Educational site

The public guide is a static site at [agents.paxtechnologyservices.com](https://agents.paxtechnologyservices.com/), built from `site/` and published from the `docs/` folder on `main`. GitHub Pages is set to `main` + `/docs`, with the custom domain `agents.paxtechnologyservices.com` (a `CNAME` file is generated on each build). There are no GitHub Actions in this repo.

### Developing the site

Python 3 and the standard library are enough to build. Node 20+ is only for lint, link, Lighthouse and axe checks.

```bash
# build into docs/ (what Pages serves)
make build

# preview at the same path prefix Pages uses
make serve
# open http://127.0.0.1:8765/

# after npm install (one-time, for QA tools)
make lint
# with make serve running in another terminal:
make links
make lighthouse
make axe

# curl the live URLs (safe for a daily routine)
./scripts/uptime-check.sh
```

More detail is in [`site/README.md`](site/README.md). Do not add `.github/workflows`. Do not commit secrets, coupons, backups or private PDFs.

The site uses no cookies, forms or third-party scripts. Email capture happens on Gumroad.

## More from PTS

Longer guides on these topics are on Gumroad. Overview: [agents.paxtechnologyservices.com/ai-blockchain](https://agents.paxtechnologyservices.com/ai-blockchain/?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides).

- [The AI + Blockchain Map (free)](https://paxtechservices.gumroad.com/l/ai-blockchain-map?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-map): 10 topics in 10 minutes, plus one thing to try for each
- [AI Agents With Wallets](https://paxtechservices.gumroad.com/l/ai-agents-with-wallets?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Agent Identity and Trust Onchain](https://paxtechservices.gumroad.com/l/agent-identity-and-trust?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Decentralized Compute for AI](https://paxtechservices.gumroad.com/l/decentralized-compute?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Data Provenance and Deepfake Defense](https://paxtechservices.gumroad.com/l/data-provenance-deepfake-defense?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Verifiable AI and Zero-Knowledge Proofs](https://paxtechservices.gumroad.com/l/verifiable-ai-zkml?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Oracles Feeding AI Data Onchain](https://paxtechservices.gumroad.com/l/oracles-ai-data-onchain?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [AI for Smart Contract Security and Drainer Detection](https://paxtechservices.gumroad.com/l/ai-smart-contract-security?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Tokenized Real-World Assets With AI](https://paxtechservices.gumroad.com/l/tokenized-rwa-ai-xrpl?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Decentralized AI Marketplaces](https://paxtechservices.gumroad.com/l/decentralized-ai-marketplaces?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [Agent Security When Agents Hold Keys](https://paxtechservices.gumroad.com/l/agent-security-keys-signing?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- [All 10 guides (bundle)](https://paxtechservices.gumroad.com/l/ai-blockchain-guides-bundle?utm_source=github&utm_medium=readme&utm_campaign=ai-blockchain-guides)
- Full course: [Ship It Safe, Solo](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=github&utm_medium=readme&utm_campaign=ship-it-safe) and [Team](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=github&utm_medium=readme&utm_campaign=ship-it-safe) (affiliation: made by PTS).

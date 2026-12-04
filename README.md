# Agent blast radius starter files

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

## More

- Free 9-page checklist with a worksheet: [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=github&utm_medium=repo&utm_campaign=blast-radius-1)
- Full course, Ship It Safe, launches Dec 15 (affiliation: made by PTS).

README drafted with an AI assistant (Grox) and reviewed by PTS.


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

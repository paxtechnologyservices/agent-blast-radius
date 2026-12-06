# PTS security notes site

Static educational site for the Agent Blast Radius checklist, published to GitHub Pages from `/docs` on `main`.

Live URL: https://agents.paxtechnologyservices.com/

## Build

The site is generated with Python 3 and the standard library plus Pillow (used only when regenerating images). There is no server-side runtime.

```bash
# from the repo root
python3 site/build.py
# or
make build SITE_OUT=docs
```

`BASE_URL` defaults to https://agents.paxtechnologyservices.com and controls canonical tags, Open Graph URLs, JSON-LD, the sitemap, and the path prefix (none on the custom domain). The builder also writes `CNAME` and `.nojekyll`.

Output goes to `SITE_OUT` (default `site/public` when you run the script from this folder; the Makefile in the repo uses `docs`). Commit the built `/docs` folder. This project does not use GitHub Actions, because the repo token has no Workflows permission.

To preview locally under the same prefix Pages uses:

```bash
make serve
# then open http://127.0.0.1:8765/
```

## QA

Node 20 or newer is needed only for lint, link, Lighthouse and axe checks (`package.json` pins the tools). The site itself has no runtime Node dependency.

```bash
npm install
make lint          # html-validate, stylelint, eslint
make serve         # in one terminal
make links
make lighthouse    # also applies lighthouse-budget.json (scores should be 90+)
make axe
```

`./scripts/uptime-check.sh` curls the live URLs and is safe to run from a daily routine.

## Content

- Articles live in `site/content/*.md`
- CSS and JS live in `site/static/`
- Product images are built into `site/static/img/` and hashed into `/docs/assets/` at build time

Do not add `.github/workflows`. Do not commit secrets, coupons, backups or private PDFs.

The builder writes `.nojekyll` so GitHub Pages (Jekyll) does not skip `.well-known/security.txt`.

## Free tools

`/tools/` holds three in-browser tools: the MCP tool-list diff checker, the Claude Code settings scanner and the Bitcoin script-type checker. They are plain vanilla JS in `site/static/js/tools/`, copied into `docs/assets` with a content hash and SRI by the builder (they are not minified, because the simple minifier is not safe for regex-heavy code). Nothing is uploaded: the page CSP sets `connect-src 'none'`.

The logic in each file is exposed on `globalThis` (`PTSMcpDiff`, `PTSSettingsScan`, `PTSBtcScript`) and tested without a browser:

```bash
npm run test:tools
```

The MCP and Bitcoin tests cross-check the JS against `tools/mcp_pin.py` and `tools/classify_spk.py` when `python3` is available. To add a tool, add an entry to `TOOLS` and the copy in `TOOL_UI` and `TOOL_COPY` in `site/build.py`.

## Config generators and badges

`/tools/claude-code-config-generator/` and `/tools/codex-config-generator/` are tool pages like the rest. Their logic is in `site/static/js/tools/claude-config-gen.js` and `codex-config-gen.js` (exposed as `PTSClaudeConfigGen` and `PTSCodexConfigGen`). `site/gen_pages.py` holds their form markup and copy, and `build.py` merges them into `TOOLS`, `TOOL_UI` and `TOOL_COPY`.

Every key a generator can write is listed in its `KEYS` array, and the tests fail if the output uses any other key. When you add a setting, check it against the official docs first, then add it to `KEYS`.

`/badges/` and the static SVGs in `docs/badges/` are built by `gen_pages.py` (`BADGES`, `badge_svg`). The badges are self-declared, and the page says so. To add one, add an entry to `BADGES` and write what has to be true for it.

```bash
npm run test:tools    # JS logic, scanner rating of generated configs, built pages
npm run test:toml     # TOML and rules-file validity (Python 3.11+ for tomllib, plus node)
```

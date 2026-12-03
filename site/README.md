# PTS security notes site

Static educational site for the Agent Blast Radius checklist, published to GitHub Pages from `/docs` on `main`.

Live URL: https://paxtechnologyservices.github.io/agent-blast-radius/

## Build

The site is generated with Python 3 and the standard library plus Pillow (used only when regenerating images). There is no server-side runtime.

```bash
# from the repo root
python3 site/build.py
# or
make build SITE_OUT=docs
```

`BASE_URL` defaults to the GitHub Pages URL and controls canonical tags, Open Graph URLs, and the path prefix (`/agent-blast-radius`).

Output goes to `SITE_OUT` (default `site/public` when you run the script from this folder; the Makefile in the repo uses `docs`). Commit the built `/docs` folder. This project does not use GitHub Actions, because the repo token has no Workflows permission.

To preview locally under the same prefix Pages uses:

```bash
make serve
# then open http://127.0.0.1:8765/agent-blast-radius/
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
- Product images are generated into `site/static/img/` and hashed into `/docs/assets/` at build time

Do not add `.github/workflows`. Do not commit secrets, coupons, backups or private PDFs.

The builder writes `.nojekyll` so GitHub Pages (Jekyll) does not skip `.well-known/security.txt`.

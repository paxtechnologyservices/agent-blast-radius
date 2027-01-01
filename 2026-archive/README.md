# PTS 2026 archive

A static year-in-review page for PTS, built from public data for the DEV New Year Challenge (Build Your 2026 Archive).

Live page: https://agents.paxtechnologyservices.com/2026-archive/

## What's here

- `generate.py`: builds `site/index.html` and `site/data.json` from public APIs. Standard library only.
- `site/`: the generated page and its data.
- `assets/pts-logo.png`: the gold gear logo used in the header.
- `screenshots/`: desktop and mobile screenshots of the page, plus the cover image.

## Rebuild

Needs Python 3.9 or newer. No extra packages are required.

```bash
git clone https://github.com/paxtechnologyservices/agent-blast-radius.git
cd agent-blast-radius/2026-archive
python3 generate.py
python3 generate.py --offline   # rebuild from cached responses in .cache/
```

Open `site/index.html` in a browser to view the page, or serve it locally:

```bash
python3 -m http.server 8000 --directory site
```

The committed archive is a snapshot from December 31, 2026. Rebuilding a past year only includes commits and articles dated in that year. Reactions, comments and sitemap counts reflect the time of the rebuild. The cache is not committed, so run the script without `--offline` first after cloning.

## Reuse it for your own year

```bash
python3 generate.py --github YOUR_GITHUB --devto YOUR_DEVTO \
  --site https://your-site.example --name "Your Name" --year 2026 --out /tmp/my-archive
```

Options:

- `--github`: GitHub login whose public repos and commits are counted
- `--devto`: dev.to username whose published articles are listed
- `--site`: a site whose sitemap.xml is counted. Repeat for more sites.
- `--name`: display name on the page
- `--year`: year to archive
- `--out`: output folder, default `site/`
- `--email-domain`: also count commits whose git author email is on this domain, for commits GitHub has not linked to the account
- `--offline`: use cached API responses only

No API key is needed. If you hit the unauthenticated GitHub rate limit (60 requests an hour), wait for the reset or set `GITHUB_TOKEN`.

## How counts work

- Commits count only when authored by the account, on the default branch, dated in the chosen year (Toronto time).
- Forks are listed separately and never added to the commit total.
- Articles count when published in the chosen year (Toronto time).
- Site pages are the URLs listed in each sitemap on the day the page is generated.

## Hosting

The `site/` folder is plain static files and works on any static host.

In this repository, GitHub Pages serves `docs/` from `main`. The main site builder copies `2026-archive/site/` into `docs/2026-archive/`, so rebuilding the main site keeps the archive available. After regenerating the archive, update the published copy from the repository root:

```bash
make build
git add 2026-archive docs
```

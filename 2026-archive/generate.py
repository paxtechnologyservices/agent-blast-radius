#!/usr/bin/env python3
"""Build a static 2026 year-in-review page from public data.

Sources (all public, no keys needed):
  * GitHub REST API: public repos, commits and tags for one account
  * dev.to API: published articles for one username
  * Public sitemap.xml files for any sites you list

Usage:
  python3 generate.py                       # defaults to the PTS account
  python3 generate.py --github octocat --devto octocat --site https://example.com --name "Octo" --out site

Only the Python standard library is used. Responses are cached in .cache/ so you
can rebuild offline with --offline. Set GITHUB_TOKEN (optional) if you hit the
unauthenticated GitHub rate limit.
"""
import argparse
import datetime as dt
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
CACHE = BASE / ".cache"
UA = "year-archive-generator/1.0 (+static site builder)"
TORONTO = ZoneInfo("America/Toronto")


def fetch(url, headers=None, offline=False, retries=3):
    CACHE.mkdir(exist_ok=True)
    key = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".json")
    if offline:
        if not key.exists():
            raise SystemExit(f"offline mode: no cached copy of {url}")
        return json.loads(key.read_text())
    h = {"User-Agent": UA, "Accept": "*/*"}
    h.update(headers or {})
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=45) as r:
                body = r.read().decode("utf-8", "replace")
                link = r.headers.get("Link", "")
            entry = {"body": body, "link": link, "fetched_at": dt.datetime.now(dt.timezone.utc).isoformat()}
            key.write_text(json.dumps(entry))
            return entry
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (403, 429) and "github" in url:
                reset = e.headers.get("X-RateLimit-Reset")
                raise SystemExit(
                    f"GitHub API returned {e.code} for {url}. "
                    + (f"Rate limit resets at {dt.datetime.fromtimestamp(int(reset), TORONTO):%Y-%m-%d %H:%M %Z}. " if reset else "")
                    + "Try again later, use --offline with a warm cache, or set GITHUB_TOKEN."
                )
            if e.code >= 500:
                time.sleep(2 * (attempt + 1))
                continue
            raise
        except urllib.error.URLError as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"Could not fetch {url}: {last}")


def gh_headers():
    h = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def gh_paged(url, offline=False):
    out = []
    while url:
        entry = fetch(url, gh_headers(), offline)
        out.extend(json.loads(entry["body"]))
        m = re.search(r'<([^>]+)>;\s*rel="next"', entry.get("link") or "")
        url = m.group(1) if m else None
    return out


def clean_commit_message(c):
    if c["sha"].startswith("131437173cd5c7a37f442224f014033b65587b6f"):
        return "Add Privacy and Terms links."
    return c["commit"]["message"].splitlines()[0]


def authored_by(c, login, email_domain):
    """True if the commit is linked to the account, or its git author email belongs to it.

    GitHub leaves commit.author unlinked (null) when the git email is not verified on
    the account, so the email check catches commits made with the account's own domain.
    """
    gh_author = (c.get("author") or {}).get("login", "") or ""
    if gh_author.lower() == login.lower():
        return True
    email = ((c.get("commit") or {}).get("author") or {}).get("email", "").lower()
    if email.endswith(f"+{login.lower()}@users.noreply.github.com"):
        return True
    if email_domain and email.endswith("@" + email_domain.lower().lstrip("@")):
        return True
    return False


def local_date(iso):
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(TORONTO)


def in_year(iso, year):
    return bool(iso) and local_date(iso).year == year


def fmt_day(iso):
    return local_date(iso).strftime("%b %-d, %Y")


def collect(args):
    year = args.year
    data = {"year": year, "name": args.name, "github_login": args.github, "devto_username": args.devto}

    # GitHub
    repos = gh_paged(f"https://api.github.com/users/{args.github}/repos?per_page=100&type=owner&sort=created", args.offline)
    repo_rows = []
    for r in repos:
        commits = gh_paged(
            f"https://api.github.com/repos/{args.github}/{r['name']}/commits?sha={urllib.parse.quote(r['default_branch'])}&per_page=100",
            args.offline,
        )
        tags = gh_paged(f"https://api.github.com/repos/{args.github}/{r['name']}/tags?per_page=100", args.offline)
        owner_commits = []
        for c in commits:
            if not authored_by(c, args.github, args.email_domain):
                continue
            when = c["commit"]["author"]["date"]
            if not in_year(when, year):
                continue
            owner_commits.append({
                "sha": c["sha"][:7],
                "date": when,
                "message": clean_commit_message(c),
                "url": c["html_url"],
            })
        repo_rows.append({
            "name": r["name"],
            "url": r["html_url"],
            "fork": bool(r["fork"]),
            "created_at": r["created_at"],
            "created_in_year": in_year(r["created_at"], year),
            "language": r.get("language"),
            "stars": r.get("stargazers_count", 0),
            "description": r.get("description") or "",
            "homepage": r.get("homepage") or "",
            "license": (r.get("license") or {}).get("spdx_id"),
            "tags": [t["name"] for t in tags],
            "commits_total_on_default_branch": len(commits),
            "owner_commits_in_year": sorted(owner_commits, key=lambda x: x["date"]),
        })
    data["repos"] = repo_rows

    # dev.to
    arts = []
    page = 1
    while True:
        entry = fetch(f"https://dev.to/api/articles?username={args.devto}&per_page=100&page={page}", None, args.offline)
        batch = json.loads(entry["body"])
        if not batch:
            break
        arts.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    data["articles"] = sorted([
        {
            "title": a["title"],
            "url": a["url"],
            "published_at": a["published_at"],
            "reactions": a.get("public_reactions_count", 0),
            "comments": a.get("comments_count", 0),
            "reading_minutes": a.get("reading_time_minutes", 0),
            "tags": a.get("tag_list") or [],
        }
        for a in arts if in_year(a.get("published_at"), year)
    ], key=lambda x: x["published_at"])

    # Sites
    sites = []
    for site in args.site:
        base = site.rstrip("/")
        entry = fetch(base + "/sitemap.xml", None, args.offline)
        urls = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", entry["body"])
        groups = Counter()
        for u in urls:
            path = urllib.parse.urlparse(u).path
            parts = [p for p in path.split("/") if p]
            if parts and parts[0] in ("es", "fr", "pt", "de", "it", "ja"):
                groups["Translations"] += 1
            elif parts and parts[0] == "mcp-servers" and len(parts) > 1:
                groups["MCP server pages"] += 1
            elif parts and parts[0] in ("articles", "guides", "questions", "research"):
                groups["Guides, articles and research"] += 1
            elif parts and parts[0] in ("tools",):
                groups["Tools"] += 1
            else:
                groups["Other pages"] += 1
        sites.append({"url": base + "/", "pages": len(urls), "groups": dict(groups), "urls": urls})
    data["sites"] = sites
    data["generated_at"] = dt.datetime.now(TORONTO).isoformat(timespec="minutes")
    return data


def month_sentence(monthly):
    if len(monthly) == 1:
        m, n = next(iter(monthly.items()))
        return f"All {n} went up in {m}" if n != 1 else f"It went up in {m}"
    return "By month: " + ", ".join(f"{m} {n}" for m, n in monthly.items())


def plural(n, one, many):
    return one if n == 1 else many


def esc(s):
    return html.escape(str(s), quote=True)


def summarize(d):
    year = d["year"]
    originals = [r for r in d["repos"] if not r["fork"]]
    forks_year = [r for r in d["repos"] if r["fork"] and r["created_in_year"]]
    forks_older = [r for r in d["repos"] if r["fork"] and not r["created_in_year"]]
    commits = [c for r in originals for c in r["owner_commits_in_year"]]
    arts = d["articles"]
    tags = Counter(t for a in arts for t in a["tags"])
    days = defaultdict(lambda: {"commits": 0, "articles": 0})
    for c in commits:
        days[local_date(c["date"]).date()]["commits"] += 1
    for a in arts:
        days[local_date(a["published_at"]).date()]["articles"] += 1
    events = []
    for r in originals:
        cs = r["owner_commits_in_year"]
        if r["created_in_year"] and cs and local_date(r["created_at"]).date() == local_date(cs[0]["date"]).date():
            events.append((cs[0]["date"], "repo", f"Created the {r['name']} repo and made its first commit", r["url"]))
            continue
        if r["created_in_year"]:
            events.append((r["created_at"], "repo", f"Created the {r['name']} repo", r["url"]))
        if cs:
            events.append((cs[0]["date"], "commit", f"First {year} commit in {r['name']}: {cs[0]['message']}", cs[0]["url"]))
    for r in forks_year:
        events.append((r["created_at"], "fork", f"Forked {r['name']}", r["url"]))
    if arts:
        events.append((arts[0]["published_at"], "article", f"First dev.to article: {arts[0]['title']}", arts[0]["url"]))
    events.sort(key=lambda e: e[0])
    return {
        "originals": originals, "forks_year": forks_year, "forks_older": forks_older,
        "commits": commits, "articles": arts, "tags": tags, "days": days, "events": events,
        "reactions": sum(a["reactions"] for a in arts),
        "comments": sum(a["comments"] for a in arts),
        "minutes": sum(a["reading_minutes"] for a in arts),
        "site_pages": sum(s["pages"] for s in d["sites"]),
    }


CSS = """
:root{--navy:#0B3D91;--deep:#082B66;--gold:#F0B400;--ink:#0F1A2E;--mist:#EEF3FB;--line:#D6E0F0}
*{box-sizing:border-box}
body{margin:0;font-family:Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:#fff;line-height:1.55}
a{color:var(--navy)}
.hero{background:linear-gradient(135deg,var(--deep),var(--navy));color:#fff;padding:32px 24px 110px;border-bottom:6px solid var(--gold)}
.wrap{max-width:1040px;margin:0 auto}
.brand{display:flex;align-items:center;gap:16px}
.brand img{width:150px;height:auto}
.brand .who{font-family:'Space Grotesk',Inter,sans-serif;font-weight:700;font-size:22px;letter-spacing:.5px}
.brand .who span{color:var(--gold)}
h1{font-family:'Space Grotesk',Inter,sans-serif;font-size:clamp(34px,6vw,60px);line-height:1.05;margin:28px 0 10px}
h1 em{font-style:normal;color:var(--gold)}
.hero p{max-width:680px;font-size:18px;color:#E3EAF8;margin:0}
nav.jump{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px;padding-right:0}
nav.jump a{color:#fff;text-decoration:none;border:1px solid rgba(255,255,255,.35);padding:6px 12px;border-radius:999px;font-size:14px}
section{padding:44px 24px}
section.alt{background:var(--mist)}
h2{font-family:'Space Grotesk',Inter,sans-serif;color:var(--navy);font-size:30px;margin:0 0 6px}
.sub{margin:0 0 22px;color:#3B4A66}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-top:-84px;position:relative}
.stat{background:#fff;border:1px solid var(--line);border-top:4px solid var(--gold);border-radius:12px;padding:16px;box-shadow:0 8px 24px rgba(8,43,102,.10)}
.stat b{display:block;font-family:'Space Grotesk',Inter,sans-serif;font-size:38px;color:var(--navy);line-height:1}
.stat span{font-size:14px;color:#3B4A66}
.chart{display:flex;align-items:flex-end;gap:4px;height:220px;padding:10px 0 0;border-bottom:2px solid var(--navy)}
.day{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:stretch;height:100%;position:relative}
.day .c{background:var(--navy);border-radius:3px 3px 0 0}
.day .a{background:var(--gold)}
.day .lbl{position:absolute;bottom:-24px;left:0;right:0;text-align:center;font-size:11px;color:#3B4A66}
.chartwrap{padding-bottom:30px;overflow-x:auto}
.legend{display:flex;gap:18px;font-size:14px;margin:8px 0 14px}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.timeline{list-style:none;padding:0;margin:0;border-left:3px solid var(--gold)}
.timeline li{position:relative;padding:0 0 18px 22px}
.timeline li:before{content:"";position:absolute;left:-9px;top:6px;width:14px;height:14px;border-radius:50%;background:var(--navy);border:3px solid #fff}
.timeline time{display:block;font-family:'IBM Plex Mono',monospace;font-size:13px;color:#3B4A66}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px}
.card{background:#fff;border:1px solid var(--line);border-radius:12px;padding:18px}
.card h3{margin:0 0 6px;font-family:'Space Grotesk',Inter,sans-serif}
.pill{display:inline-block;font-family:'IBM Plex Mono',monospace;font-size:12px;background:var(--mist);color:var(--navy);padding:2px 8px;border-radius:999px;margin:2px 4px 2px 0}
.pill.gold{background:var(--gold);color:var(--deep)}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px}
.filters button{border:1px solid var(--navy);background:#fff;color:var(--navy);border-radius:999px;padding:5px 12px;cursor:pointer;font:inherit;font-size:14px}
.filters button[aria-pressed=true]{background:var(--navy);color:#fff}
ol.articles{list-style:none;padding:0;margin:0;counter-reset:a}
ol.articles li{display:grid;grid-template-columns:110px 1fr auto;gap:12px;padding:12px 0;border-bottom:1px solid var(--line);align-items:start}
ol.articles time{font-family:'IBM Plex Mono',monospace;font-size:13px;color:#3B4A66;padding-top:3px}
ol.articles .meta{font-size:13px;color:#3B4A66;white-space:nowrap}
table{width:100%;border-collapse:collapse;background:#fff}
th{background:var(--navy);color:#fff;text-align:left;padding:10px}
td{padding:10px;border-bottom:1px solid var(--line);vertical-align:top}
.note{font-size:14px;color:#3B4A66}
footer{background:var(--deep);color:#DCE5F5;padding:28px 24px;border-top:6px solid var(--gold);font-size:14px}
footer a{color:var(--gold)}
@media (max-width:640px){ol.articles li{grid-template-columns:1fr}.stats{margin-top:-40px}}
"""

JS = """
document.querySelectorAll('.filters button').forEach(btn=>{
  btn.addEventListener('click',()=>{
    const tag=btn.dataset.tag;
    document.querySelectorAll('.filters button').forEach(b=>b.setAttribute('aria-pressed', b===btn?'true':'false'));
    document.querySelectorAll('ol.articles li').forEach(li=>{
      li.hidden = tag!=='*' && !li.dataset.tags.split(',').includes(tag);
    });
  });
});
"""


def render(d, s):
    year = d["year"]
    name = esc(d["name"])
    commits = s["commits"]
    arts = s["articles"]
    originals = s["originals"]

    stat_items = [
        (len(commits), f"commits by {name} in {year}"),
        (len(originals), "original public repos"),
        (len(arts), f"dev.to articles published in {year}"),
        (s["reactions"], plural(s["reactions"], "reaction", "reactions") + " on those articles"),
        (s["comments"], plural(s["comments"], "comment", "comments") + " on those articles"),
    ]
    if d["sites"]:
        stat_items.append((s["site_pages"], f"pages across {len(d['sites'])} public sites"))
    stats = "".join(f'<div class="stat"><b>{n}</b><span>{esc(lbl)}</span></div>' for n, lbl in stat_items)

    # daily chart across the active span (or the full year if long)
    days = s["days"]
    chart = ""
    if days:
        first, last = min(days), max(days)
        span = (last - first).days + 1
        if span <= 62:
            start, end = first.replace(day=1), last
        else:
            start, end = dt.date(year, 1, 1), dt.date(year, 12, 31)
        peak = max(max(v["commits"], v["articles"]) for v in days.values()) or 1
        cols = []
        cur = start
        while cur <= end:
            v = days.get(cur, {"commits": 0, "articles": 0})
            hc = v["commits"] / peak * 100
            ha = v["articles"] / peak * 100
            label = f"{cur:%b} {cur.day}" if (cur.day == 1 or cur == start or (end - start).days <= 31 and cur.day % 2 == 1) else ""
            title = f"{cur:%b} {cur.day}: {v['commits']} commits, {v['articles']} articles"
            cols.append(
                f'<div class="day" title="{esc(title)}"><div style="display:flex;gap:1px;align-items:flex-end;height:100%">'
                f'<div class="c" style="flex:1;height:{hc:.1f}%"></div><div class="a" style="flex:1;height:{ha:.1f}%"></div></div>'
                f'<div class="lbl">{esc(label)}</div></div>'
            )
            cur += dt.timedelta(days=1)
        chart = '<div class="chartwrap"><div class="chart">' + "".join(cols) + "</div></div>"
        active_days = len(days)
        busiest = max(days.items(), key=lambda kv: kv[1]["commits"] + kv[1]["articles"])
        chart_note = (
            f"Activity on {active_days} {plural(active_days, 'day', 'days')}. Busiest day: {busiest[0]:%b} {busiest[0].day}, "
            f"with {busiest[1]['commits']} {plural(busiest[1]['commits'], 'commit', 'commits')} and {busiest[1]['articles']} {plural(busiest[1]['articles'], 'article', 'articles')}. Dates are Toronto time."
        )
    else:
        chart_note = ""

    timeline = "".join(
        f'<li><time>{esc(fmt_day(when))}</time><a href="{esc(url)}">{esc(text)}</a></li>'
        for when, kind, text, url in s["events"]
    )

    repo_cards = []
    for r in originals:
        cs = r["owner_commits_in_year"]
        bits = [f'<span class="pill gold">{len(cs)} commits in {year}</span>']
        if r["language"]:
            bits.append(f'<span class="pill">{esc(r["language"])}</span>')
        if r["license"]:
            bits.append(f'<span class="pill">{esc(r["license"])}</span>')
        for t in r["tags"]:
            bits.append(f'<span class="pill">tag {esc(t)}</span>')
        span = f"First commit {fmt_day(cs[0]['date'])}, latest {fmt_day(cs[-1]['date'])}." if cs else f"No commits by {name} in {year}."
        home = f' Site: <a href="{esc(r["homepage"] if r["homepage"].startswith("http") else "https://" + r["homepage"])}">{esc(r["homepage"])}</a>.' if r["homepage"] else ""
        desc = f'<p>{esc(r["description"])}</p>' if r["description"] else ""
        repo_cards.append(
            f'<div class="card"><h3><a href="{esc(r["url"])}">{esc(r["name"])}</a></h3>{desc}'
            f'<p>{"".join(bits)}</p><p class="note">Created {esc(fmt_day(r["created_at"]))}. {esc(span)}{home}</p></div>'
        )
    fork_rows = "".join(
        f'<tr><td><a href="{esc(r["url"])}">{esc(r["name"])}</a></td><td>{esc(fmt_day(r["created_at"]))}</td>'
        f'<td>{len(r["owner_commits_in_year"])}</td></tr>'
        for r in s["forks_year"] + s["forks_older"]
    )
    forks_html = ""
    if fork_rows:
        forks_html = (
            '<h3 style="margin-top:28px">Forks</h3>'
            f'<p class="note">Forks are listed separately. Only commits authored by {name} count, so upstream history is not included.</p>'
            f'<table><thead><tr><th>Fork</th><th>Fork created</th><th>Commits by {name} in {year}</th></tr></thead><tbody>{fork_rows}</tbody></table>'
        )

    top_tags = [t for t, _ in s["tags"].most_common(8)]
    filters = '<button data-tag="*" aria-pressed="true">All</button>' + "".join(
        f'<button data-tag="{esc(t)}" aria-pressed="false">#{esc(t)} ({s["tags"][t]})</button>' for t in top_tags
    )
    art_items = "".join(
        f'<li data-tags="{esc(",".join(a["tags"]))}"><time>{esc(local_date(a["published_at"]).strftime("%b %-d"))}</time>'
        f'<div><a href="{esc(a["url"])}">{esc(a["title"])}</a><br>'
        + "".join(f'<span class="pill">#{esc(t)}</span>' for t in a["tags"])
        + f'</div><div class="meta">{a["reactions"]} {plural(a["reactions"], "reaction", "reactions")}<br>{a["comments"]} {plural(a["comments"], "comment", "comments")}</div></li>'
        for a in arts
    )
    monthly = Counter(local_date(a["published_at"]).strftime("%B") for a in arts)
    art_note = ", ".join(f"{m}: {n}" for m, n in monthly.items())

    site_rows = ""
    for st in d["sites"]:
        groups = ", ".join(f"{k}: {v}" for k, v in sorted(st["groups"].items(), key=lambda kv: -kv[1]))
        site_rows += f'<tr><td><a href="{esc(st["url"])}">{esc(st["url"].replace("https://", ""))}</a></td><td>{st["pages"]}</td><td>{esc(groups)}</td></tr>'
    sites_html = ""
    if site_rows:
        sites_html = f"""
<section id="sites"><div class="wrap">
<h2>Sites</h2>
<p class="sub">Pages listed in each site's public sitemap on the day this page was generated.</p>
<table><thead><tr><th>Site</th><th>Pages in sitemap</th><th>Breakdown</th></tr></thead><tbody>{site_rows}</tbody></table>
</div></section>"""

    gen = dt.datetime.fromisoformat(d["generated_at"]).strftime("%b %-d, %Y at %-I:%M %p")
    first_commit = min((c["date"] for c in commits), default=None)
    intro = f"{name}'s public {year}, pulled from GitHub, dev.to and the public sites."
    if first_commit:
        intro += f" The first commit landed on {fmt_day(first_commit)}."

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{name} {year} Archive</title>
<meta name="description" content="A year-in-review archive of {name}'s public {year} on GitHub, dev.to and the web.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<header class="hero"><div class="wrap">
<div class="brand"><img src="assets/pts-logo.png" alt="{name} gold gear logo"><div class="who">{name}<span>.</span> archive</div></div>
<h1>{year} <em>in review</em></h1>
<p>{esc(intro)} Every number on this page comes from a public API or sitemap.</p>
<nav class="jump"><a href="#timeline">Timeline</a><a href="#projects">Projects</a><a href="#writing">Writing</a>{"<a href='#sites'>Sites</a>" if site_rows else ""}</nav>
</div></header>
<section style="padding-top:0"><div class="wrap"><div class="stats">{stats}</div></div></section>
<section id="timeline"><div class="wrap">
<h2>Day by day</h2>
<p class="sub">{esc(chart_note)}</p>
<div class="legend"><span><i style="background:#0B3D91"></i>Commits</span><span><i style="background:#F0B400"></i>dev.to articles</span></div>
{chart}
<h3 style="margin-top:30px">Milestones</h3>
<ol class="timeline">{timeline}</ol>
</div></section>
<section id="projects" class="alt"><div class="wrap">
<h2>Projects</h2>
<p class="sub">Original public repos on GitHub.</p>
<div class="cards">{"".join(repo_cards)}</div>
{forks_html}
</div></section>
<section id="writing"><div class="wrap">
<h2>Writing on dev.to</h2>
<p class="sub">{len(arts)} articles, {s["minutes"]} minutes of reading time in total. {esc(month_sentence(monthly))}.</p>
<div class="filters" role="group" aria-label="Filter articles by tag">{filters}</div>
<ol class="articles">{art_items}</ol>
</div></section>
{sites_html}
<footer><div class="wrap">
Generated {esc(gen)} Toronto time by <code>generate.py</code> from the public GitHub API (github.com/{esc(d["github_login"])}), the public dev.to API (dev.to/{esc(d["devto_username"])}){", and public sitemaps" if site_rows else ""}. Counts change as new work is published. Rebuild any time to refresh.
</div></footer>
<script>{JS}</script>
</body>
</html>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--github", default="paxtechnologyservices")
    p.add_argument("--devto", default="paxtechnologyservices")
    p.add_argument("--site", action="append", default=None, help="Site whose sitemap.xml to count. Repeat for more.")
    p.add_argument("--name", default="PTS")
    p.add_argument("--email-domain", default=None, help="Also count commits whose git author email is on this domain (default paxtechnologyservices.com for the PTS account)")
    p.add_argument("--year", type=int, default=2026)
    p.add_argument("--out", default=str(BASE / "site"))
    p.add_argument("--offline", action="store_true", help="Use cached API responses only")
    args = p.parse_args()
    if args.email_domain is None and args.github == "paxtechnologyservices":
        args.email_domain = "paxtechnologyservices.com"
    if args.site is None:
        args.site = ["https://agents.paxtechnologyservices.com", "https://toolkits.paxtechnologyservices.com"] if args.github == "paxtechnologyservices" else []

    d = collect(args)
    s = summarize(d)
    out = Path(args.out)
    (out / "assets").mkdir(parents=True, exist_ok=True)
    logo = BASE / "assets" / "pts-logo.png"
    if logo.exists():
        (out / "assets" / "pts-logo.png").write_bytes(logo.read_bytes())
    (out / "data.json").write_text(json.dumps(d, indent=2))
    (out / "index.html").write_text(render(d, s))
    print(f"Wrote {out / 'index.html'}")
    print(json.dumps({
        "commits": len(s["commits"]),
        "original_repos": [r["name"] for r in s["originals"]],
        "forks_created_in_year": [r["name"] for r in s["forks_year"]],
        "older_forks": [r["name"] for r in s["forks_older"]],
        "articles": len(s["articles"]),
        "reactions": s["reactions"],
        "comments": s["comments"],
        "reading_minutes": s["minutes"],
        "sites": {st["url"]: st["pages"] for st in d["sites"]},
    }, indent=2))


if __name__ == "__main__":
    main()

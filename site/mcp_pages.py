"""'Is <server> safe to install?' pages and the /mcp-servers/ index.

Imported by build.py. Data comes from data/mcp-servers.json (public sources, checked on the
date in the file). Everything renders through build.py helpers so the look, CSP and asset
hashing stay the same as the rest of the site.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "mcp-servers.json"
PUBLISHED = "2026-12-05"
PUBLISHED_LONG = "December 5, 2026"
JS_NAME = "servers-table.js"

CAPS = {
    "R": ("Reads", "Reads local files or data"),
    "W": ("Writes", "Creates or changes files, records or settings"),
    "D": ("Deletes", "Deletes or destroys data"),
    "X": ("Runs code", "Runs commands, scripts or code"),
    "N": ("Network", "Reaches the open web or a third-party service beyond the account you connect it to"),
    "S": ("Sends", "Sends messages, posts or publishes for you"),
}
CAP_ORDER = "RWDXNS"
KIND_LABEL = {
    "reference": "Reference server (MCP project)",
    "vendor": "Official (vendor)",
    "community": "Community",
}
KIND_SHORT = {"reference": "Reference", "vendor": "Official", "community": "Community"}


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


_CACHE: dict = {}


def D() -> dict:
    if not _CACHE:
        _CACHE.update(load())
    return _CACHE


def servers() -> list[dict]:
    return D()["servers"]


def spath(slug: str) -> str:
    return f"/mcp-servers/{slug}/"


def css() -> str:
    return """
/* MCP server pages */
.caps{display:flex;flex-wrap:wrap;gap:.4rem;margin:0 0 var(--space-4);padding:0;list-style:none}
.cap{display:inline-block;padding:.2rem .6rem;border-radius:999px;border:1px solid var(--line-2);font-size:.82rem;color:var(--ink);background:var(--surface)}
.cap.on{border-color:var(--gold);color:var(--gold-2)}
.cap.off{color:var(--quiet)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:var(--space-3);margin:0 0 var(--space-5)}
.facts div{background:var(--surface);border:1px solid var(--line-2);border-radius:12px;padding:.7rem .9rem}
.facts dt{font:700 .72rem/1 var(--font-sans);letter-spacing:.08em;text-transform:uppercase;color:var(--quiet);margin:0 0 .35rem}
.facts dd{margin:0;overflow-wrap:anywhere}
.facts dd small{display:block;color:var(--quiet);margin-top:.2rem}
.mcp-tools td:nth-child(2){white-space:nowrap}
.mcp-note{color:var(--quiet);font-size:.9rem}
.srv-filter{display:flex;flex-wrap:wrap;gap:var(--space-3);align-items:end;margin:0 0 var(--space-4)}
.srv-filter label{display:block;font-size:.8rem;color:var(--quiet);margin:0 0 .25rem}
.srv-filter input,.srv-filter select{background:var(--surface);color:var(--ink);border:1px solid var(--line-2);border-radius:8px;padding:.5rem .7rem;font:inherit;min-width:12rem}
.srv-filter input:focus-visible,.srv-filter select:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.srv-table th button{all:unset;cursor:pointer;color:inherit;font:inherit;font-weight:700}
.srv-table th button:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.srv-table th button::after{content:" \\2195";color:var(--quiet)}
.srv-table th[aria-sort=ascending] button::after{content:" \\2191";color:var(--gold-2)}
.srv-table th[aria-sort=descending] button::after{content:" \\2193";color:var(--gold-2)}
.srv-table td.snum{text-align:right;white-space:nowrap}
.srv-table td.scp{white-space:nowrap;letter-spacing:.06em;font-family:var(--font-mono)}
.srv-table{min-width:760px}
.srv-count{color:var(--quiet);font-size:.9rem;margin:0 0 var(--space-3)}
.adv-table{min-width:640px}
"""


def _cap_set(srv: dict) -> str:
    s = set()
    for t in srv["tools"].get("listed", []):
        s |= set(t["caps"])
    for g in srv["tools"].get("groups", []):
        s |= set(g["caps"])
    return "".join(c for c in CAP_ORDER if c in s)


def _adv_count(srv: dict) -> int:
    return srv.get("advisory_total", len(srv.get("advisories", [])))


def _tools_count_label(srv: dict) -> str:
    tc = srv["tools"]
    return str(tc.get("count_label") or tc.get("count") or "")


def _tool_names_for(srv: dict, flags: str) -> list[str]:
    out = []
    for t in srv["tools"].get("listed", []):
        if set(t["caps"]) & set(flags):
            out.append(t["name"])
    return out


def _pin_command(srv: dict) -> str:
    inst = srv.get("install", {})
    return inst.get("pinned") or inst.get("command") or ""


def _faqs(B, srv: dict) -> list[tuple[str, str]]:
    name = srv["name"]
    caps = _cap_set(srv)
    can = [CAPS[c][1].lower() for c in caps]
    faqs = []
    if can:
        faqs.append((f"What can {name} do on my machine or accounts?",
                     f"Based on its public tool definitions, it can: {'; '.join(can)}. {srv.get('capability_note', '')}".strip()))
    creds = srv.get("creds", [])
    if creds:
        names = ", ".join(c["name"] for c in creds)
        faqs.append((f"Does {name} need a token or API key?",
                     f"Yes, depending on setup: {names}. {srv.get('creds_summary', 'Use the narrowest scope that does the job and keep it out of shared config files.')}"))
    else:
        faqs.append((f"Does {name} need a token or API key?",
                     srv.get("creds_summary") or "The public docs do not list a credential for the default setup. Check the README for your version before you connect it to anything."))
    advs = srv.get("advisories", [])
    if advs:
        fixed = [a for a in advs if a.get("patched")]
        faqs.append((f"Has {name} had public security advisories?",
                     f"Yes. {_adv_count(srv)} public {'advisory' if _adv_count(srv) == 1 else 'advisories'} (GitHub or OSV) listed for it as of {PUBLISHED_LONG}. Each one is linked on this page with its affected and fixed versions, so you can check the version you run. Fixed issues are normal for active projects. Running a current, pinned version is what matters."))
    else:
        faqs.append((f"Has {name} had public security advisories?",
                     f"No published advisory was listed for it on GitHub or OSV as of {PUBLISHED_LONG}. That is not proof it has no issues, only that none had been published."))
    pin = _pin_command(srv)
    faqs.append((f"How do I keep {name} from changing under me?",
                 (f"Pin the version, for example {pin}. " if pin else "Pin the version you reviewed. ") +
                 "Then save its tool list (name, description, input schema) with the free PTS MCP tool diff checker and compare it before each upgrade."))
    return faqs


def _cap_chips(srv: dict) -> str:
    have = _cap_set(srv)
    chips = []
    for c in CAP_ORDER:
        on = c in have
        chips.append(f'<li class="cap {"on" if on else "off"}" title="{html.escape(CAPS[c][1], True)}">{html.escape(CAPS[c][0])}: {"yes" if on else "no"}</li>')
    return f'<ul class="caps">{"".join(chips)}</ul>'


def _fmt_int(n) -> str:
    return f"{n:,}" if isinstance(n, int) else "n/a"


def _facts(B, srv: dict) -> str:
    pk = srv.get("packages", [])
    pk_html = "<br>".join(
        f'<a href="{html.escape(p["url"], True)}">{html.escape(p["name"])}</a> <small>{html.escape(p["registry"])}'
        + (f' · latest {html.escape(p["latest"])}' if p.get("latest") else "")
        + (f' · {_fmt_int(p["downloads_last_month"])} downloads last month' if p.get("downloads_last_month") else "")
        + "</small>"
        for p in pk if p.get("url")
    ) or "None found. See install note."
    rel = srv.get("last_release") or {}
    rel_html = (f'<a href="{html.escape(rel["url"], True)}">{html.escape(rel["title"])}</a> <small>{html.escape(rel["date"])}</small>'
                if rel.get("url") else html.escape(srv.get("release_note", "No GitHub release listed")))
    remote = srv.get("remote")
    transports = ", ".join(srv.get("transports", []))
    lic = srv.get("license") or "not stated on GitHub"
    maint = srv["maintainer"]
    adv_n = _adv_count(srv)
    items = [
        ("Maintainer", f'{html.escape(KIND_LABEL[srv["kind"]])}<small>{html.escape(maint)}</small>'),
        ("Source", f'<a href="{html.escape(srv["repo_url"], True)}">{html.escape(srv["repo"])}</a><small>{_fmt_int(srv.get("stars"))} GitHub stars · {html.escape(lic)} licence</small>'),
        ("Transport", html.escape(transports) + (f'<small>Hosted endpoint: {html.escape(remote)}</small>' if remote else "")),
        ("Packages", pk_html),
        ("Latest release", rel_html),
        ("Public advisories", f'{adv_n}<small>GitHub and OSV, as of {PUBLISHED_LONG}</small>'),
    ]
    return '<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in items) + "</dl>"


def _tools_table(srv: dict) -> str:
    tc = srv["tools"]
    rows = []
    for t in tc.get("listed", []):
        labels = ", ".join(CAPS[c][0] for c in t["caps"]) or "Read-only helper"
        rows.append(f'<tr><td><code>{html.escape(t["name"])}</code></td><td>{html.escape(labels)}</td><td>{html.escape(t.get("note", ""))}</td></tr>')
    for g in tc.get("groups", []):
        labels = ", ".join(CAPS[c][0] for c in g["caps"]) or "Read-only helper"
        ex = ", ".join(f"<code>{html.escape(e)}</code>" for e in g.get("examples", []))
        rows.append(f'<tr><td>{html.escape(g["group"])}<br><span class="mcp-note">{html.escape(str(g["count"]))}{" tools" if isinstance(g["count"], int) else ""}</span></td><td>{html.escape(labels)}</td><td>{html.escape(g.get("note", ""))} {ex}</td></tr>')
    head = '<th scope="col">Tool</th><th scope="col">What it can do</th><th scope="col">Notes</th>'
    return f'<section class="table-wrap" aria-label="Tools" tabindex="0"><table class="mcp-tools"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></section>'


def _creds_html(B, srv: dict) -> str:
    creds = srv.get("creds", [])
    if not creds:
        return f"<p>{B.inline(srv.get('creds_summary') or 'No credential is listed in the public docs for the default setup.')}</p>"
    rows = "".join(
        f'<tr><td><code>{html.escape(c["name"])}</code></td><td>{B.inline(c["purpose"])}</td><td>{B.inline(c["least_privilege"])}</td></tr>'
        for c in creds
    )
    head = '<th scope="col">Credential</th><th scope="col">What it is for</th><th scope="col">Least privilege</th>'
    intro = f"<p>{B.inline(srv['creds_summary'])}</p>" if srv.get("creds_summary") else ""
    return f'{intro}<section class="table-wrap" aria-label="Credentials" tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></section>'


def _adv_html(B, srv: dict) -> str:
    advs = srv.get("advisories", [])
    if not advs:
        return (f"<p>No published security advisory was listed for this project on GitHub or OSV as of {PUBLISHED_LONG}. "
                "That only means none had been published. It does not mean the code has been audited.</p>")
    rows = []
    total = _adv_count(srv)
    for a in advs[:12]:
        ident = a.get("ghsa") or a.get("cve") or a.get("osv")
        link = a.get("url")
        ident_html = f'<a href="{html.escape(link, True)}">{html.escape(ident)}</a>' if link else html.escape(ident)
        cve = f' · {html.escape(a["cve"])}' if a.get("cve") and a.get("cve") != ident else ""
        rows.append(
            f'<tr><td>{ident_html}{cve}</td><td>{html.escape(a.get("severity") or "n/a")}</td>'
            f'<td>{html.escape(a.get("title") or "")}</td><td>{html.escape(a.get("affected") or "n/a")}</td><td>{html.escape(a.get("patched") or "n/a")}</td></tr>'
        )
    head = '<th scope="col">Advisory</th><th scope="col">Severity</th><th scope="col">Summary</th><th scope="col">Affected</th><th scope="col">Fixed in</th>'
    note = srv.get("advisory_note", "")
    more_url = html.escape(srv["repo_url"].split("/tree/")[0] + "/security/advisories", True)
    shown = (f' Showing the 12 highest severity of {total}, newest first within a level. <a href="{more_url}">See the full list on GitHub</a>.'
             if total > 12 else "")
    return (f"<p>Advisories published on GitHub or OSV for this project, as of {PUBLISHED_LONG}. Fixed issues are a normal part of a maintained project. "
            f"What matters is that the version you run is not in an affected range.{shown} {html.escape(note)}</p>"
            f'<section class="table-wrap" aria-label="Security advisories" tabindex="0"><table class="adv-table"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></section>')


def _deny_snippet(srv: dict) -> str:
    names = _tool_names_for(srv, "WDXS")
    if not names:
        return ""
    names = names[:8]
    rules = ",\n      ".join(f'"mcp__{srv["slug"]}__{n}"' for n in names)
    return ('{\n  "permissions": {\n    "deny": [\n      ' + rules + '\n    ]\n  }\n}')


def _checklist(B, srv: dict) -> str:
    slug = srv["slug"]
    pin = _pin_command(srv)
    steps = []
    if pin:
        steps.append(f"<li><strong>Pin the version.</strong> Use an exact version, not <code>latest</code>: <code>{html.escape(pin)}</code>. {html.escape(srv.get('install', {}).get('pin_note', ''))}</li>")
    else:
        steps.append("<li><strong>Pin what you reviewed.</strong> Use an exact release tag or commit instead of a moving branch or <code>latest</code>.</li>")
    creds = srv.get("creds", [])
    if creds:
        steps.append(f"<li><strong>Scope the credential.</strong> {B.inline(srv.get('cred_step') or creds[0]['least_privilege'])}</li>")
    else:
        steps.append("<li><strong>Keep secrets out.</strong> Start it with a clean environment, so it does not inherit your shell's keys.</li>")
    for adv in srv.get("advice", []):
        steps.append(f"<li>{B.inline(adv)}</li>")
    snippet = _deny_snippet(srv)
    deny = ""
    if snippet:
        deny = (f'<li><strong>Deny the tools you do not need.</strong> In Claude Code, deny rules in <code>.claude/settings.json</code> use the form <code>mcp__&lt;server name&gt;__&lt;tool&gt;</code>, where the server name is whatever you called it in your config. Example, if you named it <code>{html.escape(slug)}</code>:'
                f'<pre><code>{html.escape(snippet)}</code></pre></li>')
    steps.append(deny) if deny else None
    steps.append(f'<li><strong>Snapshot the tool list.</strong> Save the <code>tools/list</code> output right after you install, then compare it before every upgrade with the free <a href="{B.u("tools", "mcp-tool-diff")}/">PTS MCP tool diff checker</a>. It runs in your browser and flags new tools and changed descriptions or schemas.</li>')
    steps.append(f'<li><strong>Watch for fixes.</strong> Watch <a href="{html.escape(srv["repo_url"] + "/security/advisories", True)}">the project\'s security advisories</a> and upgrade on purpose, after the diff.</li>')
    return f"<ol>{''.join(steps)}</ol>"


def _related(srv: dict) -> list[dict]:
    allv = servers()
    same = [s for s in allv if s["slug"] != srv["slug"] and s["category"] == srv["category"]]
    other = [s for s in allv if s["slug"] != srv["slug"] and s["category"] != srv["category"] and s["kind"] == srv["kind"]]
    return (same + other)[:3]


def _short_caps_sentence(srv: dict) -> str:
    have = _cap_set(srv)
    return ", ".join(CAPS[c][0].lower() for c in have)


def server_page(B, srv: dict, posts: list[dict]) -> str:
    slug = srv["slug"]
    path = spath(slug)
    title = f"Is {srv['name']} safe to install?"
    desc = srv["description"]
    by_slug = {p["slug"]: p for p in posts}
    faqs = _faqs(B, srv)
    faq_html = "".join(f"<details><summary>{html.escape(a)}</summary><p>{html.escape(b)}</p></details>" for a, b in faqs)
    stands = "".join(f"<li>{B.inline(x)}</li>" for x in srv["stands_out"])
    src_items = "".join(f'<li><a href="{html.escape(u, True)}">{html.escape(l)}</a></li>' for l, u in srv["sources"])
    rel_cards = "".join(
        f'<a class="card reveal" href="{B.u("mcp-servers", s["slug"])}/"><h3>Is {html.escape(s["name"])} safe to install?</h3>'
        f'<p>{html.escape(s["tagline"])}</p><span class="more">Read the page</span></a>'
        for s in _related(srv)
    )
    checklist_url = f"{B.CHECKLIST}?utm_source=site&utm_campaign=mcp-{slug}"
    guide = by_slug.get("mcp-server-security-checklist")
    guide_link = f'<a href="{B.u("articles", "mcp-server-security-checklist.html")}">MCP server security checklist</a>' if guide else ""
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Server header">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / <a href="{B.u('mcp-servers')}/">MCP servers</a> / {html.escape(srv['name'])}</p>
    <h1>{html.escape(title)}</h1>
    <p class="meta">By PTS · Based on public source as of {PUBLISHED_LONG}</p>
    <div class="answer-box"><p class="answer-label">Short answer</p><p>{B.inline(srv['short'])}</p></div>
  </div>
  </section>
  <article class="prose wrap-narrow">
    <h2 id="what-it-is">What it is</h2>
    <p>{B.inline(srv['summary'])}</p>
    {_facts(B, srv)}
    <h2 id="can-do">What it can do</h2>
    <p>Read from the public tool definitions in the source, not from a live run. A capability marked "yes" means at least one tool can do it.</p>
    {_cap_chips(srv)}
    <p>{B.inline(srv.get('capability_note', ''))}</p>
    {_tools_table(srv)}
    <p class="mcp-note">{html.escape(srv['tools'].get('note', ''))}</p>
    <h2 id="credentials">Credentials and least privilege</h2>
    {_creds_html(B, srv)}
    <h2 id="advisories">Public security advisories</h2>
    {_adv_html(B, srv)}
    <h2 id="stands-out">What stands out</h2>
    <ul>{stands}</ul>
    <h2 id="install">Safe-install checklist</h2>
    <p>Install command from the project's docs: <code>{html.escape(srv.get('install', {}).get('command', 'see the README'))}</code>. {html.escape(srv.get('install', {}).get('note', ''))}</p>
    {_checklist(B, srv)}
    <p>For the general version of this list, see the {guide_link}. Not sure about a server that is not listed here? Read <a href="{B.u('questions', 'is-an-mcp-server-safe-to-install')}/">Is an MCP server safe to install?</a></p>
    <h2 id="faq">Quick follow-ups</h2>
    <div class="faq">{faq_html}</div>
    <h2 id="sources">Sources</h2>
    <ul class="sources">{src_items}</ul>
    <p class="mcp-note">This page is a factual summary of public information about the software. It is not a verdict on the maintainers and not an audit. Check the project's own docs for your version before you rely on it. Educational, not legal or security advice.</p>
  </article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>Get the free checklist</h2>
      <p>A 9-page worksheet plus starter files for Claude Code and Codex. It maps what your agent can reach and shrinks it. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(checklist_url, True)}">Get the free checklist</a></p>
      <p class="fine">Before you install anything, <a href="{B.u('tools', 'mcp-tool-diff')}/">try the MCP tool diff checker</a>. See <a href="{B.u('mcp-servers')}/">all {len(servers())} servers</a>.</p>
    </div>
    <h2>More server pages</h2>
    <div class="related">{rel_cards}</div>
  </div>
</main>"""
    sw = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": srv["name"],
        "description": srv["tagline"],
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": srv.get("os", "Any"),
        "url": srv["repo_url"],
        "codeRepository": srv["repo_url"],
    }
    if srv.get("version"):
        sw["softwareVersion"] = srv["version"]
    if srv.get("license"):
        sw["license"] = srv.get("license_url") or srv["repo_url"]
    pk = [p for p in srv.get("packages", []) if p.get("url")]
    if pk:
        sw["downloadUrl"] = pk[0]["url"]
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": a, "acceptedAnswer": {"@type": "Answer", "text": b}} for a, b in faqs]}
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "datePublished": PUBLISHED,
        "dateModified": PUBLISHED,
        "mainEntityOfPage": B.absurl(path),
        "about": {"@type": "SoftwareApplication", "name": srv["name"], "url": srv["repo_url"]},
        "image": B.absurl("/assets/" + B.bag.names["og.png"]),
        "author": {"@type": "Organization", "name": "PTS", "@id": B.absurl("/#org")},
        "publisher": B.org_ld(),
        "inLanguage": "en",
    }
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": B.absurl("/")},
        {"@type": "ListItem", "position": 2, "name": "MCP servers", "item": B.absurl("/mcp-servers/")},
        {"@type": "ListItem", "position": 3, "name": srv["name"], "item": B.absurl(path)}]}
    markup = B.page(
        f"{title} | PTS",
        desc,
        path,
        body,
        [article_ld, sw, faq_ld, crumbs],
        cta_medium="mcp-nav",
        sticky_medium="mcp-sticky",
        sticky_blurb="Free 9-page checklist and starter files.",
        current="mcp-servers",
    )
    markup = markup.replace("utm_campaign=blast-radius-1", f"utm_campaign=mcp-{slug}")
    return markup.replace("<pre><code", '<pre tabindex="0"><code')


def index_page(B) -> str:
    rows = []
    cats = sorted({s["category"] for s in servers()})
    for s in servers():
        caps = _cap_set(s)
        letters = "".join(c if c in caps else "-" for c in CAP_ORDER)
        rel = (s.get("last_release") or {}).get("date", "")
        tc = s["tools"].get("count")
        rows.append(
            f'<tr data-name="{html.escape(s["name"].lower(), True)}" data-kind="{s["kind"]}" data-cat="{html.escape(s["category"], True)}" data-caps="{caps}">'
            f'<th scope="row"><a href="{B.u("mcp-servers", s["slug"])}/">{html.escape(s["name"])}</a><br><span class="mcp-note">{html.escape(s["tagline"])}</span></th>'
            f'<td data-v="{s["kind"]}">{KIND_SHORT[s["kind"]]}</td>'
            f'<td>{html.escape(s["category"])}</td>'
            f'<td class="snum" data-v="{tc if isinstance(tc, int) else 0}">{html.escape(_tools_count_label(s))}</td>'
            f'<td class="scp" data-v="{len(caps)}" title="R reads, W writes, D deletes, X runs code, N network, S sends">{html.escape(letters)}</td>'
            f'<td class="snum" data-v="{s.get("stars") or 0}">{_fmt_int(s.get("stars"))}</td>'
            f'<td class="snum" data-v="{_adv_count(s)}">{_adv_count(s)}</td>'
            f'<td class="snum" data-v="{rel}">{html.escape(rel or "n/a")}</td></tr>'
        )
    cat_opts = "".join(f'<option value="{html.escape(c, True)}">{html.escape(c)}</option>' for c in cats)
    head_cols = [("Server", "text"), ("Maintainer", "text"), ("Category", "text"), ("Tools", "num"), ("Can do", "num"), ("Stars", "num"), ("Advisories", "num"), ("Latest release", "text")]
    ths = "".join(
        f'<th scope="col" data-type="{t}"><button type="button">{html.escape(n)}</button></th>' for n, t in head_cols
    )
    n = len(servers())
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="MCP servers">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / MCP servers</p>
    <h1>Is that MCP server safe to install?</h1>
    <p class="lede">{n} of the most-starred MCP servers, each with what it can do, the credentials it needs, its public security advisories and a safe-install checklist. Based on public source as of {PUBLISHED_LONG}. A factual summary, not a verdict on any maintainer.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    <h2 class="sr-only">All servers</h2>
    <div class="srv-filter" id="srv-filter" role="search" aria-label="Filter servers">
      <div><label for="srv-q">Search</label><input id="srv-q" type="search" placeholder="Name or what it does" autocomplete="off"></div>
      <div><label for="srv-kind">Maintainer</label><select id="srv-kind"><option value="">All</option><option value="reference">Reference</option><option value="vendor">Official (vendor)</option><option value="community">Community</option></select></div>
      <div><label for="srv-cat">Category</label><select id="srv-cat"><option value="">All</option>{cat_opts}</select></div>
      <div><label for="srv-cap">Can</label><select id="srv-cap"><option value="">Anything</option><option value="W">Write</option><option value="D">Delete</option><option value="X">Run code</option><option value="S">Send or post</option><option value="N">Use the network</option></select></div>
    </div>
    <p class="srv-count" id="srv-count" role="status" aria-live="polite">Showing {n} of {n} servers.</p>
    <section class="table-wrap" aria-label="MCP servers table" tabindex="0"><table class="srv-table" id="srv-table"><thead><tr>{ths}</tr></thead><tbody>{''.join(rows)}</tbody></table></section>
    <p class="mcp-note">Can do: R reads, W writes, D deletes, X runs code, N network, S sends or posts. Stars and downloads are from GitHub and the package registries on {PUBLISHED_LONG}. Advisories counts are the public GitHub and OSV records for the project.</p>
    <h2>How we picked these</h2>
    <p>We ranked public MCP servers by GitHub stars, and kept the ones an agent installs to use, not frameworks, SDKs, clients or lists. The seven reference servers from the MCP project are included. Archived repositories are left out. The full method and the extracted data are in the <a href="{html.escape(B.REPO + '/tree/main/data', True)}">open-source repo</a>.</p>
    <div class="cta-box reveal">
      <h2>Check any server the same way</h2>
      <p>Save its tool list, then compare after every update. The checker runs in your browser and uploads nothing.</p>
      <p><a class="btn" href="{B.u('tools', 'mcp-tool-diff')}/">Open the MCP tool diff checker</a> <a class="btn btn-ghost" href="{html.escape(B.CHECKLIST + '?utm_source=site&utm_campaign=mcp-index', True)}">Get the free checklist</a></p>
      <p class="fine">Prefer reading? The <a href="{B.u('articles', 'mcp-server-security-checklist.html')}">MCP server security checklist</a> covers the general case.</p>
    </div>
  </div></section>
</main>"""
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Is that MCP server safe to install?",
        "url": B.absurl("/mcp-servers/"),
        "isPartOf": {"@id": B.absurl("/#website")},
    }
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": f"Is {s['name']} safe to install?", "url": B.absurl(spath(s["slug"]))}
            for i, s in enumerate(servers())
        ],
    }
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": B.absurl("/")},
        {"@type": "ListItem", "position": 2, "name": "MCP servers", "item": B.absurl("/mcp-servers/")}]}
    markup = B.page(
        "Is that MCP server safe to install? Pages for 50+ popular servers | PTS",
        f"What {n} popular MCP servers can do, what credentials they need, their public security advisories and a safe-install checklist. Based on public source as of {PUBLISHED_LONG}.",
        "/mcp-servers/",
        body,
        [collection, items, crumbs],
        cta_medium="mcp-index-nav",
        sticky_medium="mcp-index-sticky",
        current="mcp-servers",
        extra_js=(JS_NAME,),
    )
    return markup.replace("utm_campaign=blast-radius-1", "utm_campaign=mcp-index")


def build(B, posts: list[dict]) -> None:
    out = B.OUT
    (out / "mcp-servers").mkdir(exist_ok=True)
    (out / "mcp-servers" / "index.html").write_text(index_page(B), encoding="utf-8")
    for s in servers():
        d = out / "mcp-servers" / s["slug"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(server_page(B, s, posts), encoding="utf-8")


def sitemap_urls() -> list[tuple[str, str, str]]:
    return [("/mcp-servers/", "0.9", PUBLISHED)] + [(spath(s["slug"]), "0.7", PUBLISHED) for s in servers()]


def feed_entries(B) -> str:
    items = [("Is that MCP server safe to install? %d popular servers checked" % len(servers()), B.absurl("/mcp-servers/"),
              "What each server can do, what credentials it needs, its public advisories and a safe-install checklist.")]
    items += [(f"Is {s['name']} safe to install?", B.absurl(spath(s["slug"])), s["tagline"]) for s in servers()]
    return "".join(
        "<entry><title>%s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(t), html.escape(u, True), html.escape(u), PUBLISHED, PUBLISHED, html.escape(d))
        for t, u, d in items
    )


def llms_lines(B) -> list[str]:
    lines = ["", "## MCP servers: is it safe to install?", ""]
    lines.append("- [All MCP server pages](%s): %d popular servers with capabilities, credentials, advisories and a safe-install checklist, based on public source as of %s" % (B.absurl("/mcp-servers/"), len(servers()), PUBLISHED_LONG))
    lines += ["- [Is %s safe to install?](%s): %s" % (s["name"], B.absurl(spath(s["slug"])), s["tagline"]) for s in servers()]
    return lines

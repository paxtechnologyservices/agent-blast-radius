#!/usr/bin/env python3
"""Build the PTS security notes static site into SITE_OUT (default: ./public).

Usage:
  SITE_OUT=../docs python3 site/build.py
  BASE_URL=https://agents.paxtechnologyservices.com python3 site/build.py
"""
from __future__ import annotations

import base64
import hashlib
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlparse

BASE = os.environ.get("BASE_URL", "https://agents.paxtechnologyservices.com").rstrip("/")
PREFIX = urlparse(BASE).path.rstrip("/") if BASE else ""
ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get("SITE_OUT", ROOT / "public")).resolve()
STATIC = ROOT / "static"
CONTENT = ROOT / "content"
ASSETS = OUT / "assets"

REPO = "https://github.com/paxtechnologyservices/agent-blast-radius"
X_URL = "https://x.com/paxtechservices"
STORE = "https://paxtechservices.gumroad.com"
CHECKLIST = "https://paxtechservices.gumroad.com/l/agent-blast-radius"
DGD = "https://paxtechservices.gumroad.com/l/dont-get-drained"
MAP = "https://paxtechservices.gumroad.com/l/ai-blockchain-map"
AIB_BUNDLE = "ai-blockchain-guides-bundle"
CHECKED = "December 3, 2026"
TODAY = "2026-12-04"

# AI + blockchain guide series (Gumroad, $12 each, bundle $39). Flip AIB_LIVE to True once every product below is published.
AIB_DATE = "2026-12-04"
# Live for guides 01-10, the free starter map, and the $39 bundle.
AIB_LIVE = os.environ.get("AIB_LIVE", "1") == "1"
AIB = [
 [
  "01",
  "AI Agents With Wallets",
  "how agents pay with stablecoins and x402, and how to keep the money safe",
  "ai-agents-with-wallets"
 ],
 [
  "02",
  "Agent Identity and Trust Onchain",
  "how ERC-8004 lets you check an AI agent before you trust it",
  "agent-identity-and-trust"
 ],
 [
  "03",
  "Decentralized Compute for AI",
  "Akash, Render and io.net in plain English",
  "decentralized-compute"
 ],
 [
  "04",
  "Data Provenance and Deepfake Defense",
  "C2PA Content Credentials and onchain anchoring, explained",
  "data-provenance-deepfake-defense"
 ],
 [
  "05",
  "Verifiable AI and Zero-Knowledge Proofs",
  "zkML explained without the maths",
  "verifiable-ai-zkml"
 ],
 [
  "06",
  "Oracles Feeding AI Data Onchain",
  "Chainlink, Flare FTSO and the Flare Data Connector explained",
  "oracles-ai-data-onchain"
 ],
 [
  "07",
  "AI for Smart Contract Security and Drainer Detection",
  "what AI catches, what it misses",
  "ai-smart-contract-security"
 ],
 [
  "08",
  "Tokenized Real-World Assets With AI",
  "funds and treasuries on the XRP Ledger, explained",
  "tokenized-rwa-ai-xrpl"
 ],
 [
  "09",
  "Decentralized AI Marketplaces",
  "Bittensor and the ASI Alliance explained, with no token talk",
  "decentralized-ai-marketplaces"
 ],
 [
  "10",
  "Agent Security When Agents Hold Keys",
  "the plain-English playbook for wallets, tokens and signing power",
  "agent-security-keys-signing"
 ]
]


def aib_url(slug: str, medium: str) -> str:
    return f"{STORE}/l/{slug}?utm_source=site&utm_medium={medium}&utm_campaign=ai-blockchain-guides"


def map_url(medium: str) -> str:
    return f"{MAP}?utm_source=site&utm_medium={medium}&utm_campaign=ai-blockchain-map"


def bundle_url(medium: str) -> str:
    return aib_url(AIB_BUNDLE, medium)


# File stems that have both png and webp (plus dimensions for width/height)
# One link, two free products (Gumroad multi-product checkout, Dec 1 2026). Unique permalinks: checklist ksqoti, Don't Get Drained frtqgf.
BUNDLE_FREE = "https://gumroad.com/checkout?product=ksqoti&product=frtqgf&wanted=true"

IMAGES = {
    "checklist-mockup": (880, 880),
    "checklist-cover": (1280, 720),
    "checklist-thumb": (900, 900),
    "ship-it-safe-cover": (960, 540),
    "dont-get-drained-cover": (960, 540),
    "og": (1200, 630),
    "pts-logo": (1024, 736),
    **{f"aib-{g[0]}": (480, 480) for g in AIB},
    "aib-map": (480, 480),
    "aib-bundle": (480, 480),
}


def u(*parts: str) -> str:
    path = "/" + "/".join(str(p).strip("/") for p in parts if str(p).strip("/"))
    if path == "/":
        return (PREFIX or "") + "/"
    return PREFIX + path


def absurl(path: str) -> str:
    if path.startswith("http"):
        return path
    if not path.startswith("/"):
        path = "/" + path
    return BASE + path


def checklist(medium: str) -> str:
    return f"{CHECKLIST}?utm_source=site&utm_medium={medium}&utm_campaign=blast-radius-1"


def dgd(medium: str) -> str:
    return f"{DGD}?utm_source=site&utm_medium={medium}&utm_campaign=blast-radius-1"


def store(medium: str) -> str:
    return f"{STORE}?utm_source=site&utm_medium={medium}&utm_campaign=blast-radius-1"


def href_fix(url: str) -> str:
    if url.startswith("/"):
        return PREFIX + url
    return url


class Bag:
    def __init__(self) -> None:
        self.names: dict[str, str] = {}
        self.sri: dict[str, str] = {}
        self.hashes: dict[str, str] = {}

    def add(self, src: Path, logical: str | None = None) -> str:
        data = src.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        short = digest[:10]
        logical = logical or src.name
        stem, ext = os.path.splitext(logical)
        out_name = f"{stem}.{short}{ext}"
        ASSETS.mkdir(parents=True, exist_ok=True)
        dest = ASSETS / out_name
        dest.write_bytes(data)
        self.names[logical] = out_name
        self.hashes[logical] = digest
        self.sri[logical] = "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")
        return out_name

    def url(self, logical: str) -> str:
        return u("assets", self.names[logical])

    def sri_attr(self, logical: str) -> str:
        return f'integrity="{self.sri[logical]}" crossorigin="anonymous"'


bag = Bag()


def sha256_csp(text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return "sha256-" + base64.b64encode(digest).decode("ascii")


def minify_css(css: str) -> str:
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{}:;,>])\s*", r"\1", css)
    return css.strip()


def minify_js(js: str) -> str:
    # Conservative: comments and blank/indent only. Do not join lines or rewrite tokens.
    js = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
    lines = []
    for line in js.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        lines.append(stripped)
    return "\n".join(lines) + "\n"


def picture(stem: str, alt: str, cls: str = "") -> str:
    w, h = IMAGES[stem]
    webp = bag.url(f"{stem}.webp")
    png = bag.url(f"{stem}.png")
    cls_attr = f' class="{cls}"' if cls else ""
    return (
        f'<picture>'
        f'<source type="image/webp" srcset="{html.escape(webp, True)}">'
        f'<img src="{html.escape(png, True)}" width="{w}" height="{h}" alt="{html.escape(alt, True)}"{cls_attr} loading="lazy" decoding="async">'
        f"</picture>"
    )


def picture_eager(stem: str, alt: str) -> str:
    # hero image should not be lazy
    w, h = IMAGES[stem]
    webp = bag.url(f"{stem}.webp")
    png = bag.url(f"{stem}.png")
    return (
        f'<picture>'
        f'<source type="image/webp" srcset="{html.escape(webp, True)}">'
        f'<img src="{html.escape(png, True)}" width="{w}" height="{h}" alt="{html.escape(alt, True)}" decoding="async" fetchpriority="high">'
        f"</picture>"
    )



def verification_metas() -> str:
    """Optional Google Search Console / Bing Webmaster HTML-tag verification (site/verification.json)."""
    path = ROOT / "verification.json"
    if not path.exists():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return ""
    out = []
    if data.get("google"):
        out.append('<meta name="google-site-verification" content="%s">' % html.escape(data["google"], True))
    if data.get("bing"):
        out.append('<meta name="msvalidate.01" content="%s">' % html.escape(data["bing"], True))
    return "\n".join(out)


def brand_logo() -> str:
    w, h = IMAGES["pts-logo"]
    webp = bag.url("pts-logo.webp")
    png = bag.url("pts-logo.png")
    return (
        f"<picture>"
        f'<source type="image/webp" srcset="{html.escape(webp, True)}">'
        f'<img class="brand-logo" src="{html.escape(png, True)}" width="{w}" height="{h}" alt="PTS" decoding="async">'
        f"</picture>"
    )


def brand_watermark(side: str = "right", *, eager: bool = False, kind: str = "") -> str:
    w, h = IMAGES["pts-logo"]
    webp = bag.url("pts-logo.webp")
    png = bag.url("pts-logo.png")
    loading = "" if eager else ' loading="lazy"'
    pri = ' fetchpriority="low"' if eager else ""
    extra = f" brand-watermark-{kind}" if kind else ""
    return (
        f'<div class="brand-watermark brand-watermark-{side}{extra}" data-parallax="1" aria-hidden="true">'
        f"<picture>"
        f'<source type="image/webp" srcset="{html.escape(webp, True)}">'
        f'<img src="{html.escape(png, True)}" width="{w}" height="{h}" alt="" decoding="async"{loading}{pri}>'
        f"</picture>"
        f"</div>"
    )


def slugify(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if not text:
        return "section"
    if text[0].isdigit():
        text = "s-" + text
    return text


def inline(text: str) -> str:
    links = []
    codes = []

    def stash_link(m):
        links.append((m.group(1), m.group(2)))
        return "\x00LINK%d\x00" % (len(links) - 1)

    def stash_code(m):
        codes.append(m.group(1))
        return "\x00CODE%d\x00" % (len(codes) - 1)

    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", stash_link, text)
    t = re.sub(r"`([^`]+)`", stash_code, t)
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)
    for i, code in enumerate(codes):
        t = t.replace("\x00CODE%d\x00" % i, "<code>%s</code>" % html.escape(code, quote=False))
    for i, (label, url) in enumerate(links):
        t = t.replace(
            "\x00LINK%d\x00" % i,
            '<a href="%s">%s</a>' % (html.escape(href_fix(url), quote=True), html.escape(label, quote=False)),
        )
    return t


def md(text: str) -> tuple[str, list[tuple[str, str]]]:
    """Return HTML and a list of (id, heading) for the TOC."""
    out, lines, i = [], text.split("\n"), 0
    toc: list[tuple[str, str]] = []
    used: set[str] = set()
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            lang = html.escape(line[3:].strip())
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            code = html.escape("\n".join(buf))
            out.append(
                '<div class="code-block"><div class="code-bar"><span>%s</span>'
                '<button type="button" class="copy-btn">Copy</button></div>'
                '<pre><code class="lang-%s">%s</code></pre></div>' % (lang or "code", lang, code)
            )
        elif line.startswith("### "):
            title = inline(line[4:])
            hid = slugify(line[4:])
            n, base = 2, hid
            while hid in used:
                hid = f"{base}-{n}"
                n += 1
            used.add(hid)
            out.append('<h3 id="%s">%s</h3>' % (hid, title))
        elif line.startswith("## "):
            title = inline(line[3:])
            hid = slugify(line[3:])
            n, base = 2, hid
            while hid in used:
                hid = f"{base}-{n}"
                n += 1
            used.add(hid)
            toc.append((hid, re.sub(r"<[^>]+>", "", line[3:])))
            out.append('<h2 id="%s">%s</h2>' % (hid, title))
        elif line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append("<li>%s</li>" % inline(lines[i][2:]))
                i += 1
            out.append("<ul>%s</ul>" % "".join(items))
            continue
        elif re.match(r"\d+\. ", line):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append("<li>%s</li>" % inline(re.sub(r"^\d+\. ", "", lines[i])))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue
        elif line.strip():
            out.append("<p>%s</p>" % inline(line))
        i += 1
    return "\n".join(out), toc


def load_posts() -> list[dict]:
    posts = []
    for path in sorted(CONTENT.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        meta = dict(re.findall(r"^(\w+): (.*)$", fm, re.M))
        meta["body"] = body.strip()
        meta["path"] = f"/articles/{meta['slug']}.html"
        meta["updated"] = meta.get("updated", meta["date"])
        meta["author"] = meta.get("author", "PTS")
        posts.append(meta)
    posts.sort(key=lambda m: m["date"], reverse=True)
    return posts


def ld(data) -> str:
    return '<script type="application/ld+json">%s</script>' % json.dumps(
        data, ensure_ascii=False, separators=(",", ":")
    )


def org_ld() -> dict:
    return {
        "@type": "Organization",
        "@id": absurl("/#org"),
        "name": "PTS",
        "url": absurl("/"),
        "logo": absurl("/assets/" + bag.names["pts-logo.png"]),
        "description": "IT consulting and advisory since 2017, covering cloud, managed services and security, and helping teams adopt AI and web3 safely.",
        "sameAs": [X_URL, STORE, REPO],
    }


def nav(current: str, cta_medium: str) -> str:
    def item(href, label, key):
        aria = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{aria}>{label}</a>'

    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
  <a class="logo" href="{u('/')}" aria-label="PTS security notes home">{brand_logo()}</a>
  <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span></button>
  <nav class="nav-links" id="site-nav" aria-label="Primary">
    {item(u('guides') + '/', 'Guides', 'guides')}
    {item(u('ai-blockchain') + '/', 'AI + blockchain', 'aib') if AIB_LIVE else ''}
    {item(u('/') + '#check', 'Self-check', 'check')}
    {item(u('/') + '#about', 'About', 'about')}
    <a class="btn" href="{html.escape(checklist(cta_medium), True)}">Get the free checklist</a>
  </nav>
</div></header>"""


def footer() -> str:
    return f"""<footer class="site"><div class="wrap">
  <div class="row">
    <p class="mark"><a class="footer-logo" href="{u('/')}" aria-label="PTS home">{brand_logo()}</a><br>
    <span class="tagline">IT consulting and security since 2017</span></p>
    <nav aria-label="Footer">
      <a href="{u('/')}">Home</a>
      <a href="{u('guides')}/">Guides</a>
      {f'<a href="{u("ai-blockchain")}/">AI + blockchain guides</a>' if AIB_LIVE else ''}
      <a href="{html.escape(checklist('footer'), True)}">Free checklist</a>
      <a href="{REPO}">Starter repo</a>
      <a href="{html.escape(store('footer'), True)}">PTS store</a>
      <a href="{X_URL}">@paxtechservices on X</a>
      <a href="https://paxtechnologyservices.com/privacy">Privacy Policy</a>
      <a href="https://paxtechnologyservices.com/terms">Terms and Conditions</a>
    </nav>
  </div>
</div></footer>"""


def sticky(medium: str, blurb: str) -> str:
    return f"""<aside class="sticky-cta" id="sticky-cta" aria-label="Checklist shortcut">
  <div class="wrap">
    <p>{blurb}</p>
    <a class="btn" href="{html.escape(checklist(medium), True)}">Get the free checklist</a>
  </div>
</aside>"""


def page(title, desc, path, body, jsonld, *, cta_medium="nav", noindex=False, sticky_medium="sticky", sticky_blurb="Free 9-page checklist and starter files.", current=""):
    canon = absurl(path if path != "/" else "/")
    og = absurl("/assets/" + bag.names["og.png"])
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    canon_tag = "" if noindex else f'<link rel="canonical" href="{html.escape(canon, True)}">'
    blocks = []
    hashes = []
    for block in (jsonld if isinstance(jsonld, list) else [jsonld]):
        if isinstance(block, dict) and "@context" not in block:
            block = dict(block)
            block["@context"] = "https://schema.org"
        raw = json.dumps(block, ensure_ascii=False, separators=(",", ":"))
        hashes.append(sha256_csp(raw))
        blocks.append('<script type="application/ld+json">%s</script>' % raw)
    csp = (
        "default-src 'none'; base-uri 'self'; form-action 'none'; "
        "script-src 'self' {shas}; style-src 'self'; img-src 'self' data:; "
        "font-src 'self'; manifest-src 'self'; connect-src 'none'; frame-src 'none'; object-src 'none'; "
        "upgrade-insecure-requests"
    ).format(shas=" ".join("'%s'" % h for h in hashes))
    css = bag.url("site.css")
    js = bag.url("site.js")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{verification_metas()}
{robots}
{canon_tag}
<link rel="alternate" type="application/atom+xml" title="PTS security notes" href="{html.escape(absurl('/feed.xml'), True)}">
<meta name="theme-color" content="#082B66">
<meta name="color-scheme" content="dark">
<meta name="author" content="PTS">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="{csp.replace(chr(38), "&amp;")}">
<meta property="og:type" content="{'article' if path.startswith('/articles/') else 'website'}">
<meta property="og:site_name" content="PTS security notes">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{html.escape(canon, True)}">
<meta property="og:image" content="{html.escape(og, True)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@paxtechservices">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{html.escape(og, True)}">
<link rel="icon" href="{u('favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{u('favicon.ico')}" sizes="any">
<link rel="icon" href="{u('favicon-32.png')}" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{u('apple-touch-icon.png')}">
<link rel="manifest" href="{u('site.webmanifest')}">
<link rel="stylesheet" href="{html.escape(css, True)}" {bag.sri_attr('site.css')}>
{''.join(blocks)}
</head>
<body>
{nav(current, cta_medium)}
{body}
{footer()}
{sticky(sticky_medium, sticky_blurb)}
<script src="{html.escape(js, True)}" defer {bag.sri_attr('site.js')}></script>
</body>
</html>
"""


TERM = """$ ./inventory.sh
== Who is the agent? ==
dev
/Users/dev/project

== Env variable NAMES that look like secrets ==
AWS_ACCESS_KEY_ID
OPENAI_API_KEY
DATABASE_URL

== Logged-in accounts ==
arn:aws:iam::123456789012:user/dev
github.com as dev-user

== Key files present ==
~/.ssh   ~/.aws   .env

== MCP config files ==
found: .cursor/mcp.json
"""

FAQS = [
    ("What is an agent blast radius?",
     "It is everything your coding agent can reach because it inherits your user account and terminal: files, environment variables, cloud logins, MCP servers and the commands it can run."),
    ("Does a deny list stop every leak?",
     "No. Official Claude Code docs say deny rules are not a complete block. Cursor ignore files do not block the terminal or MCP tools. Use a sandbox as well, and keep skip-all-prompts modes off on any machine that holds real keys."),
    ("Do I have to give you my email on this site?",
     "No. This site has no forms, cookies or trackers. The free checklist is on Gumroad, which handles the download."),
    ("Is this affiliated with Anthropic, OpenAI or Cursor?",
     "No. PTS publishes independent security notes. We link official docs so you can check setting names yourself."),
    ("What is Ship It Safe?",
     "A course from PTS that launches December 15. The free checklist is the first step, and the place to start if you want to hear when the course is live."),
    ("Will the starter files work on my machine?",
     "They are small templates and a bash inventory script. Read them first, then test on a non-production project. Check the vendor docs for your tool version."),
]


def home(posts: list[dict]) -> str:
    cards = []
    for p in posts:
        cards.append(
            f"""<a class="card reveal" href="{u('articles', p['slug'] + '.html')}">
            <h3>{html.escape(p['title'])}</h3>
            <p>{html.escape(p['description'])}</p>
            <span class="more">Read the guide</span>
            </a>"""
        )
    faqs = "".join(
        f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>"
        for q, a in FAQS
    )
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQS
        ],
    }
    site_ld = {
        "@context": "https://schema.org",
        "@graph": [
            org_ld(),
            {
                "@type": "WebSite",
                "@id": absurl("/#website"),
                "name": "PTS security notes",
                "url": absurl("/"),
                "description": "Plain-English guides for people building with AI coding agents.",
                "publisher": {"@id": absurl("/#org")},
            },
            {
                "@type": "WebPage",
                "@id": absurl("/#home"),
                "url": absurl("/"),
                "name": "See what your coding agent can reach",
                "isPartOf": {"@id": absurl("/#website")},
            },
        ],
    }
    term_attr = html.escape(TERM, quote=True)
    body = f"""<main id="main">
<section class="hero has-watermark" aria-label="Introduction">
  <canvas id="hero-canvas" class="hero-canvas" aria-hidden="true"></canvas>
  {brand_watermark("left", kind="hero")}
  <div class="wrap">
    <div>
      <p class="eyebrow">Free checklist from PTS</p>
      <h1>See what your coding agent can reach</h1>
      <p class="lead">Your agent uses the same terminal you do. If you can open .env, push to main or talk to production, so can the agent. Map that in 15 minutes, then shrink it.</p>
      <div class="actions">
        <a class="btn" href="{html.escape(checklist('home-hero'), True)}">Get the free checklist</a>
        <a class="btn btn-ghost" href="#check">Try the 1-minute self-check</a>
      </div>
      <p class="trust"><strong>A 9-page worksheet and starter files.</strong> No card required. Official docs last checked {CHECKED}.</p>
    </div>
    <div class="hero-visual">
      <a href="{html.escape(checklist('home-hero-image'), True)}">{picture_eager('checklist-mockup', 'Cover of the free Agent Blast Radius Checklist from PTS, showing the title and the first page of the worksheet.')}</a>
      <p class="hero-caption">The free 9-page checklist, including a worksheet you can fill in.</p>
    </div>
  </div>
</section>

<section class="proof" id="proof">
  <div class="wrap">
    <div class="proof-intro">
      <p class="proof-kicker">In the open</p>
      <h2>Documented cases, not stories we made up</h2>
    </div>
    <div class="proof-grid">
      <article class="proof-card reveal">
        <p>Researchers audited 200 publicly deployed apps built with Claude Code and Lovable. 91% had at least one vulnerability.</p>
        <span class="src"><a href="https://arxiv.org/abs/2606.23130">arXiv 2606.23130</a></span>
      </article>
      <article class="proof-card reveal">
        <p>Apiiro found more than 100,000 Claude Code settings.local.json files in public GitHub repos. About 1,100 held secrets.</p>
        <span class="src"><a href="https://arstechnica.com/ai/2026/11/claude-code-settings-files-expose-thousands-of-secrets-on-github/">Ars Technica, Nov 9, 2026</a></span>
      </article>
      <article class="proof-card reveal">
        <p>One developer reported an agent running drizzle-kit push --force against a production database and wiping its tables.</p>
        <span class="src"><a href="https://github.com/anthropics/claude-code/issues/27063">claude-code issue 27063</a></span>
      </article>
    </div>
  </div>
</section>

<section class="block" id="get">
  <div class="wrap">
    <p class="kicker">What you get</p>
    <h2 class="reveal">A worksheet, plus files you can actually use</h2>
    <p class="lede reveal">The checklist is free. It is a 9-page PDF with a fill-in worksheet, and the same starter files that live in the open-source repo.</p>
    <div class="bento">
      <div class="tile tile-lg reveal">
        {picture('checklist-cover', 'Wide cover for the Agent Blast Radius Checklist, with a preview of the worksheet on the right.')}
        <div class="btn-row"><a class="btn" href="{html.escape(checklist('home-includes'), True)}">Download the free checklist</a>
        <a class="btn btn-ghost" href="{REPO}">View the starter repo</a></div>
      </div>
      <div class="tile tile-sm reveal">
        <h3>Inside the files</h3>
        <ul>
          <li>A printable inventory worksheet so you write down every account and role</li>
          <li>inventory.sh, which prints names and identities only</li>
          <li>A starter .claude/settings.json with deny, ask, sandbox and bypass disabled</li>
          <li>A starter Codex config.toml with workspace-write, approval on request and network off</li>
          <li>A gitignore block so local agent settings stay out of git</li>
        </ul>
      </div>
      <div class="tile mini reveal">
        <h3>Who it is for</h3>
        <p>People running Claude Code, Codex or Cursor on a machine that also holds real keys, cloud logins or production access.</p>
      </div>
      <div class="tile mini reveal">
        <h3>Who it is not for</h3>
        <p>Anyone looking for a buy or sell call, or for a tool that promises a complete wall around an agent. A deny list is a seatbelt, not a wall.</p>
      </div>
      <div class="tile mini reveal">
        <h3>Built for tools you already use</h3>
        <div class="tools"><span class="tool">Claude Code</span><span class="tool">Codex</span><span class="tool">Cursor</span></div>
        <p>Setting names are checked against official docs. Limits are called out in plain language.</p>
      </div>
    </div>
  </div>
</section>

<section class="block block-tight has-watermark" id="how">
  {brand_watermark("right", kind="how")}
  <div class="wrap">
    <p class="kicker">How to shrink it</p>
    <h2 class="reveal">Three moves, in order</h2>
    <div class="steps">
      <article class="step reveal"><span class="num">1</span><h3>Map what it can reach</h3><p>Run the inventory in the same terminal you use for the agent. It prints names and identities only, never secret values.</p></article>
      <article class="step reveal"><span class="num">2</span><h3>Keep secrets out of git</h3><p>Ignore .env files and .claude/settings.local.json today. Local approval files are how tokens end up in public repos.</p></article>
      <article class="step reveal"><span class="num">3</span><h3>Set a safe default</h3><p>Deny secret files, ask before risky commands, and turn the sandbox on. Recheck after every new MCP server or cloud login.</p></article>
    </div>
    <figure class="tile reveal term-frame" aria-label="Example inventory script output">
      <div class="code-bar"><span>inventory.sh · example output, names only</span></div>
      <pre id="term-output" tabindex="0" data-script="{term_attr}">{html.escape(TERM)}</pre>
    </figure>
  </div>
</section>

<section class="block band" id="check">
  <div class="wrap quiz-wrap">
    <p class="kicker">Self-check</p>
    <h2 class="reveal">How wide is your blast radius?</h2>
    <p class="lede reveal">Six yes or no questions. About one minute. You see the result here. The worksheet lives on Gumroad if you want the full pass.</p>
    <div class="quiz reveal" id="quiz">
      <div class="quiz-progress" aria-hidden="true"><div class="quiz-bar"></div></div>
      <p class="quiz-meta"></p>
      <p class="quiz-q"></p>
      <div class="quiz-actions">
        <button type="button" data-val="yes">Yes</button>
        <button type="button" data-val="no">No</button>
      </div>
      <div class="quiz-result">
        <p class="score-pill"></p>
        <p data-body></p>
        <ol data-steps></ol>
        <p><a class="btn" href="{html.escape(checklist('quiz'), True)}">Get the free checklist</a></p>
      </div>
      <p class="sr-only" data-live aria-live="polite"></p>
    </div>
  </div>
</section>

<section class="block" id="guides">
  <div class="wrap">
    <p class="kicker">Guides</p>
    <h2 class="reveal">Plain-English notes, with sources you can click</h2>
    <p class="lede reveal">How-to guidance, official doc links and the limits of each control. <a class="nowrap" href="{u('guides')}/">See all guides</a>.</p>
    <div class="cards">{''.join(cards)}</div>
  </div>
</section>

{aib_teaser('home') if AIB_LIVE else ''}
<section class="block band has-watermark" id="about">
  {brand_watermark("left", kind="about")}
  <div class="wrap split">
    <div class="reveal">
      <p class="kicker">About PTS</p>
      <h2>IT consulting and security since 2017</h2>
      <p>PTS is an IT consulting and advisory business running since 2017. The work covers cloud, managed services and security, and helping teams adopt AI and web3 safely.</p>
      <p>These notes come from that same practice: plain language, official docs, and no invented stats or testimonials. On X the handle is <a href="{X_URL}">@paxtechservices</a>. The store is on <a href="{html.escape(store('about'), True)}">Gumroad</a>.</p>
    </div>
    <div class="panel reveal">
      <h3>Coming December 15: Ship It Safe</h3>
      {picture_eager('ship-it-safe-cover', 'Cover for Ship It Safe, a course from PTS on security for AI coding agents.')}
      <p>The full course launches December 15. Get the free checklist now. That is the best way to hear when it is live. No waitlist form on this site.</p>
      <p><a class="btn" href="{html.escape(checklist('course-teaser'), True)}">Get the free checklist</a></p>
    </div>
  </div>
</section>

<section class="block" id="more">
  <div class="wrap split">
    <div class="panel reveal">
      <h3>If you are protecting a wallet, not a terminal</h3>
      {picture_eager('dont-get-drained-cover', "Cover of Don't Get Drained, a free PTS guide to common crypto scam patterns.")}
      <p><a href="{html.escape(dgd('related'), True)}">Don&apos;t Get Drained</a> is a free guide to wallet and scam-link safety. More tools live on the <a href="{html.escape(store('related'), True)}">PTS store</a>.</p>
      <p><a class="btn btn-ghost" href="{html.escape(BUNDLE_FREE, True)}">Get both free guides in one checkout</a></p>
    </div>
    <div class="reveal">
      <p class="kicker">FAQ</p>
      <h2>Short answers</h2>
      <div class="faq">{faqs}</div>
    </div>
  </div>
</section>
</main>
"""
    return page(
        "See what your coding agent can reach | PTS security notes",
        "Map what Claude Code, Codex or Cursor can reach on your machine, then shrink it with a free checklist, starter files and a 1-minute self-check.",
        "/",
        body,
        [site_ld, faq_ld],
        cta_medium="home-nav",
        sticky_medium="home-sticky",
        sticky_blurb="Free 9-page checklist, worksheet and starter files.",
        current="home",
    )


def guides_page(posts: list[dict]) -> str:
    cards = "".join(
        f"""<a class="card reveal" href="{u('articles', p['slug'] + '.html')}">
        <p class="kicker">{html.escape(p['date'])}</p>
        <h3>{html.escape(p['title'])}</h3>
        <p>{html.escape(p['description'])}</p>
        <span class="more">Read the guide</span>
        </a>"""
        for p in posts
    )
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Guides">
  {brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{u('/')}">PTS security notes</a> / Guides</p>
    <h1>Guides</h1>
    <p class="lede">Plain-English notes on AI coding agent security. Official docs, named limits, no invented stats.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap"><h2 class="sr-only">All guides</h2><div class="cards">{cards}</div></div></section>
  {aib_teaser('guides') if AIB_LIVE else ''}
</main>"""
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": absurl("/guides/")},
        ],
    }
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Guides",
        "url": absurl("/guides/"),
        "isPartOf": {"@id": absurl("/#website")},
    }
    return page(
        "Guides | PTS security notes",
        "Plain-English guides on Claude Code, Codex and Cursor security, with official docs and named limits.",
        "/guides/",
        body,
        [collection, crumbs],
        cta_medium="guides-nav",
        sticky_medium="guides-sticky",
        current="guides",
    )


def article_page(post: dict, posts: list[dict]) -> str:
    body_html, toc = md(post["body"])
    toc_html = ""
    if toc:
        items = "".join(f'<li><a href="#{hid}">{html.escape(title)}</a></li>' for hid, title in toc)
        toc_html = f'<nav class="toc" aria-label="On this page"><h2>On this page</h2><ol>{items}</ol></nav>'
    others = [p for p in posts if p["slug"] != post["slug"]]
    wanted = [x.strip() for x in post.get("related", "").split(",") if x.strip()]
    if wanted:
        by_slug = {p["slug"]: p for p in others}
        others = [by_slug[x] for x in wanted if x in by_slug]
    others = others[:4]
    rel = "".join(
        f'<a class="card reveal" href="{u("articles", p["slug"] + ".html")}"><h3>{html.escape(p["title"])}</h3><p>{html.escape(p["description"])}</p><span class="more">Read the guide</span></a>'
        for p in others
    )
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "dateModified": post["updated"],
        "mainEntityOfPage": absurl(post["path"]),
        "image": absurl("/assets/" + bag.names["og.png"]),
        "author": {"@type": "Organization", "name": "PTS", "@id": absurl("/#org")},
        "publisher": org_ld(),
        "inLanguage": "en",
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "Guides", "item": absurl("/guides/")},
            {"@type": "ListItem", "position": 3, "name": post["title"], "item": absurl(post["path"])},
        ],
    }
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Article header">
  {brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero">
    <p class="crumb"><a href="{u('/')}">PTS security notes</a> / <a href="{u('guides')}/">Guides</a></p>
    <h1>{html.escape(post['title'])}</h1>
    <p class="meta">By {html.escape(post['author'])} · Published {html.escape(post['date'])} · Updated {html.escape(post['updated'])} · Docs checked {CHECKED}</p>
    {toc_html}
  </div>
  </section>
  <article class="prose wrap-narrow">{body_html}</article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>Get the free checklist</h2>
      <p>A 9-page worksheet plus starter files for Claude Code and Codex. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(checklist('article-box'), True)}">Get the free checklist</a></p>
      <p class="fine">Or <a href="{html.escape(BUNDLE_FREE, True)}">get both free guides in one checkout</a>.</p>
    </div>
    {aib_article_box() if AIB_LIVE else ''}
    <h2>Keep reading</h2>
    <div class="related">{rel}</div>
  </div>
</main>"""
    return page(
        f"{post['title']} | PTS",
        post["description"],
        post["path"],
        body,
        [article_ld, crumbs],
        cta_medium="article-nav",
        sticky_medium="article-sticky",
        sticky_blurb="Take the inventory with the free checklist.",
        current="guides",
    )


def aib_card(g, medium: str) -> str:
    n, title, sub, slug = g
    return f"""<a class="card aib-card reveal" href="{html.escape(aib_url(slug, medium), True)}">
        {picture('aib-' + n, 'Cover of PTS guide ' + n + ': ' + title)}
        <p class="kicker">Guide {n} · $12 PDF</p>
        <h3>{html.escape(title)}</h3>
        <p>{html.escape(sub[0].upper() + sub[1:])}.</p>
        <span class="more">See the guide</span>
        </a>"""


def aib_teaser(medium: str) -> str:
    picks = [g for g in AIB if g[0] in ("01", "07", "10")]
    return f"""<section class="block" id="ai-blockchain">
  <div class="wrap">
    <p class="kicker">New: AI + blockchain</p>
    <h2 class="reveal">Start with the free map</h2>
    <p class="lede reveal">Ten topics in 10 minutes, plus one thing to try for each. Then ten deeper PDF guides if you want the checklists and the sources. <a class="nowrap" href="{html.escape(map_url(medium + '-teaser-map'), True)}">Get the free map</a>. <a class="nowrap" href="{u('ai-blockchain')}/">See all ten guides</a>.</p>
    <div class="cards">
      <a class="card aib-card reveal" href="{html.escape(map_url(medium + '-teaser-map'), True)}">
        {picture('aib-map', 'Cover of The AI + Blockchain Map, a free PTS starter guide.')}
        <p class="kicker">Free starter · pay what you want</p>
        <h3>The AI + Blockchain Map</h3>
        <p>10 topics in 10 minutes, plus one thing to try for each.</p>
        <span class="more">Get the free map</span>
      </a>
      {''.join(aib_card(g, medium + '-teaser') for g in picks)}
    </div>
  </div>
</section>"""


def aib_article_box() -> str:
    g = [x for x in AIB if x[0] == "10"][0]
    return f"""<div class="cta-box aib-box reveal">
      <p class="kicker">Related guide</p>
      <h2>When your agent holds keys</h2>
      <p>If your agent can sign transactions, spend from a wallet or hold API tokens, the blast radius gets real. Guide 10 is the plain-English playbook: session keys, limits outside the model, and a 15-point checklist.</p>
      <p><a class="btn btn-ghost" href="{html.escape(aib_url(g[3], 'article-related'), True)}">See Agent Security When Agents Hold Keys</a> <a class="nowrap" href="{html.escape(map_url('article-related'), True)}">Start with the free map</a> <a class="nowrap" href="{u('ai-blockchain')}/">All ten AI + blockchain guides</a></p>
    </div>"""


def aib_page() -> str:
    cards = "".join(aib_card(g, "aib-page") for g in AIB)
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="AI and blockchain guides">
  {brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{u('/')}">PTS security notes</a> / AI + blockchain guides</p>
    <h1>AI + blockchain guides</h1>
    <p class="lede">Start with the free map: 10 topics in 10 minutes, plus one thing to try for each. Then go deeper with ten plain-English PDF guides on agent payments, identity, compute, provenance, zkML, oracles, drainer defense, tokenized assets, AI marketplaces and agent key security. Real projects, public sources, a checklist in every guide. Educational, not financial advice.</p>
    <p><a class="btn" href="{html.escape(map_url('aib-page'), True)}">Get the free map</a> <a class="btn btn-ghost" href="#aib-guides">See the full guides</a> <a class="btn btn-ghost" href="{html.escape(bundle_url('aib-page-hero'), True)}">Get all 10 for $39</a></p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    <div class="cards" style="margin-bottom:2rem">
      <a class="card aib-card reveal" href="{html.escape(map_url('aib-page'), True)}">
        {picture('aib-map', 'Cover of The AI + Blockchain Map, a free PTS starter guide.')}
        <p class="kicker">Free starter · pay what you want</p>
        <h3>The AI + Blockchain Map</h3>
        <p>10 topics in 10 minutes, plus one thing to try for each. A plain-English snapshot, one action, and a link to the full guide.</p>
        <span class="more">Get the free map</span>
      </a>
    </div>
    <h2 id="aib-guides">The full guides</h2>
    <div class="cards">{cards}</div>
  </div></section>
  <section class="block block-tight"><div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>The full set: $39 for all 10</h2>
      <p>Each guide is $12 on its own. The bundle has all ten for about the price of three. Every guide has a short version, how it works, the main real projects, use cases, risks, a security checklist, a glossary and a source list. 30-day refund on Gumroad.</p>
      <p>{picture('aib-bundle', 'PTS AI + blockchain guides bundle cover')}</p>
      <p><a class="btn" href="{html.escape(bundle_url('aib-page-box'), True)}">Get the bundle</a></p>
      <p class="fine">Educational, not financial advice. No price talk and no token picks, in any guide.</p>
    </div>
  </div></section>
</main>"""
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "AI + blockchain guides", "item": absurl("/ai-blockchain/")},
        ],
    }
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "PTS AI + blockchain guides",
        "url": absurl("/ai-blockchain/"),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": g[1], "url": f"{STORE}/l/{g[3]}"} for i, g in enumerate(AIB)
        ],
    }
    return page(
        "AI + blockchain guides | PTS",
        "Start with the free AI + Blockchain Map, then ten plain-English guides on AI agents with wallets, onchain identity, decentralized compute, deepfake defense, zkML, oracles, drainer detection, tokenized assets, AI marketplaces and agent key security.",
        "/ai-blockchain/",
        body,
        [items, crumbs],
        cta_medium="aib-nav",
        sticky_medium="aib-sticky",
        current="aib",
    )


def not_found() -> str:
    body = f"""<main id="main" class="notfound">
  <div class="wrap-narrow">
    <p class="eyebrow">404</p>
    <h1>That page is not here</h1>
    <p>It may have moved, or the link might be off. The guides and the free checklist are a click away.</p>
    <p><a class="btn" href="{u('/')}">Back to PTS security notes</a>
    <a class="btn btn-ghost" href="{html.escape(checklist('404'), True)}">Get the free checklist</a></p>
  </div>
</main>"""
    return page(
        "Page not found | PTS security notes",
        "This page does not exist. Head back to PTS security notes or get the free Agent Blast Radius Checklist.",
        "/404.html",
        body,
        {"@context": "https://schema.org", "@type": "WebPage", "name": "Page not found", "url": absurl("/404.html")},
        cta_medium="404-nav",
        noindex=True,
        sticky_medium="404-sticky",
        sticky_blurb="Looking for the free checklist?",
    )


def write_static() -> None:
    if OUT.exists():
        for child in OUT.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    key_file = ROOT / "indexnow.key"
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        (OUT / f"{key}.txt").write_text(key + "\n", encoding="utf-8")
    host = urlparse(BASE).hostname or "agents.paxtechnologyservices.com"
    (OUT / "CNAME").write_text(host + "\n", encoding="utf-8")
    ASSETS.mkdir(parents=True, exist_ok=True)

    font_map = {}
    for font in (STATIC / "fonts").glob("*.woff2"):
        bag.add(font, font.name)
        font_map[font.name] = bag.names[font.name]

    css = (STATIC / "css" / "site.css").read_text(encoding="utf-8")
    for name, hashed in font_map.items():
        css = css.replace(f'url("../fonts/{name}")', f'url("{hashed}")')
    css_min = minify_css(css)
    tmp_css = Path("/tmp/pts-site.css")
    tmp_css.write_text(css_min, encoding="utf-8")
    bag.add(tmp_css, "site.css")

    js_min = minify_js((STATIC / "js" / "site.js").read_text(encoding="utf-8"))
    tmp_js = Path("/tmp/pts-site.js")
    tmp_js.write_text(js_min, encoding="utf-8")
    bag.add(tmp_js, "site.js")

    img_dir = STATIC / "img"
    for img in img_dir.iterdir():
        if img.suffix.lower() in {".png", ".webp", ".ico", ".svg", ".jpg"}:
            bag.add(img, img.name)

    for name in ("favicon.ico", "favicon.svg", "favicon-32.png", "favicon-16.png", "apple-touch-icon.png"):
        src = img_dir / name
        if src.exists():
            shutil.copy2(src, OUT / name)


def write_meta(posts: list[dict]) -> None:
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {absurl('/sitemap.xml')}\n", encoding="utf-8")
    newest = max(p["updated"] for p in posts)
    urls = [("/", "1.0", newest), ("/guides/", "0.9", newest)] + ([("/ai-blockchain/", "0.9", AIB_DATE)] if AIB_LIVE else []) + [(p["path"], "0.8", p["updated"]) for p in posts]
    parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, pri, mod in urls:
        loc = absurl(path if path != "/" else "/")
        parts.append(
            f"<url><loc>{html.escape(loc)}</loc><lastmod>{mod}</lastmod><changefreq>weekly</changefreq><priority>{pri}</priority></url>"
        )
    parts.append("</urlset>\n")
    (OUT / "sitemap.xml").write_text("".join(parts), encoding="utf-8")
    entries = "".join(
        "<entry><title>%s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(p["title"]), html.escape(absurl(p["path"]), True), html.escape(absurl(p["path"])), p["updated"], p["date"], html.escape(p["description"]))
        for p in posts
    )
    if AIB_LIVE:
        entries = (
            "<entry><title>AI + blockchain guides: start with the free map</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
            "<author><name>PTS</name></author><summary>A free 10-topic starter map, plus ten guides on agent payments, onchain identity, decentralized compute, provenance, zkML, oracles, drainer detection, tokenized assets, AI marketplaces and agent key security.</summary></entry>"
            % (html.escape(absurl("/ai-blockchain/"), True), html.escape(absurl("/ai-blockchain/")), AIB_DATE, AIB_DATE)
        ) + entries
        newest = max(newest, AIB_DATE)
    feed = (
        '<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
        "<title>PTS security notes</title><subtitle>Plain-English guides on AI coding agent security</subtitle>"
        '<link href="%s" rel="self"/><link href="%s"/><id>%s</id><updated>%sT00:00:00Z</updated>%s</feed>\n'
        % (html.escape(absurl("/feed.xml"), True), html.escape(absurl("/"), True), html.escape(absurl("/")), newest, entries)
    )
    (OUT / "feed.xml").write_text(feed, encoding="utf-8")
    lines = ["# PTS security notes", "", "> Plain-English guides on keeping Claude Code, Codex and Cursor from reaching more than they should. Official docs, named limits, no invented stats. Made by PTS.", "", "## Guides", ""]
    lines += ["- [%s](%s): %s" % (p["title"], absurl(p["path"]), p["description"]) for p in posts]
    if AIB_LIVE:
        lines += ["", "## AI + blockchain guides (Gumroad)", "", "- [The AI + Blockchain Map (free)](%s): 10 topics in 10 minutes, plus one thing to try for each" % MAP, "- [All ten guides](%s): overview page" % absurl("/ai-blockchain/")]
        lines += ["- [%s](%s/l/%s): %s" % (g[1], STORE, g[3], g[2]) for g in AIB]
        lines += ["- [Bundle of all 10](%s/l/%s): all ten PDFs for $39" % (STORE, AIB_BUNDLE)]
    lines += ["", "## Optional", "", "- [Free checklist and starter files (open source)](%s)" % REPO, ""]
    (OUT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    (OUT / "humans.txt").write_text(
        "/* TEAM */\nPTS\nX: https://x.com/paxtechservices\nStore: https://paxtechservices.gumroad.com\n\n"
        "/* SITE */\nStandards: HTML5, CSS3\nComponents: vanilla JS, no third-party scripts\nLanguage: English\n",
        encoding="utf-8",
    )
    well = OUT / ".well-known"
    well.mkdir(exist_ok=True)
    (well / "security.txt").write_text(
        "Contact: https://x.com/paxtechservices\n"
        "Expires: 2027-12-03T00:00:00.000Z\n"
        "Preferred-Languages: en\n"
        "Canonical: %s\n" % absurl("/.well-known/security.txt"),
        encoding="utf-8",
    )
    icons = []
    for name, size in (("icon-192.png", 192), ("icon-512.png", 512), ("favicon-32.png", 32)):
        if name in bag.names:
            icons.append(
                {"src": u("assets", bag.names[name]), "sizes": f"{size}x{size}", "type": "image/png"}
            )
    manifest = {
        "name": "PTS security notes",
        "short_name": "PTS notes",
        "start_url": u("/") or "/",
        "scope": (PREFIX or "") + "/",
        "display": "browser",
        "background_color": "#061018",
        "theme_color": "#082B66",
        "icons": icons,
    }
    (OUT / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    write_static()
    posts = load_posts()
    (OUT / "index.html").write_text(home(posts), encoding="utf-8")
    (OUT / "guides").mkdir(exist_ok=True)
    (OUT / "guides" / "index.html").write_text(guides_page(posts), encoding="utf-8")
    (OUT / "articles").mkdir(exist_ok=True)
    for p in posts:
        (OUT / "articles" / f"{p['slug']}.html").write_text(article_page(p, posts), encoding="utf-8")
    if AIB_LIVE:
        (OUT / "ai-blockchain").mkdir(exist_ok=True)
        (OUT / "ai-blockchain" / "index.html").write_text(aib_page(), encoding="utf-8")
    (OUT / "404.html").write_text(not_found(), encoding="utf-8")
    write_meta(posts)
    print("built", len(posts), "articles ->", OUT, "BASE=", BASE, "PREFIX=", PREFIX)


if __name__ == "__main__":
    main()

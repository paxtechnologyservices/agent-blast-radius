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
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

import gen_pages
import i18n_pages
import research_pages
import seo_pages
import mcp_pages
import n8n_pages  # noqa: E402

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


# Free in-browser tools (100% client-side JS, nothing uploaded).
TOOLS_DATE = "2026-12-05"
TOOLS_CHECKED = "December 5, 2026"
SUBSTACK = "https://paxtechservices.substack.com"
CC_DOCS = "https://code.claude.com/docs/en"
TOOLS = [
    {
        "slug": "mcp-tool-diff",
        "name": "MCP tool-list diff checker",
        "campaign": "tool-mcp-diff",
        "js": "mcp-diff.js",
        "blurb": "Paste two tools/list results. See what is new, removed or changed, down to a flipped readOnlyHint.",
        "desc": "Free MCP tool-list diff checker. Paste two tools/list results or a lockfile and see new, removed and changed tools, including annotations like readOnlyHint. Runs in your browser.",
        "offer": "checklist",
    },
    {
        "slug": "claude-code-settings-scanner",
        "name": "Claude Code settings scanner",
        "campaign": "tool-settings-scanner",
        "js": "settings-scan.js",
        "blurb": "Paste settings.json or settings.local.json. Flags wide allow rules, saved secrets and missing guardrails.",
        "desc": "Free Claude Code settings scanner. Paste settings.json or settings.local.json to flag risky allow rules, secrets, and missing deny rules, with safer rules to add. Runs in your browser.",
        "offer": "checklist",
    },
    {
        "slug": "bitcoin-script-type-checker",
        "name": "Bitcoin script-type checker",
        "campaign": "tool-bitcoin-script",
        "js": "btc-script.js",
        "blurb": "Paste a scriptPubKey or an address. See the output type and whether a public key is on-chain.",
        "desc": "Free Bitcoin script-type checker. Paste a scriptPubKey hex or an address to see if it is P2PK, P2PKH, P2SH, P2WPKH, P2WSH or P2TR and whether the public key is exposed. Runs in your browser.",
        "offer": "dgd",
    },
]


# Config generators sit after the scanner and before the Bitcoin checker.
TOOLS[2:2] = gen_pages.TOOLS_EXTRA


def tool_path(t) -> str:
    return f"/tools/{t['slug']}/"


def tool_href(t) -> str:
    return u("tools", t["slug"]) + "/"


def tool_offer_url(t, medium: str = "tool-page") -> str:
    base = DGD if t["offer"] == "dgd" else CHECKLIST
    return f"{base}?utm_source=site&utm_medium={medium}&utm_campaign={t['campaign']}"


def tool_offer(t, medium: str):
    """(url, button label, sticky blurb) for the free item matched to this tool."""
    if t["offer"] == "dgd":
        return (tool_offer_url(t, medium), "Get Don't Get Drained, free", "Free guide to wallet and scam-link safety.")
    return (tool_offer_url(t, medium), "Get the free checklist", "Free 9-page checklist and starter files.")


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


def ship_it_safe(medium: str, team: bool = False) -> str:
    slug = "ship-it-safe-team" if team else "ship-it-safe"
    return f"{STORE}/l/{slug}?utm_source=site&utm_medium={medium}&utm_campaign=ship-it-safe"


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
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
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
                '<pre tabindex="0"><code class="lang-%s">%s</code></pre></div>' % (lang or "code", lang, code)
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


def nav(current: str, cta_medium: str, offer=None) -> str:
    cta_url, cta_label = (offer[0], offer[1]) if offer else (checklist(cta_medium), "Get the free checklist")
    def item(href, label, key):
        aria = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{aria}>{label}</a>'

    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap bar">
  <a class="logo" href="{u('/')}" aria-label="PTS security notes home">{brand_logo()}</a>
  <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="Open menu"><span></span></button>
  <nav class="nav-links" id="site-nav" aria-label="Primary">
    {item(u('guides') + '/', 'Guides', 'guides')}
    {item(u('tools') + '/', 'Tools', 'tools')}
    {item(u('questions') + '/', 'Questions', 'questions')}
    {item(u('mcp-servers') + '/', 'MCP servers', 'mcp-servers')}
    {item(u('ai-blockchain') + '/', 'AI + blockchain', 'aib') if AIB_LIVE else ''}
    {item(u('/') + '#check', 'Self-check', 'check')}
    {item(u('/') + '#about', 'About', 'about')}
    <a class="btn" href="{html.escape(cta_url, True)}">{html.escape(cta_label)}</a>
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
      <a href="{u('tools')}/">Free tools</a>
      <a href="{u('questions')}/">Questions</a>
      <a href="{u('mcp-servers')}/">MCP servers</a>
      <a href="{u('glossary')}/">Glossary</a>
      <a href="{u('research')}/">Research</a>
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


def sticky(medium: str, blurb: str, offer=None) -> str:
    url, label = (offer[0], offer[1]) if offer else (checklist(medium), "Get the free checklist")
    return f"""<aside class="sticky-cta" id="sticky-cta" aria-label="Free guide shortcut">
  <div class="wrap">
    <p>{blurb}</p>
    <a class="btn" href="{html.escape(url, True)}">{html.escape(label)}</a>
  </div>
</aside>"""


def page(title, desc, path, body, jsonld, *, cta_medium="nav", noindex=False, sticky_medium="sticky", sticky_blurb="Free 9-page checklist and starter files.", current="", offer=None, extra_js=(), lang="en", alternates=None, chrome=None, og_type=None, og_image=None, og_size=(1200, 630)):
    canon = absurl(path if path != "/" else "/")
    B = sys.modules[__name__]
    if alternates is None and lang == "en":
        alternates = i18n_pages.alternates_for(B, path)
    hreflang_tags = i18n_pages.hreflang_tags(alternates)
    locale_meta = i18n_pages.locale_meta(lang)
    og = absurl(og_image) if og_image else absurl("/assets/" + bag.names["og.png"])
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
        "font-src 'self'; manifest-src 'self'; connect-src {connect}; frame-src 'none'; object-src 'none'; "
        "upgrade-insecure-requests"
    ).format(shas=" ".join("'%s'" % h for h in hashes), connect="'none'" if extra_js else "'self'")
    css = bag.url("site.css")
    js = bag.url("site.js")
    extra_scripts = "\n".join(
        f'<script src="{html.escape(bag.url(name), True)}" defer {bag.sri_attr(name)}></script>' for name in extra_js
    )
    return f"""<!DOCTYPE html>
<html lang="{i18n_pages.HREFLANG.get(lang, lang)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{verification_metas()}
{robots}
{canon_tag}
{hreflang_tags}
<link rel="alternate" type="application/atom+xml" title="PTS security notes" href="{html.escape(absurl('/feed.xml'), True)}">
<meta name="theme-color" content="#082B66">
<meta name="color-scheme" content="dark">
<meta name="author" content="PTS">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta http-equiv="Content-Security-Policy" content="{csp.replace(chr(38), "&amp;")}">
<meta property="og:type" content="{og_type or ('article' if path.startswith('/articles/') else 'website')}">{locale_meta}
<meta property="og:site_name" content="PTS security notes">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{html.escape(canon, True)}">
<meta property="og:image" content="{html.escape(og, True)}">
<meta property="og:image:width" content="{og_size[0]}">
<meta property="og:image:height" content="{og_size[1]}">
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
{chrome['nav'] if chrome else i18n_pages.add_switcher(B, nav(current, cta_medium, offer), path)}
{body}
{chrome['footer'] if chrome else i18n_pages.add_footer_langs(B, footer())}
{chrome['sticky'] if chrome else sticky(sticky_medium, sticky_blurb, offer)}
<script src="{html.escape(js, True)}" defer {bag.sri_attr('site.js')}></script>
{extra_scripts}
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
     "A course from PTS on securing AI coding agents, now live on Gumroad: [Solo edition](https://paxtechservices.gumroad.com/l/ship-it-safe?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe) and [Team edition](https://paxtechservices.gumroad.com/l/ship-it-safe-team?utm_source=site&utm_medium=faq&utm_campaign=ship-it-safe). The free checklist is Module 1 of the course."),
    ("Will the starter files work on my machine?",
     "They are small templates and a bash inventory script. Read them first, then test on a non-production project. Check the vendor docs for your tool version."),
]


_FAQ_LINK = re.compile(
    r"\[(?P<label>[^\]\n]+)\]\((?P<href>https://paxtechservices\.gumroad\.com/l/[A-Za-z0-9\-?=&;_.]+)\)"
    r"|(?P<url>https://paxtechservices\.gumroad\.com/l/[A-Za-z0-9\-]+(?:\?[^\s]*[^\s.,)])?)"
)


def faq_answer_text(answer: str) -> str:
    """FAQ answer as plain text for structured data: [label](url) becomes 'label (url)'."""
    return _FAQ_LINK.sub(lambda m: f"{m.group('label')} ({m.group('href')})" if m.group("href") else m.group("url"), answer)


def faq_answer_html(answer: str) -> str:
    """Escape a FAQ answer, then turn [label](url) links and plain Gumroad product URLs into links."""
    out, pos = [], 0
    for m in _FAQ_LINK.finditer(answer):
        out.append(html.escape(answer[pos:m.start()]))
        if m.group("href"):
            out.append(f'<a href="{html.escape(m.group("href"), True)}">{html.escape(m.group("label"))}</a>')
        else:
            url = html.escape(m.group("url"), True)
            out.append(f'<a href="{url}">{url}</a>')
        pos = m.end()
    out.append(html.escape(answer[pos:]))
    return "".join(out)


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
        f"<details><summary>{html.escape(q)}</summary><p>{faq_answer_html(a)}</p></details>"
        for q, a in FAQS
    )
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": faq_answer_text(a)}}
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

{tools_teaser('home')}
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
      <h3>Ship It Safe, a course from PTS</h3>
      {picture_eager('ship-it-safe-cover', 'Cover for Ship It Safe, a course from PTS on security for AI coding agents.')}
      <p>The full course is live on Gumroad in two editions: <a href="{html.escape(ship_it_safe('course-teaser'), True)}">Solo</a> and <a href="{html.escape(ship_it_safe('course-teaser', team=True), True)}">Team</a>. Start with the free checklist, which is Module 1.</p>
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
    post_image = post.get("image")
    article_img_url = absurl(post_image) if post_image else absurl("/assets/" + bag.names["og.png"])
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post["title"],
        "description": post["description"],
        "datePublished": post["date"],
        "dateModified": post["updated"],
        "mainEntityOfPage": absurl(post["path"]),
        "image": article_img_url,
        "author": {"@type": "Organization", "name": "PTS", "@id": absurl("/#org")},
        "publisher": org_ld(),
        "inLanguage": "en",
    }
    faq_entities = []
    if "## Frequently asked questions" in post["body"]:
        faq_sec = post["body"].split("## Frequently asked questions", 1)[1]
        faq_sec = re.split(r"^## ", faq_sec, maxsplit=1, flags=re.M)[0]
        for qblock in re.split(r"^### ", faq_sec, flags=re.M)[1:]:
            qlines = [ln.strip() for ln in qblock.strip().splitlines() if ln.strip()]
            if len(qlines) >= 2:
                qtext = qlines[0]
                atext = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", " ".join(qlines[1:])).replace("`", "")
                faq_entities.append({
                    "@type": "Question",
                    "name": qtext,
                    "acceptedAnswer": {"@type": "Answer", "text": atext},
                })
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
    <p class="meta">By {html.escape(post['author'])} · Published {html.escape(post['date'])} · Updated {html.escape(post['updated'])} · Docs checked {html.escape(post.get('checked', CHECKED))}</p>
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
    schemas = [article_ld, crumbs]
    if faq_entities:
        schemas.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": faq_entities})
    return page(
        f"{post['title']} | PTS",
        post["description"],
        post["path"],
        body,
        schemas,
        cta_medium="article-nav",
        sticky_medium="article-sticky",
        sticky_blurb="Take the inventory with the free checklist.",
        current="guides",
        og_image=post_image,
        og_size=(1280, 720) if post_image else (1200, 630),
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
    <h2>Start here</h2>
    <div class="cards cards-spaced">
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


PRIVACY = (
    '<div class="tool-privacy"><p><strong>Runs in your browser. Nothing is uploaded.</strong> '
    "What you paste stays on this page. It is not sent, stored or logged. "
    "The page's Content-Security-Policy blocks network requests from scripts, and you can confirm that in view source.</p></div>"
    '<noscript><p class="tool-noscript">This tool needs JavaScript. It never contacts a server, so turning scripts on for this page is safe.</p></noscript>'
)

DEVTO_MCP = "https://dev.to/paxtechnologyservices/you-approved-that-mcp-tool-how-would-you-know-if-it-changed-33ec"
DEVTO_APPROVALS = "https://dev.to/paxtechnologyservices/your-claude-code-approvals-can-hold-your-api-keys-check-your-repo-today-4g47"
DEVTO_BTC = "https://dev.to/paxtechnologyservices/is-bitcoin-freezing-satoshis-coins-what-the-draft-bips-say-down-to-the-script-level-5c41"
REPO_BLOB = REPO + "/blob/main/"

TOOL_UI = {
    "mcp-tool-diff": """
<div class="tool-shell">
  <div class="tool-grid">
    <div class="tool-field">
      <label class="tool-label" for="mcp-before">Before: the list you approved</label>
      <p class="tool-hint" id="mcp-before-hint">A lockfile from mcp_pin.py, or a tools/list result.</p>
      <textarea id="mcp-before" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-before-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
    <div class="tool-field">
      <label class="tool-label" for="mcp-after">After: the list you have now</label>
      <p class="tool-hint" id="mcp-after-hint">The same server, listed again today.</p>
      <textarea id="mcp-after" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="mcp-after-hint" placeholder='{"tools": [ ... ]}'></textarea>
    </div>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="mcp-run">Compare</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-example">Load an example</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-swap">Swap sides</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="mcp-clear">Clear</button>
  </div>
  <div id="mcp-result" class="tool-result" aria-live="polite"></div>
</div>""",
    "claude-code-settings-scanner": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="scan-input">Paste your settings file</label>
    <p class="tool-hint" id="scan-hint">The contents of .claude/settings.json, .claude/settings.local.json or ~/.claude/settings.json. Plain JSON only.</p>
    <textarea id="scan-input" class="tool-input" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="scan-hint" placeholder='{"permissions": {"allow": [ ... ]}}'></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="scan-run">Scan</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-example">Load an example</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="scan-clear">Clear</button>
  </div>
  <div id="scan-result" class="tool-result" aria-live="polite"></div>
</div>""",
    "bitcoin-script-type-checker": """
<div class="tool-shell">
  <div class="tool-field">
    <label class="tool-label" for="btc-input">scriptPubKey (hex) or a Bitcoin address</label>
    <p class="tool-hint" id="btc-hint">Never paste a private key or seed words. This tool refuses them, but no website needs them. Press Ctrl+Enter to check.</p>
    <textarea id="btc-input" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" aria-describedby="btc-hint" placeholder="76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"></textarea>
  </div>
  <div class="tool-actions">
    <button type="button" class="tool-btn" id="btc-run">Check</button>
    <button type="button" class="tool-btn tool-btn-quiet" id="btc-clear">Clear</button>
  </div>
  <p class="tool-hint" id="btc-examples-label">Try an example:</p>
  <div class="tool-examples" id="btc-examples" role="group" aria-labelledby="btc-examples-label"></div>
  <div id="btc-result" class="tool-result" aria-live="polite"></div>
</div>""",
}

TOOL_COPY = {
    "mcp-tool-diff": {
        "lede": "Approved an MCP server last month? Paste the list you approved and the list it advertises now. You see what is new, what is gone and what changed, including a flipped readOnlyHint.",
        "how": [
            "Get the list you approved. If you pinned it with <a href=\"%(pin)s\"><code>mcp_pin.py</code></a>, that lockfile works as is. Otherwise copy the JSON result of a <code>tools/list</code> call from your MCP inspector or client logs.",
            "Get the list the server advertises today, the same way.",
            "Paste the first into <strong>Before</strong> and the second into <strong>After</strong>, then press <strong>Compare</strong>.",
            "Read every <strong>NEW</strong>, <strong>REMOVED</strong> and <strong>CHANGED</strong> line before you approve again. For a change, the box shows which field moved and the old and new values.",
        ],
        "accepts": "It accepts a lockfile from <code>mcp_pin.py</code>, a full JSON-RPC response, <code>{\"tools\": [...]}</code>, a bare array of tools, or one JSON document per line for paginated lists.",
        "checks": [
            "Compares the whole tool object, not just the description. Annotations such as <code>readOnlyHint</code> are compared too, because the server declares them itself and a changed hint matters as much as a changed description.",
            "Treats a new tool as a failure, the same as an edit, so the agent never sees a tool nobody approved.",
            "Ignores key order. Array order counts, the same as in <code>mcp_pin.py</code>.",
        ],
        "limits": [
            "It compares what the server says about its tools. It does not run the server, and a server can change what a tool does without changing its listing.",
            "It is a diff, not a verdict. A changed description can be harmless. You decide.",
            "It only sees what you paste. For a paginated list, paste every page.",
            "Annotations are hints from the server. Do not treat them as a security control.",
        ],
        "reading": [("You approved that MCP tool. How would you know if it changed?", DEVTO_MCP), ("MCP server security checklist", "/articles/mcp-server-security-checklist.html"), ("Prefer a terminal? The mcp-pin command line tool", REPO_BLOB + "tools/mcp-pin/README.md")],
        "cta_h": "Decide what each server should reach",
        "cta_p": "The diff tells you what changed. The free Agent Blast Radius Checklist helps you decide what each MCP server, token and tool should be able to reach in the first place.",
    },
    "claude-code-settings-scanner": {
        "lede": "Your settings file decides what Claude Code runs without asking. Paste it here and see which allow rules are wider than they look, whether a secret got saved, and which guardrails are missing.",
        "how": [
            "Open the file you want to check: <code>.claude/settings.json</code> (shared), <code>.claude/settings.local.json</code> (just you) or <code>~/.claude/settings.json</code> (every project).",
            "Copy the whole file into the box and press <strong>Scan</strong>.",
            "Work from the top. High items first. If a secret shows up, rotate it before anything else.",
            "Merge the suggested rules into your existing lists. Do not replace your file with them.",
        ],
        "accepts": "Rule syntax was checked against the official Claude Code docs on " + "%(checked)s" + ": <a href=\"%(cc)s/permissions\">permissions</a> and <a href=\"%(cc)s/settings\">settings</a>.",
        "checks": [
            "Allow rules that are very wide: <code>Bash(*)</code>, <code>curl</code> and <code>wget</code>, <code>rm</code>, <code>git push</code>, interpreters and runners, cloud CLIs, <code>WebFetch</code> wildcards, whole-home file paths and server-wide MCP approvals.",
            "Secret-looking strings anywhere in the file, including approved commands and the <code>env</code> block. Matches are shown redacted.",
            "Missing deny and ask rules for secret files, <code>git push</code>, <code>curl</code>, <code>wget</code> and <code>rm -rf</code>, plus the sandbox and bypass-mode settings.",
            "Rules Claude Code accepts but never applies, such as a <code>Write(path)</code> deny rule or an allow rule starting with <code>mcp__*</code>.",
        ],
        "limits": [
            "Matching follows the docs and works on the rule text. The docs say a deny rule on a command is not a security boundary, because forms like <code>/usr/bin/curl</code> or <code>sh -c</code> slip past. Turn the sandbox on as well.",
            "It reads one file. Claude Code merges user, project, local and managed settings, so a rule in another file can change the result.",
            "Secret detection is pattern based. It can miss custom formats and can flag harmless strings.",
            "Setting names change between versions. Check the docs for yours.",
            "It is a quick review, not a security audit.",
        ],
        "reading": [("Your Claude Code approvals can hold your API keys. Check your repo today", DEVTO_APPROVALS), ("A 10-minute AI coding agent permissions audit", "/articles/ai-coding-agent-permissions-audit.html"), ("Prefer a terminal? The claude-settings-scan command line tool", REPO_BLOB + "tools/claude-settings-scan/README.md")],
        "cta_h": "Start from a safe default",
        "cta_p": "The free Agent Blast Radius Checklist includes a starter settings.json with deny, ask and sandbox rules, plus a worksheet for everything the scanner cannot see.",
    },
    "bitcoin-script-type-checker": {
        "lede": "Every Bitcoin output is locked by a script. Paste a scriptPubKey or an address and see the output type, and whether a public key is sitting on-chain or stays hidden until the coins are spent.",
        "how": [
            "Get a scriptPubKey in hex, for example from <code>bitcoin-cli getrawtransaction &lt;txid&gt; 1</code> (the <code>scriptPubKey.hex</code> of an output) or a block explorer's raw view. Or use a plain address.",
            "Paste it into the box and press <strong>Check</strong>.",
            "Read the type, the exposure line and the note under it. An address is first turned back into its script.",
        ],
        "accepts": "Reads P2PK, P2PKH, P2SH, P2WPKH, P2WSH and P2TR, plus bare multisig and OP_RETURN. Base58 and bech32 or bech32m addresses are checksum-checked on mainnet and testnet.",
        "checks": [
            "P2PK and bare multisig show a public key in the output from the start.",
            "P2TR (taproot) puts a 32-byte output key in the output from the start.",
            "P2PKH and P2WPKH hold only a hash of the key until the first spend. P2SH and P2WSH hold a hash of a script.",
            "Shapes follow the templates matched by Solver() in Bitcoin Core (<code>src/script/solver.cpp</code>). The classifier is a port of <a href=\"%(blob)stools/classify_spk.py\"><code>classify_spk.py</code></a>, tested on the same vectors and cross-checked against the Python version.",
        ],
        "limits": [
            "It reads the script only. It cannot see the chain, so it cannot tell whether an address has already spent. A reused address can have its key public already.",
            "It matches standard script shapes. It does not run or fully validate scripts, and anything unusual shows as nonstandard.",
            "It says nothing about balances, ownership or what you should do with coins.",
            "Whether quantum computers will matter, and when, is an open question. This tool only shows which outputs show a key today.",
            "Educational only. Not financial advice.",
        ],
        "reading": [("Is Bitcoin freezing Satoshi's coins? What the draft BIPs say, down to the script level", DEVTO_BTC), ("Prefer a terminal? The btc-script-type command line tool", REPO_BLOB + "tools/btc-script-type/README.md")],
        "cta_h": "Protect the wallet, not just understand the script",
        "cta_p": "Fake wallet-upgrade notices and drainer links reach real wallets today. Don't Get Drained is a free PTS guide to spotting them before you sign anything.",
    },
}


TOOL_UI.update(gen_pages.ui(BASE))
TOOL_COPY.update(gen_pages.copy_blocks())
TOOL_COPY["claude-code-settings-scanner"]["reading"].insert(0, ("Generate a settings.json with deny rules and a sandbox", "/tools/claude-code-config-generator/"))
TOOL_COPY["mcp-tool-diff"]["reading"].append(("README badges, including MCP tools: pinned", "/badges/"))


def tool_ld(t, c) -> list:
    app = {
        "@context": "https://schema.org",
        "@type": ["WebApplication", "SoftwareApplication"],
        "@id": absurl(tool_path(t)) + "#app",
        "name": t["name"],
        "url": absurl(tool_path(t)),
        "description": t["desc"],
        "applicationCategory": t.get("category") or ("SecurityApplication" if t["slug"] != "bitcoin-script-type-checker" else "DeveloperApplication"),
        "operatingSystem": "Any (web browser)",
        "browserRequirements": "Requires JavaScript",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "inLanguage": "en",
        "author": {"@type": "Organization", "name": "PTS", "@id": absurl("/#org")},
        "publisher": org_ld(),
        "isPartOf": {"@id": absurl("/#website")},
        "datePublished": TOOLS_DATE,
        "dateModified": TOOLS_DATE,
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "Free tools", "item": absurl("/tools/")},
            {"@type": "ListItem", "position": 3, "name": t["name"], "item": absurl(tool_path(t))},
        ],
    }
    return [app, crumbs]


def li_list(items) -> str:
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def tool_page(t) -> str:
    c = TOOL_COPY[t["slug"]]
    fmt = {"pin": REPO_BLOB + "tools/mcp_pin.py", "cc": CC_DOCS, "checked": TOOLS_CHECKED, "blob": REPO_BLOB}
    offer = tool_offer(t, "tool-nav")
    cta_url = tool_offer_url(t, "tool-cta")
    reading = "".join(
        f'<li><a href="{html.escape(href_fix(h), True)}">{html.escape(label)}</a></li>' for label, h in c["reading"]
    )
    others = [x for x in TOOLS if x["slug"] != t["slug"]]
    more = "".join(
        f'<a class="btn btn-ghost" href="{tool_href(x)}">{html.escape(x["name"])}</a>' for x in others
    )
    checks_title = t.get("checks_title") or ("What it checks" if t["slug"] != "bitcoin-script-type-checker" else "What the types mean")
    cta_label = "Get the free checklist" if t["offer"] != "dgd" else "Get Don't Get Drained, free"
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Tool header">
  {brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{u('/')}">PTS security notes</a> / <a href="{u('tools')}/">Free tools</a> / {html.escape(t['name'])}</p>
    <h1>{html.escape(t['name'])}</h1>
    <p class="lede">{html.escape(c['lede'])}</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    <h2 class="sr-only">The tool</h2>
    {t.get('privacy_html', PRIVACY)}
    {TOOL_UI[t['slug']].strip()}
  </div></section>
  <article class="prose wrap-narrow">
    <h2 id="how-to-use">How to use it</h2>
    <ol>{''.join(f'<li>{x % fmt}</li>' for x in c['how'])}</ol>
    <p>{c['accepts'] % fmt}</p>
    <h2 id="what-it-checks">{checks_title}</h2>
    {li_list([x % fmt for x in c['checks']])}
    <h2 id="limits">Honest limits</h2>
    {li_list([x % fmt for x in c['limits']])}
    <h2 id="read-more">Read more</h2>
    <ul>{reading}</ul>
  </article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>{html.escape(c['cta_h'])}</h2>
      <p>{html.escape(c['cta_p'])}</p>
      <p><a class="btn" href="{html.escape(cta_url, True)}">{html.escape(cta_label)}</a></p>
      <p class="fine">Free on Gumroad. This site has no forms, cookies or trackers. Prefer a weekly note? <a href="{SUBSTACK}">Read the PTS newsletter on Substack</a>.</p>
    </div>
    <h2>More free tools</h2>
    <div class="tool-more">{more}</div>
    <p class="fine">Tool checked {TOOLS_CHECKED}. Educational, not financial or legal advice.</p>
  </div>
</main>"""
    return page(
        f"{t['name']} | PTS",
        t["desc"],
        tool_path(t),
        body,
        tool_ld(t, c),
        cta_medium="tool-nav",
        sticky_medium="tool-sticky",
        sticky_blurb=offer[2],
        current="tools",
        offer=offer,
        extra_js=tuple(t.get("extra_js", ())) + (t["js"],),
    )


def tools_page() -> str:
    cards = "".join(
        f"""<a class="card reveal" href="{tool_href(t)}">
        <p class="kicker">Free tool</p>
        <h3>{html.escape(t['name'])}</h3>
        <p>{html.escape(t['blurb'])}</p>
        <span class="more">Open the tool</span>
        </a>"""
        for t in TOOLS
    )
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Free tools">
  {brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{u('/')}">PTS security notes</a> / Free tools</p>
    <h1>Free tools</h1>
    <p class="lede">Small checkers and config generators for people building with AI coding agents and onchain tools. Each one runs in your browser, so what you paste or pick never leaves the page.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    {PRIVACY}
    <h2 class="sr-only">All tools</h2>
    <div class="cards tools-cards">{cards}</div>
    {gen_pages.tools_index_extra(sys.modules[__name__])}
  </div></section>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>Start with the checklist</h2>
      <p>The tools find problems. The free 9-page Agent Blast Radius Checklist helps you map what your coding agent can reach and shrink it, with starter files you can use today.</p>
      <p><a class="btn" href="{html.escape(checklist('tools-index'), True)}">Get the free checklist</a></p>
      <p class="fine">Free on Gumroad. Want a short weekly note instead? <a href="{SUBSTACK}">Read the PTS newsletter on Substack</a>.</p>
    </div>
  </div>
</main>"""
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "Free tools", "item": absurl("/tools/")},
        ],
    }
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "PTS free tools",
        "url": absurl("/tools/"),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": t["name"], "url": absurl(tool_path(t))} for i, t in enumerate(TOOLS)
        ],
    }
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Free tools",
        "url": absurl("/tools/"),
        "isPartOf": {"@id": absurl("/#website")},
    }
    return page(
        "Free tools | PTS security notes",
        "Free in-browser tools from PTS: an MCP tool-list diff checker, a Claude Code settings scanner, config generators for Claude Code and Codex, a Bitcoin script-type checker and README badges. Nothing is uploaded.",
        "/tools/",
        body,
        [collection, items, crumbs],
        cta_medium="tools-nav",
        sticky_medium="tools-sticky",
        current="tools",
    )


def tools_teaser(medium: str) -> str:
    cards = "".join(
        f"""<a class="card reveal" href="{tool_href(t)}">
        <p class="kicker">Free tool</p>
        <h3>{html.escape(t['name'])}</h3>
        <p>{html.escape(t['blurb'])}</p>
        <span class="more">Open the tool</span>
        </a>"""
        for t in TOOLS
    )
    return f"""<section class="block band" id="tools">
  <div class="wrap">
    <p class="kicker">Free tools</p>
    <h2 class="reveal">Check it here, in your browser</h2>
    <p class="lede reveal">Checkers, config generators and README badges. Nothing you paste or pick is uploaded. <a class="nowrap" href="{u('tools')}/">See all tools</a>.</p>
    <div class="cards">{cards}</div>
  </div>
</section>"""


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
    css += seo_pages.css()
    css += gen_pages.css()
    css += i18n_pages.css()
    css += research_pages.css()
    css += mcp_pages.css()
    css_min = minify_css(css)
    tmp_css = Path("/tmp/pts-site.css")
    tmp_css.write_text(css_min, encoding="utf-8")
    bag.add(tmp_css, "site.css")

    js_min = minify_js((STATIC / "js" / "site.js").read_text(encoding="utf-8"))
    tmp_js = Path("/tmp/pts-site.js")
    tmp_js.write_text(js_min, encoding="utf-8")
    bag.add(tmp_js, "site.js")

    for t in TOOLS:
        bag.add(STATIC / "js" / "tools" / t["js"], t["js"])
    bag.add(STATIC / "js" / "tools" / "badges.js", "badges.js")
    i18n_pages.add_js(sys.modules[__name__])
    bag.add(STATIC / "js" / mcp_pages.JS_NAME, mcp_pages.JS_NAME)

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
    urls = (
        [("/", "1.0", max(newest, TOOLS_DATE)), ("/guides/", "0.9", newest), ("/tools/", "0.9", TOOLS_DATE)]
        + [(tool_path(t), "0.8", TOOLS_DATE) for t in TOOLS]
        + ([("/ai-blockchain/", "0.9", AIB_DATE)] if AIB_LIVE else [])
        + [(p["path"], "0.8", p["updated"]) for p in posts]
        + seo_pages.sitemap_urls()
        + gen_pages.sitemap_urls()
        + i18n_pages.sitemap_urls(sys.modules[__name__])
        + research_pages.sitemap_urls()
        + mcp_pages.sitemap_urls()
        + n8n_pages.sitemap_urls()
    )
    parts = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path, pri, mod in urls:
        loc = absurl(path if path != "/" else "/")
        alts = i18n_pages.sitemap_alternates(sys.modules[__name__], path)
        parts.append(
            f"<url><loc>{html.escape(loc)}</loc>{alts}<lastmod>{mod}</lastmod><changefreq>weekly</changefreq><priority>{pri}</priority></url>"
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
    tool_entries = "".join(
        "<entry><title>Free tool: %s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(t["name"]), html.escape(absurl(tool_path(t)), True), html.escape(absurl(tool_path(t))), TOOLS_DATE, TOOLS_DATE, html.escape(t["desc"]))
        for t in TOOLS
    )
    entries = tool_entries + entries
    newest = max(newest, TOOLS_DATE)
    entries = seo_pages.feed_entries(sys.modules[__name__]) + entries
    entries = gen_pages.feed_entries(sys.modules[__name__]) + entries
    entries = research_pages.feed_entries(sys.modules[__name__]) + entries
    entries = mcp_pages.feed_entries(sys.modules[__name__]) + entries
    newest = max(newest, seo_pages.PUBLISHED, research_pages.PUBLISHED, mcp_pages.PUBLISHED)
    feed = (
        '<?xml version="1.0" encoding="utf-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
        "<title>PTS security notes</title><subtitle>Plain-English guides on AI coding agent security</subtitle>"
        '<link href="%s" rel="self"/><link href="%s"/><id>%s</id><updated>%sT00:00:00Z</updated>%s</feed>\n'
        % (html.escape(absurl("/feed.xml"), True), html.escape(absurl("/"), True), html.escape(absurl("/")), newest, entries)
    )
    (OUT / "feed.xml").write_text(feed, encoding="utf-8")
    lines = ["# PTS security notes", "", "> Plain-English guides on keeping Claude Code, Codex and Cursor from reaching more than they should. Official docs, named limits, no invented stats. Made by PTS.", "", "## Guides", ""]
    lines += ["- [%s](%s): %s" % (p["title"], absurl(p["path"]), p["description"]) for p in posts]
    lines += ["", "## Free tools (run in the browser, nothing uploaded)", "", "- [All free tools](%s)" % absurl("/tools/")]
    lines += ["- [%s](%s): %s" % (t["name"], absurl(tool_path(t)), t["blurb"]) for t in TOOLS]
    lines += gen_pages.llms_lines(sys.modules[__name__])
    if AIB_LIVE:
        lines += ["", "## AI + blockchain guides (Gumroad)", "", "- [The AI + Blockchain Map (free)](%s): 10 topics in 10 minutes, plus one thing to try for each" % MAP, "- [All ten guides](%s): overview page" % absurl("/ai-blockchain/")]
        lines += ["- [%s](%s/l/%s): %s" % (g[1], STORE, g[3], g[2]) for g in AIB]
        lines += ["- [Bundle of all 10](%s/l/%s): all ten PDFs for $39" % (STORE, AIB_BUNDLE)]
    lines += seo_pages.llms_lines(sys.modules[__name__])
    lines += i18n_pages.llms_lines(sys.modules[__name__])
    lines += research_pages.llms_lines(sys.modules[__name__])
    lines += mcp_pages.llms_lines(sys.modules[__name__])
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


def copy_2026_archive() -> None:
    """Copy the standalone 2026 archive into the published site."""
    src = ROOT.parent / "2026-archive" / "site"
    if src.is_dir():
        shutil.copytree(src, OUT / "2026-archive", dirs_exist_ok=True)


def copy_cover_assets(posts: list[dict]) -> None:
    """Copy article cover images referenced in frontmatter from assets/devto/ to docs/assets/covers/."""
    src = ROOT.parent / "assets" / "devto"
    if not src.is_dir():
        return
    dest = ASSETS / "covers"
    for p in posts:
        img = p.get("image", "")
        if img.startswith("/assets/covers/"):
            fname = img.split("/")[-1]
            f = src / fname
            if f.is_file():
                dest.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest / fname)


def copy_sentry_challenge_assets() -> None:
    """Copy the Sentry Agent Tracing Challenge images to assets/sentry-challenge/ under stable names.

    Source files live in assets/sentry-challenge/ at the repo root.
    """
    src = ROOT.parent / "assets" / "sentry-challenge"
    if not src.is_dir():
        return
    dest = ASSETS / "sentry-challenge"
    dest.mkdir(parents=True, exist_ok=True)
    for f in sorted(src.iterdir()):
        if f.is_file() and f.suffix.lower() in {".png", ".gif", ".webp", ".jpg"}:
            shutil.copy2(f, dest / f.name)


def main() -> None:
    write_static()
    posts = load_posts()
    (OUT / "index.html").write_text(home(posts), encoding="utf-8")
    (OUT / "guides").mkdir(exist_ok=True)
    (OUT / "guides" / "index.html").write_text(guides_page(posts), encoding="utf-8")
    (OUT / "tools").mkdir(exist_ok=True)
    (OUT / "tools" / "index.html").write_text(tools_page(), encoding="utf-8")
    for t in TOOLS:
        (OUT / "tools" / t["slug"]).mkdir(exist_ok=True)
        (OUT / "tools" / t["slug"] / "index.html").write_text(tool_page(t), encoding="utf-8")
    (OUT / "articles").mkdir(exist_ok=True)
    for p in posts:
        (OUT / "articles" / f"{p['slug']}.html").write_text(article_page(p, posts), encoding="utf-8")
    if AIB_LIVE:
        (OUT / "ai-blockchain").mkdir(exist_ok=True)
        (OUT / "ai-blockchain" / "index.html").write_text(aib_page(), encoding="utf-8")
    seo_pages.build(sys.modules[__name__], posts)
    gen_pages.write_badges(sys.modules[__name__])
    i18n_pages.build(sys.modules[__name__], posts)
    research_pages.build(sys.modules[__name__])
    mcp_pages.build(sys.modules[__name__], posts)
    n8n_pages.build(sys.modules[__name__])
    copy_sentry_challenge_assets()
    copy_2026_archive()
    copy_cover_assets(posts)
    (OUT / "404.html").write_text(not_found(), encoding="utf-8")
    write_meta(posts)
    print("built", len(posts), "articles ->", OUT, "BASE=", BASE, "PREFIX=", PREFIX)


if __name__ == "__main__":
    main()

"""Spanish (es), Brazilian Portuguese (pt-BR) and French (fr) versions of the top pages.

Built from build.py (see main(), page(), write_meta()). All copy lives in i18n_es.py,
i18n_pt.py and i18n_fr.py plus the guide sources in content-es/, content-pt/ and content-fr/. The tool JavaScript is the
same file as the English one. Only the display strings go through a lookup table that is
generated from the JS rows in the language modules (see js_source()).
"""
from __future__ import annotations

import html
import importlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LANGS = ("es", "pt", "fr")
DATE = "2026-12-05"

# English slug -> the four guides that have translations.
GUIDE_SLUGS = (
    "dangerously-skip-permissions-safe",
    "mcp-server-security-checklist",
    "stop-ai-agent-reading-env-secrets",
    "ai-coding-agent-permissions-audit",
)
TOOL_SLUGS = ("mcp-tool-diff", "claude-code-settings-scanner", "bitcoin-script-type-checker")

_cache: dict = {}


def mod(lang: str):
    return importlib.import_module(f"i18n_{lang}")


def e(text: str, quote: bool = False) -> str:
    return html.escape(text, quote=quote)


def fmt_date(iso: str, L) -> str:
    y, m, d = (int(x) for x in iso.split("-"))
    day = "1er" if (L.CODE == "fr" and d == 1) else d
    return L.DATE_FMT.format(d=day, month=L.MONTHS[m - 1], y=y)


# ---------------------------------------------------------------- paths and groups

def home_path(L) -> str:
    return f"/{L.CODE}/"


def guides_index_path(L) -> str:
    return f"/{L.CODE}/{L.SEC_GUIDES}/"


def tools_index_path(L) -> str:
    return f"/{L.CODE}/{L.SEC_TOOLS}/"


def tool_path(L, en_slug: str) -> str:
    return f"/{L.CODE}/{L.SEC_TOOLS}/{L.TOOLS[en_slug]['slug']}/"


def guide_path(L, en_slug: str) -> str:
    return f"/{L.CODE}/{L.SEC_GUIDES}/{guides(L)[en_slug]['slug']}/"


def typo_markdown(md: str, fn) -> str:
    """Apply a typography function to prose only: not to code fences, inline code or link targets."""
    out, fence = [], False
    for line in md.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
            out.append(line)
            continue
        if fence:
            out.append(line)
            continue
        parts = re.split(r"(`[^`]*`|\]\([^)]*\))", line)
        out.append("".join(p if (i % 2) else fn(p) for i, p in enumerate(parts)))
    return "\n".join(out)


def guides(L) -> dict:
    """Guide sources keyed by English slug."""
    key = ("guides", L.CODE)
    if key in _cache:
        return _cache[key]
    out = {}
    for path in sorted((ROOT / f"content-{L.CODE}").glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        meta = dict(re.findall(r"^(\w+): (.*)$", fm, re.M))
        meta["body"] = body.strip()
        if hasattr(L, "typo"):
            meta["body"] = typo_markdown(meta["body"], L.typo)
            for k in ("title", "description"):
                meta[k] = L.typo(meta[k])
        out[meta["source"]] = meta
    _cache[key] = out
    return out


def groups(B) -> list[dict]:
    """Each group maps 'en', 'es', 'pt' to a site path (no prefix)."""
    key = ("groups",)
    if key in _cache:
        return _cache[key]
    mods = {c: mod(c) for c in LANGS}
    out = [
        {"en": "/", **{c: home_path(m) for c, m in mods.items()}},
        {"en": "/guides/", **{c: guides_index_path(m) for c, m in mods.items()}},
        {"en": "/tools/", **{c: tools_index_path(m) for c, m in mods.items()}},
    ]
    for slug in TOOL_SLUGS:
        out.append({"en": f"/tools/{slug}/", **{c: tool_path(m, slug) for c, m in mods.items()}})
    for slug in GUIDE_SLUGS:
        out.append({"en": f"/articles/{slug}.html", **{c: guide_path(m, slug) for c, m in mods.items()}})
    _cache[key] = out
    return out


def group_for(B, path: str):
    for g in groups(B):
        if path in g.values():
            return g
    return None


HREFLANG = {"en": "en", "es": "es", "pt": "pt-BR", "fr": "fr"}
ORDER = ("en",) + LANGS


def alternates_for(B, path: str):
    g = group_for(B, path)
    if not g:
        return None
    out = [(HREFLANG[c], B.absurl(g[c])) for c in ORDER]
    out.append(("x-default", B.absurl(g["en"])))
    return out


def hreflang_tags(alternates) -> str:
    if not alternates:
        return ""
    return "\n".join(
        f'<link rel="alternate" hreflang="{h}" href="{html.escape(u, True)}">' for h, u in alternates
    )


def locale_meta(lang: str) -> str:
    if lang == "en":
        return ""
    L = mod(lang)
    others = [mod(c).LOCALE for c in LANGS if c != lang] + ["en_US"]
    tags = f'\n<meta property="og:locale" content="{L.LOCALE}">'
    tags += "".join(f'\n<meta property="og:locale:alternate" content="{o}">' for o in others)
    return tags


def sitemap_alternates(B, path: str) -> str:
    g = group_for(B, path)
    if not g:
        return ""
    parts = [
        f'<xhtml:link rel="alternate" hreflang="{HREFLANG[c]}" href="{html.escape(B.absurl(g[c]), True)}"/>'
        for c in ORDER
    ]
    parts.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(B.absurl(g["en"]), True)}"/>')
    return "".join(parts)


def sitemap_urls(B) -> list[tuple[str, str, str]]:
    out = []
    for g in groups(B):
        pri = "1.0" if g["en"] == "/" else ("0.9" if g["en"] in ("/guides/", "/tools/") else "0.8")
        for c in LANGS:
            out.append((g[c], pri if g["en"] != "/" else "0.9", DATE))
    return out


def llms_lines(B) -> list[str]:
    lines = []
    for c in LANGS:
        L = mod(c)
        lines += ["", f"## {L.LLMS_HEADING}", ""]
        lines.append(f"- [{L.HOME_TITLE_SHORT}]({B.absurl(home_path(L))})")
        lines.append(f"- [{L.UI['tools_title']}]({B.absurl(tools_index_path(L))})")
        for slug in TOOL_SLUGS:
            lines.append(f"- [{L.TOOLS[slug]['name']}]({B.absurl(tool_path(L, slug))}): {L.TOOLS[slug]['blurb']}")
        for slug in GUIDE_SLUGS:
            g = guides(L)[slug]
            lines.append(f"- [{g['title']}]({B.absurl(guide_path(L, slug))}): {g['description']}")
    return lines


# ---------------------------------------------------------------- switcher for English pages

def _switch_links(B, L_cur: str, g, path_homes: bool):
    """Return the inner HTML of the switcher. L_cur is 'en', 'es' or 'pt'."""
    names = {"en": ("EN", "English"), "es": ("ES", "Español"), "pt": ("PT", "Português"), "fr": ("FR", "Français")}
    items = []
    for c in ORDER:
        if g:
            href = B.u(g[c])
            hl = f' hreflang="{HREFLANG[c]}"'
        else:
            href = B.u("/" if c == "en" else home_path(mod(c)))
            hl = ""
        cur = ' aria-current="true"' if c == L_cur else ""
        short, full = names[c]
        items.append(
            f'<a href="{href}" lang="{c}"{hl}{cur}><span aria-hidden="true">{short}</span><span class="sr-only">{full}</span></a>'
        )
    return "".join(items)


def switcher_html(B, L_cur: str, path: str, label: str) -> str:
    g = group_for(B, path)
    return f'<span class="lang-switch" role="group" aria-label="{label}">{_switch_links(B, L_cur, g, False)}</span>'


def add_switcher(B, nav_html: str, path: str) -> str:
    sw = switcher_html(B, "en", path, "Language")
    return nav_html.replace('<a class="btn"', sw + '<a class="btn"', 1)


def add_footer_langs(B, footer_html: str) -> str:
    links = (
        f'<a href="{B.u(home_path(mod("es")))}" lang="es" hreflang="es">Español</a>\n      '
        f'<a href="{B.u(home_path(mod("pt")))}" lang="pt-BR" hreflang="pt-BR">Português</a>\n      '
        f'<a href="{B.u(home_path(mod("fr")))}" lang="fr" hreflang="fr">Français</a>\n      '
    )
    anchor = '<a href="https://github.com/paxtechnologyservices/agent-blast-radius">Starter repo</a>'
    return footer_html.replace(anchor, links + anchor, 1)


def css() -> str:
    return """
.lang-switch{display:inline-flex;align-items:center;gap:.1rem}
.nav-links .lang-switch a:not(.btn){display:inline-flex;align-items:center;justify-content:center;min-width:34px;min-height:34px;padding:0 .4rem;border-radius:8px;font-size:.8rem;letter-spacing:.05em}
.nav-links .lang-switch a[aria-current]{color:var(--gold)}
.notice-en{margin:var(--space-4) 0 0;font-size:.9rem;opacity:.85}
@media (max-width:900px){.nav-links .lang-switch{margin:.25rem 0}}
"""


# ---------------------------------------------------------------- tool JS strings

def js_source(L) -> str:
    exact, pats = {}, []
    for en, loc in L.JS_ROWS:
        if "{0}" in en:
            parts = re.split(r"\{(\d+)\}", en)
            src = "^"
            for i, part in enumerate(parts):
                src += "(.+?)" if i % 2 else re.escape(part)
            src += "$"
            pats.append((src, loc))
        else:
            exact[en] = loc
    lines = [
        "/* Display strings for the tool pages. The tool logic is the English file. */",
        "(function (root) {",
        '  "use strict";',
        "  const S = Object.create(null);",
        "  const P = [];",
    ]
    for en, loc in exact.items():
        lines.append(f"  S[{json.dumps(en, ensure_ascii=False)}] = {json.dumps(loc, ensure_ascii=False)};")
    for src, loc in pats:
        lines.append(f"  P.push([new RegExp({json.dumps(src, ensure_ascii=False)}), {json.dumps(loc, ensure_ascii=False)}]);")
    lines += [
        "  function t(s) {",
        "    if (typeof s !== \"string\") return s;",
        "    if (S[s] !== undefined) return S[s];",
        "    for (let i = 0; i < P.length; i++) {",
        "      const m = P[i][0].exec(s);",
        "      if (m) return P[i][1].replace(/\\{(\\d+)\\}/g, function (_, n) { return t(m[Number(n) + 1]); });",
        "    }",
        "    return s;",
        "  }",
        "  root.PTSI18N = { t: t, lang: " + json.dumps(L.CODE) + " };",
        '})(typeof globalThis !== "undefined" ? globalThis : this);',
        "",
    ]
    return "\n".join(lines)


def add_js(B) -> None:
    for c in LANGS:
        tmp = Path(f"/tmp/pts-i18n-{c}.js")
        tmp.write_text(js_source(mod(c)), encoding="utf-8")
        B.bag.add(tmp, f"i18n-{c}.js")


# ---------------------------------------------------------------- chrome (nav, footer, sticky)

def cta_url(B, L, which: str, slug: str, medium: str) -> str:
    base = {"checklist": B.CHECKLIST, "dgd": B.DGD}[which]
    return f"{base}?utm_source=site&utm_medium={medium}&utm_campaign={L.CODE}-{slug}"


def store_url(B, L, slug: str, medium: str) -> str:
    return f"{B.STORE}?utm_source=site&utm_medium={medium}&utm_campaign={L.CODE}-{slug}"


def chrome(B, L, path: str, slug: str, *, current: str, which="checklist", sticky_blurb: str | None = None) -> dict:
    U = L.UI
    cta = cta_url(B, L, which, slug, "nav")
    cta_label = U["cta_checklist"] if which == "checklist" else U["cta_dgd"]

    def item(href, label, key):
        aria = ' aria-current="page"' if current == key else ""
        return f'<a href="{href}"{aria}>{e(label)}</a>'

    nav = f"""<a class="skip" href="#main">{e(U['skip'])}</a>
<header class="site-header"><div class="wrap bar">
  <a class="logo" href="{B.u(home_path(L))}" aria-label="{e(U['home_aria'], True)}">{B.brand_logo()}</a>
  <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="{e(U['menu_open'], True)}"><span></span></button>
  <nav class="nav-links" id="site-nav" aria-label="{e(U['nav_aria'], True)}">
    {item(B.u(guides_index_path(L)), U['nav_guides'], 'guides')}
    {item(B.u(tools_index_path(L)), U['nav_tools'], 'tools')}
    {item(B.u(home_path(L)) + '#about', U['nav_about'], 'about')}
    {switcher_html(B, L.CODE, path, U['lang_label'])}
    <a class="btn" href="{html.escape(cta, True)}">{e(cta_label)}</a>
  </nav>
</div></header>"""
    footer = f"""<footer class="site"><div class="wrap">
  <div class="row">
    <p class="mark"><a class="footer-logo" href="{B.u(home_path(L))}" aria-label="{e(U['footer_home_aria'], True)}">{B.brand_logo()}</a><br>
    <span class="tagline">{e(U['tagline'])}</span></p>
    <nav aria-label="{e(U['footer_aria'], True)}">
      <a href="{B.u(home_path(L))}">{e(U['footer_home'])}</a>
      <a href="{B.u(guides_index_path(L))}">{e(U['nav_guides'])}</a>
      <a href="{B.u(tools_index_path(L))}">{e(U['footer_tools'])}</a>
      <a href="{B.u('/')}" lang="en" hreflang="en">English</a>
      <a href="{B.u(home_path(mod('es')))}" lang="es" hreflang="es">Español</a>
      <a href="{B.u(home_path(mod('pt')))}" lang="pt-BR" hreflang="pt-BR">Português</a>
      <a href="{B.u(home_path(mod('fr')))}" lang="fr" hreflang="fr">Français</a>
      <a href="{html.escape(cta_url(B, L, 'checklist', slug, 'footer'), True)}">{e(U['footer_checklist'])}</a>
      <a href="{B.REPO}">{e(U['footer_repo'])}</a>
      <a href="{html.escape(store_url(B, L, slug, 'footer'), True)}">{e(U['footer_store'])}</a>
      <a href="{B.X_URL}">{e(U['footer_x'])}</a>
      <a href="https://paxtechnologyservices.com/privacy">{e(U['footer_privacy'])}</a>
      <a href="https://paxtechnologyservices.com/terms">{e(U['footer_terms'])}</a>
    </nav>
  </div>
</div></footer>"""
    sticky = f"""<aside class="sticky-cta" id="sticky-cta" aria-label="{e(U['sticky_aria'], True)}">
  <div class="wrap">
    <p>{e(sticky_blurb or U['sticky_blurb'])}</p>
    <a class="btn" href="{html.escape(cta_url(B, L, which, slug, 'sticky'), True)}">{e(cta_label)}</a>
  </div>
</aside>"""
    return {"nav": nav, "footer": footer, "sticky": sticky}


# ---------------------------------------------------------------- shared bits

def crumbs_ld(B, L, items) -> dict:
    """items: [(name, path)] after the home crumb."""
    lst = [{"@type": "ListItem", "position": 1, "name": L.UI["site_name"], "item": B.absurl(home_path(L))}]
    for i, (name, path) in enumerate(items, start=2):
        lst.append({"@type": "ListItem", "position": i, "name": name, "item": B.absurl(path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}


def org_ld(B, L) -> dict:
    d = B.org_ld()
    d["description"] = L.UI["org_desc"]
    return d


def privacy_block(L) -> str:
    return L.PRIVACY


def local_href(B, L, href: str) -> str:
    """Map an English internal article link to the translated one when it exists."""
    m = re.match(r"^/articles/([a-z0-9-]+)\.html$", href)
    if m and m.group(1) in GUIDE_SLUGS:
        return guide_path(L, m.group(1))
    return href


def docs_href(L, url: str) -> str:
    """Claude Code docs have es and pt versions. Other vendors stay as they are."""
    return url.replace("code.claude.com/docs/en/", f"code.claude.com/docs/{L.CODE}/")


# ---------------------------------------------------------------- pages

def home_page(B, L, posts) -> str:
    H = L.HOME
    U = L.UI
    slug = "home"
    path = home_path(L)
    cards = ""
    for en in GUIDE_SLUGS:
        g = guides(L)[en]
        cards += (
            f'<a class="card reveal" href="{B.u(guide_path(L, en))}"><h3>{e(g["title"])}</h3>'
            f'<p>{e(g["description"])}</p><span class="more">{e(U["read_guide"])}</span></a>'
        )
    faqs = "".join(f"<details><summary>{e(q)}</summary><p>{B.faq_answer_html(a)}</p></details>" for q, a in L.FAQS)
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "inLanguage": L.HREFLANG,
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": B.faq_answer_text(a)}} for q, a in L.FAQS
        ],
    }
    site_ld = {
        "@context": "https://schema.org",
        "@graph": [
            org_ld(B, L),
            {
                "@type": "WebSite",
                "@id": B.absurl(path) + "#website",
                "name": U["site_name"],
                "url": B.absurl(path),
                "inLanguage": L.HREFLANG,
                "description": H["site_desc"],
                "publisher": {"@id": B.absurl("/#org")},
            },
            {
                "@type": "WebPage",
                "@id": B.absurl(path) + "#home",
                "url": B.absurl(path),
                "name": H["h1"],
                "inLanguage": L.HREFLANG,
                "isPartOf": {"@id": B.absurl(path) + "#website"},
            },
        ],
    }
    proof = "".join(
        f'<article class="proof-card reveal"><p>{e(text)}</p><span class="src"><a href="{html.escape(url, True)}">{e(label)}</a></span></article>'
        for text, url, label in H["proof"]
    )
    steps = "".join(
        f'<article class="step reveal"><span class="num">{i}</span><h3>{e(t)}</h3><p>{e(p)}</p></article>'
        for i, (t, p) in enumerate(H["steps"], start=1)
    )
    inside = "".join(f"<li>{e(x)}</li>" for x in H["inside"])
    tool_cards = tools_cards(B, L)
    term_attr = html.escape(B.TERM, quote=True)
    body = f"""<main id="main">
<section class="hero has-watermark" aria-label="{e(H['hero_aria'], True)}">
  <canvas id="hero-canvas" class="hero-canvas" aria-hidden="true"></canvas>
  {B.brand_watermark("left", kind="hero")}
  <div class="wrap">
    <div>
      <p class="eyebrow">{e(H['eyebrow'])}</p>
      <h1>{e(H['h1'])}</h1>
      <p class="lead">{e(H['lead'])}</p>
      <div class="actions">
        <a class="btn" href="{html.escape(cta_url(B, L, 'checklist', slug, 'home-hero'), True)}">{e(H['btn_checklist'])}</a>
        <a class="btn btn-ghost" href="#guides">{e(H['btn_guides'])}</a>
      </div>
      <p class="trust"><strong>{e(H['trust_strong'])}</strong> {e(H['trust_rest'])}</p>
    </div>
    <div class="hero-visual">
      <a href="{html.escape(cta_url(B, L, 'checklist', slug, 'home-hero-image'), True)}">{B.picture_eager('checklist-mockup', H['mockup_alt'])}</a>
      <p class="hero-caption">{e(H['mockup_caption'])}</p>
    </div>
  </div>
</section>

<section class="proof" id="proof">
  <div class="wrap">
    <div class="proof-intro">
      <p class="proof-kicker">{e(H['proof_kicker'])}</p>
      <h2>{e(H['proof_h2'])}</h2>
    </div>
    <div class="proof-grid">{proof}</div>
  </div>
</section>

<section class="block" id="get">
  <div class="wrap">
    <p class="kicker">{e(H['get_kicker'])}</p>
    <h2 class="reveal">{e(H['get_h2'])}</h2>
    <p class="lede reveal">{e(H['get_lede'])}</p>
    <div class="bento">
      <div class="tile tile-lg reveal">
        {B.picture('checklist-cover', H['cover_alt'])}
        <div class="btn-row"><a class="btn" href="{html.escape(cta_url(B, L, 'checklist', slug, 'home-includes'), True)}">{e(H['btn_download'])}</a>
        <a class="btn btn-ghost" href="{B.REPO}">{e(H['btn_repo'])}</a></div>
      </div>
      <div class="tile tile-sm reveal">
        <h3>{e(H['inside_h'])}</h3>
        <ul>{inside}</ul>
      </div>
      <div class="tile mini reveal"><h3>{e(H['for_h'])}</h3><p>{e(H['for_p'])}</p></div>
      <div class="tile mini reveal"><h3>{e(H['notfor_h'])}</h3><p>{e(H['notfor_p'])}</p></div>
      <div class="tile mini reveal">
        <h3>{e(H['tools_h'])}</h3>
        <div class="tools"><span class="tool">Claude Code</span><span class="tool">Codex</span><span class="tool">Cursor</span></div>
        <p>{e(H['tools_p'])}</p>
      </div>
    </div>
  </div>
</section>

<section class="block block-tight has-watermark" id="how">
  {B.brand_watermark("right", kind="how")}
  <div class="wrap">
    <p class="kicker">{e(H['how_kicker'])}</p>
    <h2 class="reveal">{e(H['how_h2'])}</h2>
    <div class="steps">{steps}</div>
    <figure class="tile reveal term-frame" aria-label="{e(H['term_aria'], True)}">
      <div class="code-bar"><span>{e(H['term_bar'])}</span></div>
      <pre id="term-output" tabindex="0" data-script="{term_attr}">{html.escape(B.TERM)}</pre>
    </figure>
  </div>
</section>

<section class="block" id="guides">
  <div class="wrap">
    <p class="kicker">{e(U['nav_guides'])}</p>
    <h2 class="reveal">{e(H['guides_h2'])}</h2>
    <p class="lede reveal">{e(H['guides_lede'])} <a class="nowrap" href="{B.u(guides_index_path(L))}">{e(H['guides_all'])}</a>.</p>
    <div class="cards">{cards}</div>
  </div>
</section>

<section class="block band" id="tools">
  <div class="wrap">
    <p class="kicker">{e(U['tools_kicker'])}</p>
    <h2 class="reveal">{e(H['tools_teaser_h2'])}</h2>
    <p class="lede reveal">{e(H['tools_teaser_lede'])} <a class="nowrap" href="{B.u(tools_index_path(L))}">{e(H['tools_teaser_all'])}</a>.</p>
    <div class="cards">{tool_cards}</div>
  </div>
</section>

<section class="block has-watermark" id="about">
  {B.brand_watermark("left", kind="about")}
  <div class="wrap split">
    <div class="reveal">
      <p class="kicker">{e(H['about_kicker'])}</p>
      <h2>{e(H['about_h2'])}</h2>
      <p>{e(H['about_p1'])}</p>
      <p>{e(H['about_p2_a'])} <a href="{B.X_URL}">@paxtechservices</a>{e(H['about_p2_b'])} <a href="{html.escape(store_url(B, L, slug, 'about'), True)}">Gumroad</a>{e(H['about_p2_c'])}</p>
    </div>
    <div class="reveal">
      <p class="kicker">{e(H['faq_kicker'])}</p>
      <h2>{e(H['faq_h2'])}</h2>
      <div class="faq">{faqs}</div>
    </div>
  </div>
</section>
</main>
"""
    return B.page(
        H["title"],
        H["desc"],
        path,
        body,
        [site_ld, faq_ld],
        lang=L.CODE,
        alternates=alternates_for(B, path),
        chrome=chrome(B, L, path, slug, current="home", sticky_blurb=H["sticky"]),
    )


def tools_cards(B, L) -> str:
    return "".join(
        f"""<a class="card reveal" href="{B.u(tool_path(L, s))}">
        <p class="kicker">{e(L.UI['tool_kicker'])}</p>
        <h3>{e(L.TOOLS[s]['name'])}</h3>
        <p>{e(L.TOOLS[s]['blurb'])}</p>
        <span class="more">{e(L.UI['open_tool'])}</span>
        </a>"""
        for s in TOOL_SLUGS
    )


def guides_index(B, L) -> str:
    U = L.UI
    path = guides_index_path(L)
    slug = "guias" if L.CODE in ("es", "pt") else L.SEC_GUIDES
    cards = ""
    for en in GUIDE_SLUGS:
        g = guides(L)[en]
        cards += (
            f'<a class="card reveal" href="{B.u(guide_path(L, en))}"><p class="kicker">{e(fmt_date(g["date"], L))}</p>'
            f'<h3>{e(g["title"])}</h3><p>{e(g["description"])}</p><span class="more">{e(U["read_guide"])}</span></a>'
        )
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="{e(U['nav_guides'], True)}">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u(home_path(L))}">{e(U['site_name'])}</a> / {e(U['nav_guides'])}</p>
    <h1>{e(U['nav_guides'])}</h1>
    <p class="lede">{e(L.GUIDES_LEDE)}</p>
    <p class="notice-en">{e(L.GUIDES_MORE_EN)} <a href="{B.u('/guides/')}" lang="en" hreflang="en">{e(L.GUIDES_MORE_LINK)}</a>.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap"><h2 class="sr-only">{e(L.GUIDES_ALL)}</h2><div class="cards">{cards}</div></div></section>
</main>"""
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": U["nav_guides"],
        "inLanguage": L.HREFLANG,
        "url": B.absurl(path),
        "isPartOf": {"@id": B.absurl(home_path(L)) + "#website"},
    }
    return B.page(
        L.GUIDES_TITLE,
        L.GUIDES_DESC,
        path,
        body,
        [collection, crumbs_ld(B, L, [(U["nav_guides"], path)])],
        lang=L.CODE,
        alternates=alternates_for(B, path),
        chrome=chrome(B, L, path, slug, current="guides", sticky_blurb=U["sticky_blurb"]),
    )


def guide_page(B, L, en: str) -> str:
    U = L.UI
    g = guides(L)[en]
    path = guide_path(L, en)
    slug = g["slug"]
    body_html, toc = B.md(g["body"])
    body_html = body_html.replace('<button type="button" class="copy-btn">Copy</button>', f'<button type="button" class="copy-btn" data-copied="{e(U["copied"], True)}">{e(U["copy"])}</button>')
    toc_html = ""
    if toc:
        items = "".join(f'<li><a href="#{hid}">{e(title)}</a></li>' for hid, title in toc)
        toc_html = f'<nav class="toc" aria-label="{e(U["toc_aria"], True)}"><h2>{e(U["toc_h"])}</h2><ol>{items}</ol></nav>'
    rel_slugs = [x.strip() for x in g.get("related", "").split(",") if x.strip() and x.strip() in GUIDE_SLUGS and x.strip() != en]
    rel_slugs = rel_slugs or [x for x in GUIDE_SLUGS if x != en]
    rel = "".join(
        f'<a class="card reveal" href="{B.u(guide_path(L, r))}"><h3>{e(guides(L)[r]["title"])}</h3><p>{e(guides(L)[r]["description"])}</p><span class="more">{e(U["read_guide"])}</span></a>'
        for r in rel_slugs[:4]
    )
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": g["title"],
        "description": g["description"],
        "datePublished": g["date"],
        "dateModified": g["updated"],
        "mainEntityOfPage": B.absurl(path),
        "image": B.absurl("/assets/" + B.bag.names["og.png"]),
        "author": {"@type": "Organization", "name": "PTS", "@id": B.absurl("/#org")},
        "publisher": org_ld(B, L),
        "inLanguage": L.HREFLANG,
    }
    crumbs = crumbs_ld(B, L, [(U["nav_guides"], guides_index_path(L)), (g["title"], path)])
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="{e(U['article_aria'], True)}">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero">
    <p class="crumb"><a href="{B.u(home_path(L))}">{e(U['site_name'])}</a> / <a href="{B.u(guides_index_path(L))}">{e(U['nav_guides'])}</a></p>
    <h1>{e(g['title'])}</h1>
    <p class="meta">{e(U['by'])} PTS · {e(U['published'])} {e(fmt_date(g['date'], L))} · {e(U['updated'])} {e(fmt_date(g['updated'], L))} · {e(U['docs_checked'])} {e(fmt_date('2026-12-03', L))}</p>
    {toc_html}
  </div>
  </section>
  <article class="prose wrap-narrow">{body_html}</article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>{e(U['box_h'])}</h2>
      <p>{e(U['box_p'])}</p>
      <p><a class="btn" href="{html.escape(cta_url(B, L, 'checklist', slug, 'article-box'), True)}">{e(U['box_btn'])}</a></p>
      <p class="fine">{e(U['box_fine'])}</p>
    </div>
    <h2>{e(U['keep_reading'])}</h2>
    <div class="related">{rel}</div>
  </div>
</main>"""
    return B.page(
        f"{g['title']} | PTS",
        g["description"],
        path,
        body,
        [article_ld, crumbs],
        lang=L.CODE,
        alternates=alternates_for(B, path),
        chrome=chrome(B, L, path, slug, current="guides", sticky_blurb=U["sticky_article"]),
        og_type="article",
    )


def tools_index(B, L) -> str:
    U = L.UI
    path = tools_index_path(L)
    slug = {"es": "herramientas", "pt": "ferramentas"}.get(L.CODE, L.SEC_TOOLS)
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="{e(U['tools_title'], True)}">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u(home_path(L))}">{e(U['site_name'])}</a> / {e(U['tools_title'])}</p>
    <h1>{e(U['tools_title'])}</h1>
    <p class="lede">{e(L.TOOLS_LEDE)}</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    {L.PRIVACY}
    <h2 class="sr-only">{e(L.TOOLS_ALL)}</h2>
    <div class="cards tools-cards">{tools_cards(B, L)}</div>
  </div></section>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>{e(L.TOOLS_CTA_H)}</h2>
      <p>{e(L.TOOLS_CTA_P)}</p>
      <p><a class="btn" href="{html.escape(cta_url(B, L, 'checklist', slug, 'tools-index'), True)}">{e(U['box_btn'])}</a></p>
      <p class="fine">{e(L.TOOLS_CTA_FINE)} <a href="{B.SUBSTACK}">{e(U['substack'])}</a>.</p>
    </div>
  </div>
</main>"""
    crumbs = crumbs_ld(B, L, [(U["tools_title"], path)])
    items = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": L.TOOLS_LIST_NAME,
        "url": B.absurl(path),
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": L.TOOLS[s]["name"], "url": B.absurl(tool_path(L, s))}
            for i, s in enumerate(TOOL_SLUGS)
        ],
    }
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": U["tools_title"],
        "inLanguage": L.HREFLANG,
        "url": B.absurl(path),
        "isPartOf": {"@id": B.absurl(home_path(L)) + "#website"},
    }
    return B.page(
        L.TOOLS_TITLE,
        L.TOOLS_DESC,
        path,
        body,
        [collection, items, crumbs],
        lang=L.CODE,
        alternates=alternates_for(B, path),
        chrome=chrome(B, L, path, slug, current="tools", sticky_blurb=U["sticky_blurb"]),
    )


def tool_page(B, L, en: str) -> str:
    U = L.UI
    t = next(x for x in B.TOOLS if x["slug"] == en)
    T = L.TOOLS[en]
    c = T["copy"]
    path = tool_path(L, en)
    slug = T["slug"]
    which = "dgd" if t["offer"] == "dgd" else "checklist"
    fmt = {"pin": B.REPO_BLOB + "tools/mcp_pin.py", "cc": B.CC_DOCS.replace("/docs/en", f"/docs/{L.CODE}"), "checked": fmt_date(B.TOOLS_DATE, L), "blob": B.REPO_BLOB}
    reading = "".join(
        f'<li><a href="{html.escape(B.href_fix(local_href(B, L, h)), True)}">{e(label)}</a></li>' for label, h in c["reading"]
    )
    more = "".join(
        f'<a class="btn btn-ghost" href="{B.u(tool_path(L, x))}">{e(L.TOOLS[x]["name"])}</a>' for x in TOOL_SLUGS if x != en
    )
    checks_title = U["what_checks"] if en != "bitcoin-script-type-checker" else U["what_types"]
    cta_label = U["box_btn"] if which == "checklist" else U["cta_dgd"]
    url = cta_url(B, L, which, slug, "tool-cta")
    app = {
        "@context": "https://schema.org",
        "@type": ["WebApplication", "SoftwareApplication"],
        "@id": B.absurl(path) + "#app",
        "name": T["name"],
        "url": B.absurl(path),
        "description": T["desc"],
        "applicationCategory": "SecurityApplication" if en != "bitcoin-script-type-checker" else "DeveloperApplication",
        "operatingSystem": "Any (web browser)",
        "browserRequirements": "Requires JavaScript",
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "inLanguage": L.HREFLANG,
        "author": {"@type": "Organization", "name": "PTS", "@id": B.absurl("/#org")},
        "publisher": org_ld(B, L),
        "isPartOf": {"@id": B.absurl(home_path(L)) + "#website"},
        "datePublished": B.TOOLS_DATE,
        "dateModified": B.TOOLS_DATE,
    }
    crumbs = crumbs_ld(B, L, [(U["tools_title"], tools_index_path(L)), (T["name"], path)])
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="{e(U['tool_aria'], True)}">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u(home_path(L))}">{e(U['site_name'])}</a> / <a href="{B.u(tools_index_path(L))}">{e(U['tools_title'])}</a> / {e(T['name'])}</p>
    <h1>{e(T['name'])}</h1>
    <p class="lede">{e(c['lede'])}</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    <h2 class="sr-only">{e(U['the_tool'])}</h2>
    {L.PRIVACY}
    {T['ui'].strip()}
  </div></section>
  <article class="prose wrap-narrow">
    <h2 id="{e(U['id_how'])}">{e(U['how_h'])}</h2>
    <ol>{''.join(f'<li>{x % fmt}</li>' for x in c['how'])}</ol>
    <p>{c['accepts'] % fmt}</p>
    <h2 id="{e(U['id_checks'])}">{e(checks_title)}</h2>
    {B.li_list([x % fmt for x in c['checks']])}
    <h2 id="{e(U['id_limits'])}">{e(U['limits_h'])}</h2>
    {B.li_list([x % fmt for x in c['limits']])}
    <h2 id="{e(U['id_more'])}">{e(U['read_more'])}</h2>
    <ul>{reading}</ul>
  </article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>{e(c['cta_h'])}</h2>
      <p>{e(c['cta_p'])}</p>
      <p><a class="btn" href="{html.escape(url, True)}">{e(cta_label)}</a></p>
      <p class="fine">{e(U['tool_fine'])} <a href="{B.SUBSTACK}">{e(U['substack'])}</a>.</p>
    </div>
    <h2>{e(U['more_tools'])}</h2>
    <div class="tool-more">{more}</div>
    <p class="fine">{e(U['tool_checked'])} {e(fmt_date(B.TOOLS_DATE, L))}. {e(U['educational'])}</p>
  </div>
</main>"""
    return B.page(
        f"{T['name']} | PTS",
        T["desc"],
        path,
        body,
        [app, crumbs],
        lang=L.CODE,
        alternates=alternates_for(B, path),
        chrome=chrome(B, L, path, slug, current="tools", which=which, sticky_blurb=U["sticky_dgd"] if which == "dgd" else U["sticky_blurb"]),
        extra_js=(f"i18n-{L.CODE}.js", t["js"]),
    )


def build(B, posts) -> None:
    out = B.OUT
    for c in LANGS:
        L = mod(c)
        base = out / c
        (base).mkdir(exist_ok=True)
        (base / "index.html").write_text(home_page(B, L, posts), encoding="utf-8")
        gdir = base / L.SEC_GUIDES
        gdir.mkdir(exist_ok=True)
        (gdir / "index.html").write_text(guides_index(B, L), encoding="utf-8")
        for en in GUIDE_SLUGS:
            d = gdir / guides(L)[en]["slug"]
            d.mkdir(exist_ok=True)
            (d / "index.html").write_text(guide_page(B, L, en), encoding="utf-8")
        tdir = base / L.SEC_TOOLS
        tdir.mkdir(exist_ok=True)
        (tdir / "index.html").write_text(tools_index(B, L), encoding="utf-8")
        for en in TOOL_SLUGS:
            d = tdir / L.TOOLS[en]["slug"]
            d.mkdir(exist_ok=True)
            (d / "index.html").write_text(tool_page(B, L, en), encoding="utf-8")

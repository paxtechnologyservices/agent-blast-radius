"""Free n8n security workflow templates page, plus the JSON files and dev.to cover.

Source JSON lives in templates/n8n/ at the repo root. The build copies it to
docs/templates/n8n/ so GitHub Pages serves it, and copies the cover to
docs/assets/n8n-templates-cover.png under a stable name.
"""
from __future__ import annotations

import html
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_TEMPLATES = ROOT / "templates" / "n8n"
COVER_SRC = ROOT / "assets" / "devto" / "n8n-templates-cover.png"
COVER_NAME = "n8n-templates-cover.png"
PAGE_DATE = "2026-12-17"

AFFILIATE = "https://n8n.partnerlinks.io/0nhrm3ujg31k"

FILES = [
    "repo-agent-config-audit.json",
    "xrpl-evm-wallet-poisoning-watch.json",
    "github-cve-advisory-triage.json",
]


def gum(slug: str) -> str:
    return f"https://paxtechservices.gumroad.com/l/{slug}?utm_source=site&utm_medium=n8n-templates&utm_campaign=n8n-security-templates"


def dl(B, name: str) -> str:
    return B.u("templates/n8n/" + name)


def copy_files(B) -> None:
    dest = B.OUT / "templates" / "n8n"
    dest.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copy2(SRC_TEMPLATES / name, dest / name)
    if COVER_SRC.exists():
        B.ASSETS.mkdir(parents=True, exist_ok=True)
        shutil.copy2(COVER_SRC, B.ASSETS / COVER_NAME)


def sitemap_urls():
    return [("/n8n-templates/", "0.7", PAGE_DATE)]


def card(B, kicker: str, title: str, text: str, bullets: list[str], name: str) -> str:
    lis = "".join(f"<li>{html.escape(b)}</li>" for b in bullets)
    return f"""<div class="card reveal">
        <p class="kicker">{html.escape(kicker)}</p>
        <h3>{html.escape(title)}</h3>
        <p>{text}</p>
        <ul>{lis}</ul>
        <p><a class="btn" href="{html.escape(dl(B, name), True)}" download="{html.escape(name, True)}">Download JSON</a></p>
      </div>"""


def n8n_page(B) -> str:
    aff = html.escape(AFFILIATE, True)
    cards = "".join([
        card(
            B, "AI coding agent security", "1. Repo agent config audit",
            "See which AI agent and editor config files a GitHub repo carries, and which ones can run commands or loosen limits: MCP server files, Claude Code settings, hooks, VS Code tasks that run on folder open, devcontainer commands and npm install scripts.",
            ["Runs daily, manually, or from a webhook", "Ranks findings high to info, and skips findings already reported", "Secret values are never copied into the alert"],
            FILES[0],
        ),
        card(
            B, "Web3 and wallet security", "2. Wallet poisoning watch (EVM and XRPL)",
            "Watch public wallet addresses for zero-value and dust transfers, look-alike counterparties, and XRPL account setting changes. Read-only public endpoints, no keys, and every alert shows the full address.",
            ["Runs every 30 minutes", "First run records a baseline, later runs alert only on new activity", "Works on Ethereum, Base and other EVM chains, plus the XRP Ledger"],
            FILES[1],
        ),
        card(
            B, "IT and security ops", "3. CVE advisory triage",
            "Check GitHub Security Advisories and the CISA Known Exploited Vulnerabilities catalog against your list of packages and products. New hits arrive in one message with affected versions, fix versions and a triage checklist.",
            ["Runs daily", "KEV items are always included", "Each advisory is reported once"],
            FILES[2],
        ),
    ])
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Free n8n security workflows">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / n8n templates</p>
    <h1>Free n8n workflows for security checks that repeat</h1>
    <p class="lede">Import a JSON file, fill in one config node, and get a Slack or Discord alert when something needs a look. Built with n8n's standard nodes, no community nodes, no API keys needed for public data.</p>
    <p class="fine">Disclosure: this page contains an affiliate link to n8n Cloud. If you sign up through it, PTS may earn a commission at no extra cost to you. The templates also work on self-hosted n8n.</p>
    <p><a class="btn btn-ghost" href="{aff}" rel="sponsored noopener">Try n8n Cloud (affiliate link)</a> <a class="btn btn-ghost" href="#templates">See the templates</a></p>
  </div>
  </section>
  <section class="block block-tight" id="templates"><div class="wrap">
    <h2 class="sr-only">Templates</h2>
    <div class="cards">{cards}</div>
  </div></section>
  <section class="block"><div class="wrap-narrow"><article class="prose">
    <h2>How to import</h2>
    <ol>
      <li>Download a JSON file.</li>
      <li>In n8n, create a new workflow and choose <strong>Import JSON</strong> from the top right menu, or paste the JSON onto the canvas.</li>
      <li>Open the config node, fill in your values, and replace the alert webhook placeholder.</li>
      <li>Run it with the manual trigger, check the alert, then activate the workflow.</li>
    </ol>
    <p>Setup notes are on the canvas as sticky notes.</p>
    <h2>Good to know</h2>
    <ul>
      <li>These are heads-ups, not full security reviews. Nothing found does not mean safe.</li>
      <li>Public APIs and RPC endpoints have rate and range limits. The notes in each workflow explain them.</li>
      <li>Tested by importing and running on n8n 2.50.15.</li>
    </ul>
    <h2>Related from PTS</h2>
    <ul>
      <li><a href="{html.escape(gum('ship-it-safe'), True)}">Ship It Safe</a>: checklists for hardening AI coding agent setups</li>
      <li><a href="{html.escape(gum('ai-prompt-pack-it-security'), True)}">AI Prompt Pack for IT and security</a></li>
      <li><a href="{html.escape(gum('dont-get-drained'), True)}">Don't Get Drained (free)</a>: common crypto scam patterns, address poisoning included</li>
      <li><a href="https://github.com/paxtechnologyservices/agent-blast-radius">agent-blast-radius on GitHub</a>: free read-only tools for checking what a coding agent can reach</li>
    </ul>
  </article></div></section>
</main>"""
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": B.absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "n8n templates", "item": B.absurl("/n8n-templates/")},
        ],
    }
    collection = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Free n8n security workflows from PTS",
        "url": B.absurl("/n8n-templates/"),
        "isPartOf": {"@id": B.absurl("/#website")},
    }
    return B.page(
        "Free n8n security workflows from PTS",
        "Three free n8n workflow templates: audit AI agent config files in a GitHub repo, watch EVM and XRPL wallets for address poisoning, and triage CVEs against your stack.",
        "/n8n-templates/",
        body,
        [collection, crumbs],
        cta_medium="n8n-nav",
        sticky_medium="n8n-sticky",
    )


def build(B) -> None:
    copy_files(B)
    out = B.OUT / "n8n-templates"
    out.mkdir(exist_ok=True)
    (out / "index.html").write_text(n8n_page(B), encoding="utf-8")

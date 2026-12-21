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
PAGE_DATE = "2026-12-20"

AFFILIATE = "https://n8n.partnerlinks.io/0nhrm3ujg31k"

FILES = [
    "repo-agent-config-audit.json",
    "github-cve-advisory-triage.json",
    "xrpl-evm-wallet-poisoning-watch.json",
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
            B, "Coding agent governance", "1. Repo agent config audit (37 nodes)",
            "Scans the full recursive Git tree of a GitHub repo (including monorepo subdirectories) for editor and coding agent config files, then runs three parallel checks: Unicode and formatting hygiene, MCP and config governance, and SHA-256 baseline drift detection.",
            [
                "30 functional nodes + 7 sticky notes; daily schedule, manual, POST webhook, and Error Trigger",
                "Routes Critical/High findings to native GitHub Issues, Slack Block Kit alerts, and optional Discord",
                "Appends a compliance audit log row to Google Sheets and deduplicates across runs",
            ],
            FILES[0],
        ),
        card(
            B, "IT and security ops", "2. CVE advisory triage (50 nodes)",
            "Builds your stack from config and optional GitHub repository manifest discovery (package.json, requirements.txt, go.mod, Cargo.toml, pyproject.toml), then enriches across four feeds: GitHub Security Advisories, OSV.dev batch, CISA KEV, and FIRST EPSS.",
            [
                "42 functional nodes + 8 sticky notes; daily schedule, manual, POST webhook, and Error Trigger",
                "Scores advisories into P0 (KEV or Critical + high EPSS), P1, and P2 with SLA due dates",
                "Routes to native GitHub Issues, Slack, optional escalation email, Discord, and a Google Sheets register",
            ],
            FILES[1],
        ),
        card(
            B, "Web3 and wallet security", "3. Wallet poisoning watch: EVM and XRPL (45 nodes)",
            "Read-only dual-chain monitoring over public EVM and XRP Ledger JSON-RPC endpoints. Tracks ERC-20 Transfer, Approval, and ApprovalForAll logs on EVM alongside XRPL account_tx and account_info (RegularKey, Flags, SignerLists).",
            [
                "38 functional nodes + 7 sticky notes; every-30-minutes schedule, manual, POST webhook, and Error Trigger",
                "Classifies Critical account/approval changes, High lookalike spoofing and dust, and Medium/Info memos",
                "First run records a clean baseline; routes full untruncated addresses to Slack, Email, Discord, and Google Sheets",
            ],
            FILES[2],
        ),
    ])
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Free n8n security workflows">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / n8n templates</p>
    <h1>Free n8n workflows for security checks that repeat</h1>
    <p class="lede">Three production-grade, multi-branch n8n workflows built with native GitHub, Slack, Email, Google Sheets, Switch, Merge, and Error Trigger nodes. No community nodes required; public reads work without API keys.</p>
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
      <li>Open the config node at the start of the workflow, fill in your targets, and attach your Slack, GitHub, SMTP, or Google Sheets credentials to the integration nodes you want to use.</li>
      <li>In workflow settings, pick the workflow as its own Error Workflow so failed runs alert Slack.</li>
      <li>Run it with the manual trigger, verify the output, then activate the workflow.</li>
    </ol>
    <p>Detailed setup notes and color-coded stage guides are included directly on each canvas as sticky notes.</p>
    <h2>Good to know</h2>
    <ul>
      <li>These are automated heads-ups and governance checks, not full security audits. No findings does not guarantee safety.</li>
      <li>Public APIs and RPC endpoints have rate and block-range limits. The overview sticky note in each workflow explains them.</li>
      <li>Wallet poisoning watch is strictly read-only, handles zero private keys, and gives no financial advice.</li>
      <li>All three templates are statically validated and live-tested on n8n 2.50.15.</li>
    </ul>
    <h2>Related from PTS</h2>
    <ul>
      <li><a href="{html.escape(gum('ship-it-safe'), True)}">Ship It Safe</a>: checklists for hardening coding agent setups</li>
      <li><a href="{html.escape(gum('ai-prompt-pack-it-security'), True)}">Security Prompt Pack for IT and security</a></li>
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
        "Three free multi-branch n8n security workflows from PTS: audit repo coding agent configs, triage CVEs across GitHub/OSV/KEV/EPSS, and watch EVM and XRPL wallets for address poisoning.",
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

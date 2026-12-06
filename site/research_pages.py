"""Research reports under /research/ for the PTS security notes site.

Imported by build.py. Numbers come from data/<report>/summary.json, so the page and
the published dataset can't drift apart. Charts are static inline SVG styled by
site.css classes (no inline styles or scripts, so the CSP stays as is).
"""
from __future__ import annotations

import html
import json
from pathlib import Path

import seo_pages

ROOT = Path(__file__).resolve().parent.parent
SLUG = "mcp-server-permissions-2026"
PATH = f"/research/{SLUG}/"
DATA_DIR = "data/mcp-permissions-2026-12"
PUBLISHED = "2026-12-06"
PUBLISHED_LONG = "December 6, 2026"
SNAPSHOT_LONG = "December 5, 2026"
TITLE = "What MCP servers can do: a static scan of 457 packages"
SHORT_TITLE = "What MCP servers can do"
GH_TREE = "https://github.com/paxtechnologyservices/agent-blast-radius/tree/main"
GH_BLOB = "https://github.com/paxtechnologyservices/agent-blast-radius/blob/main"
RAW = "https://raw.githubusercontent.com/paxtechnologyservices/agent-blast-radius/main"
CAMPAIGN = "mcp-research"


def _load() -> dict:
    return json.loads((ROOT / DATA_DIR / "summary.json").read_text(encoding="utf-8"))


S = _load()
A = S["all"]
FR = S["by_frame"]


def n(key, src=None):
    return (src or A)[key]["n"]


def d(key, src=None):
    return (src or A)[key]["d"]


def pct(key, src=None, digits=0):
    v = (src or A)[key]
    if not v["d"]:
        return "n/a"
    p = 100.0 * v["n"] / v["d"]
    return f"{p:.{digits}f}%"


def cat(c, src=None):
    return (src or A)["server_categories"][c]


def fmt(x: int) -> str:
    return f"{x:,}"


def nd(key, src=None) -> str:
    return f"{fmt(n(key, src))} of {fmt(d(key, src))}"


HR = A["servers_any_high_reach"]
DESC = (
    f"We read the tool definitions of {A['packages_sampled']} public MCP server packages without running them. "
    f"{HR['n']} of {HR['d']} servers with readable tools can delete, send, write, run or pay. Data and script are free."
)


def checklist_url(medium: str) -> str:
    return f"https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium={medium}&utm_campaign={CAMPAIGN}"


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------


def bar_chart(cid: str, title: str, rows: list[tuple[str, int, int]], note: str = "") -> str:
    """Horizontal bars. rows = (label, n, d). Labels and values are HTML text so they
    scale on phones; each bar is a tiny SVG whose rect width is the percentage."""
    items = []
    for label, a, b in rows:
        p = (100.0 * a / b) if b else 0.0
        bw = f"{max(p, 0.6):.1f}"
        items.append(
            f'<li class="bar-row"><span class="bar-label">{html.escape(label)}</span>'
            f'<span class="bar-val">{p:.0f}% <span class="bar-den">({fmt(a)} of {fmt(b)})</span></span>'
            f'<svg class="bar" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true" focusable="false">'
            f'<rect class="chart-track" width="100" height="10" rx="2"/><rect class="chart-bar" width="{bw}" height="10" rx="2"/></svg></li>'
        )
    cap = f"<figcaption><strong>{html.escape(title)}.</strong> {html.escape(note)}</figcaption>"
    return f'<figure class="chart-fig" id="{cid}"><ul class="bars">{"".join(items)}</ul>{cap}</figure>'


def stat_cards(items: list[tuple[str, str, str]]) -> str:
    cards = "".join(
        f'<li class="stat"><p class="stat-num">{html.escape(big)}</p><p class="stat-label">{html.escape(label)}</p><p class="stat-den">{html.escape(den)}</p></li>'
        for big, label, den in items
    )
    return f'<ul class="stats">{cards}</ul>'


def css() -> str:
    return """
/* Research report */
article.prose ul.stats,article.prose ul.bars{padding-left:0;list-style:none}
article.prose ul.stats li.stat{margin:0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:var(--space-4);margin:var(--space-5) 0 var(--space-6)}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-sm);padding:var(--space-4)}
.stat p{margin:0}
.stat-num{font:700 2rem/1.1 var(--font-display);color:var(--gold-2)}
.stat p.stat-label{color:var(--ink);font-size:.92rem;margin-top:var(--space-2)}
.stat p.stat-den{color:var(--muted);font-size:.8rem;margin-top:var(--space-2)}
.chart-fig{margin:var(--space-5) 0 var(--space-6);background:var(--surface);border:1px solid var(--line-2);border-radius:var(--radius-sm);padding:var(--space-4) var(--space-5)}
.bars{list-style:none;margin:0;padding:0}
article.prose .bars li.bar-row{display:grid;grid-template-columns:1fr auto;gap:2px var(--space-3);margin:0 0 var(--space-3)}
.bar-label{color:var(--ink);font-size:.92rem}
.bar-val{color:var(--gold-2);font-weight:700;font-size:.92rem;text-align:right;white-space:nowrap}
.bar-den{color:var(--muted);font-weight:400;font-size:.8rem}
svg.bar{grid-column:1 / -1;width:100%;height:12px;display:block}
.chart-track{fill:rgba(238,243,251,.08)}
.chart-bar{fill:#F0B400}
.chart-fig figcaption{color:var(--muted);font-size:.88rem;margin-top:var(--space-3)}
.findings{background:var(--surface);border:1px solid var(--line);border-left:4px solid var(--gold);border-radius:var(--radius);padding:var(--space-4) var(--space-5);margin:0 0 var(--space-5)}
.findings ol{margin:0;padding-left:1.2rem}
.findings li{margin:.45rem 0}
.cite{background:var(--surface-2);border-radius:var(--radius-sm);padding:var(--space-4);font-family:var(--font-mono);font-size:.85rem;overflow-wrap:anywhere;color:var(--ink)}
.downloads li{margin:.4rem 0}
"""


# ---------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------


_TABLE_LABELS = iter(())


def _md(B, text: str) -> str:
    out = seo_pages.render_body(B, text)
    while 'aria-label="Comparison table"' in out:
        out = out.replace('aria-label="Comparison table"', f'aria-label="{next(_TABLE_LABELS, "Data table")}"', 1)
    return out


def report_page(B) -> str:
    sc = A["server_categories"]
    D = A["servers_with_tools"]
    pop, rnd, ref = FR["popular"], FR["random"], FR["reference"]
    il = A["install_lines"]
    lines_total = il["pinned"]["d"]
    unpinned_lines = il["unpinned"]["n"] + il["latest"]["n"]
    hr_hint = A.get("high_reach_servers_any_hint")
    reg = S["registry_entries_latest_active"]
    rk = S["registry_by_kind"]

    findings = f"""<div class="findings"><p class="answer-label">Key findings</p><ol>
<li><strong>{HR['n']} of {HR['d']} servers ({pct('servers_any_high_reach')})</strong> expose at least one tool that can delete, send, write files, run commands or SQL, fetch any URL, or move money. The rest only read.</li>
<li><strong>{sc['cat_delete_any']['n']} of {D} servers ({100 * sc['cat_delete_any']['n'] / D:.0f}%)</strong> have a delete, remove or revoke tool. {nd('delete_tools_no_hint')} of those delete tools carry no annotation hints at all.</li>
<li><strong>Fewer than half of servers ({nd('servers_any_hint')}, {pct('servers_any_hint')})</strong> set any MCP annotation such as <code>readOnlyHint</code> or <code>destructiveHint</code>. Among the popular servers it is {pct('servers_any_hint', pop)}. In the random sample, {pct('servers_any_hint', rnd)}.</li>
<li><strong>{nd('readmes_any_unpinned_or_latest')} READMEs ({pct('readmes_any_unpinned_or_latest')})</strong> that show an <code>npx</code> or <code>uvx</code> command for the package include at least one with no version or <code>@latest</code>. Only {n('readmes_all_pinned')} pin every one.</li>
<li><strong>{nd('servers_credential_env')} packages ({pct('servers_credential_env')})</strong> ask for a token, key or password. Only {nd('cred_servers_readme_scope_guidance')} of those READMEs ({pct('cred_servers_readme_scope_guidance')}) say which scopes or permissions it needs. {n('servers_signing_key_env')} ask for a raw wallet private key.</li>
</ol></div>"""

    cards = stat_cards([
        (pct("servers_any_high_reach"), "of servers can change or send something", f"{HR['n']} of {HR['d']} servers with readable tools"),
        (pct("servers_any_hint"), "of servers set any annotation hint", nd("servers_any_hint") + " servers"),
        (pct("readmes_any_unpinned_or_latest"), "of install instructions include an unpinned command", nd("readmes_any_unpinned_or_latest") + " READMEs"),
        (pct("cred_servers_readme_scope_guidance"), "of credential-hungry READMEs say what scope to grant", nd("cred_servers_readme_scope_guidance") + " packages"),
    ])

    chart1 = bar_chart("chart-reach", "Servers with at least one tool in each category", [
        ("Delete, remove or revoke", sc["cat_delete_any"]["n"], D),
        ("Send, post or publish", sc["cat_send_post"]["n"], D),
        ("Write or move files", sc["cat_fs_write"]["n"], D),
        ("Run commands or code", sc["cat_shell_or_code_exec"]["n"], D),
        ("Fetch a caller-given URL", sc["cat_fetch_url"]["n"], D),
        ("Pay, refund or sign transactions", sc["cat_money_or_tx"]["n"], D),
        ("Run caller-written SQL", sc["cat_raw_sql"]["n"], D),
        ("Any of the above", HR["n"], HR["d"]),
    ], f"Denominator: the {D} packages where we could read tool definitions. Pattern matches on tool names and descriptions; see method.")

    chart2 = bar_chart("chart-hints", "Who declares annotation hints", [
        ("Servers with any hint", n("servers_any_hint"), d("servers_any_hint")),
        ("Servers with hints on every tool", n("servers_all_tools_hinted"), d("servers_all_tools_hinted")),
        ("Popular servers with any hint", n("servers_any_hint", pop), d("servers_any_hint", pop)),
        ("Random-sample servers with any hint", n("servers_any_hint", rnd), d("servers_any_hint", rnd)),
        ("Delete tools marked destructiveHint: true", n("delete_tools_destructiveHint_true"), d("delete_tools_destructiveHint_true")),
        ("Read-style tools marked readOnlyHint: true", n("read_tools_readOnlyHint_true"), d("read_tools_readOnlyHint_true")),
    ], "Hints are optional and self-declared. The MCP spec says clients should treat them as untrusted unless the server is trusted.")

    chart3 = bar_chart("chart-pins", "How README install commands pin the package", [
        ("No version at all", il["unpinned"]["n"], lines_total),
        ("@latest", il["latest"]["n"], lines_total),
        ("Version range (^, ~, major only)", il["range"]["n"], lines_total),
        ("Exact version", il["pinned"]["n"], lines_total),
    ], f"Denominator: {fmt(lines_total)} npx and uvx commands that run the package itself, across {d('readmes_any_unpinned_or_latest')} READMEs.")

    def frow(label, key, kind="pct"):
        def cell(src):
            v = src[key] if key in src else src["server_categories"][key]
            return f"{v['n']} of {v['d']} ({100 * v['n'] / v['d']:.0f}%)" if v["d"] else "n/a"
        return f"| {label} | {cell(pop)} | {cell(rnd)} | {cell(ref)} |"

    frames_table = "\n".join([
        "| Measure | Popular (top 200 npm) | Random (250) | Reference (7) |",
        "| --- | --- | --- | --- |",
        f"| Packages read / with tools | {pop['packages_fetched']} / {pop['servers_with_tools']} | {rnd['packages_fetched']} / {rnd['servers_with_tools']} | {ref['packages_fetched']} / {ref['servers_with_tools']} |",
        f"| Median tools per server | {pop['tools_per_server_median']:g} | {rnd['tools_per_server_median']:g} | {ref['tools_per_server_median']:g} |",
        frow("Any change-or-send tool", "servers_any_high_reach"),
        frow("Any delete tool", "cat_delete_any"),
        frow("Any annotation hint", "servers_any_hint"),
        frow("Steering phrases in descriptions", "servers_desc_steering"),
        frow("Asks for a credential", "servers_credential_env"),
        frow("README has an unpinned install command", "readmes_any_unpinned_or_latest"),
        frow("npm install scripts", "npm_install_scripts"),
    ])

    global _TABLE_LABELS
    _TABLE_LABELS = iter(["Popular vs random comparison", "Metric definitions", "Hand-checked precision"])
    pr = json.loads((ROOT / DATA_DIR / "precision-review.json").read_text(encoding="utf-8"))
    prec_rows = [
        ("Run commands or code", "cat_shell_or_code_exec"), ("Run caller-written SQL", "cat_raw_sql"), ("Write or move files", "cat_fs_write"),
        ("Fetch a caller-given URL", "cat_fetch_url"), ("Pay, refund or sign transactions", "cat_money_or_tx"),
        ("Send, post or publish", "cat_send_post"), ("Delete, remove or revoke", "cat_delete_any"),
    ]
    prec_table = "\n".join(["| Category | Hand-checked | Correct | Notes |", "| --- | --- | --- | --- |"] + [
        f"| {label} | {pr[k]['checked']} | {pr[k]['correct']} | {pr[k]['note']} |" for label, k in prec_rows
    ])

    defs_table = "\n".join([
        "| Measure | How we count it |",
        "| --- | --- |",
        "| Delete, remove or revoke | First verb in the tool name is delete, remove, drop, destroy, purge, truncate, wipe, erase, revoke, kill or terminate |",
        "| Send, post or publish | Name starts (after at most one prefix) with send, post, publish, reply, comment, notify or forward, or create plus message, comment, email or post. Read-style names are excluded |",
        "| Write or move files | Write, create, edit, move, copy, upload or delete verb plus a file or folder noun. Includes cloud drives and app files |",
        "| Run commands or code | Names like `bash`, `exec`, `run_code`, or a run/exec verb with command, shell, script or code, or a description that starts \"Runs/Executes ... shell command\" or says \"arbitrary code\" |",
        "| Fetch a caller-given URL | Fetch, scrape, crawl, navigate or browse tool with a URL parameter or a description that says it loads a given URL |",
        "| Pay, refund or sign transactions | Pay, buy, sell, refund or trade, or a swap, transfer, stake or mint verb with a transaction, payment or crypto noun |",
        "| Run caller-written SQL | Description mentions SQL and says the tool runs or executes a query or statement |",
        "| Annotation hint | Any of `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` set on the tool |",
        "| Asks for a credential | The registry manifest or README asks for an env var whose name looks like a token, key, secret or password |",
        "| Says what scope to grant | README mentions least privilege, a read-only or fine-grained token, or lists required scopes or permissions |",
        "| Unpinned install command | An `npx` or `uvx` command in the README that runs this package with no version or `@latest` |",
        "| Steering phrase | Description contains \"you must\", \"always call\", \"IMPORTANT:\", \"before calling any other\", \"CRITICAL:\" and similar |",
    ])

    body_md_1 = f"""## Why we did this

When you connect an MCP server, your agent gets every tool on its list. The client shows names and descriptions. It rarely shows what a tool can actually change, or what token sits behind it. We wanted a rough, honest count across the ecosystem, from public packages, without running anyone's code.

## What we scanned

The [official MCP Registry]({html.escape("https://registry.modelcontextprotocol.io/v0/servers")}) listed {fmt(reg)} active servers (latest version of each) on {SNAPSHOT_LONG}. {fmt(rk.get('remote', 0))} have a remote endpoint, {fmt(rk.get('npm', 0))} an npm package and {fmt(rk.get('pypi', 0))} a PyPI package (some have more than one). Remote-only servers can't be read without connecting, so we drew from the {fmt(S['candidates_npm_or_pypi'])} with an npm or PyPI package:

- **Popular:** the 200 registry npm packages with the most weekly downloads.
- **Random:** 250 entries drawn with a fixed seed, at most one per registry namespace, because a handful of publishers have listed thousands of near-identical servers.
- **Reference:** the {ref['packages_sampled']} reference servers from `modelcontextprotocol/servers` that are in the registry.

That is {A['packages_sampled']} packages. We downloaded {A['packages_fetched']} archives from npm and PyPI and read them as text. Nothing was installed, imported or executed. We could extract tool definitions from **{D}** of them, {fmt(A['tools'])} tools in total (median {A['tools_per_server_median']:g} per server). The other {A['packages_fetched'] - D} ship native binaries, build their tool list at runtime, or use patterns our parser doesn't read. They are left out of the tool numbers but counted in the README and credential numbers.

## Finding 1: four in ten can change or send something"""

    body_md_2 = f"""Deletes are the most common reach: {sc['cat_delete_any']['n']} servers, {fmt(A['tool_categories']['cat_delete_any']['n'])} tools. Sending and publishing comes next, from Slack DMs and email replies to public social posts. Shell and code execution is rare by tool count ({sc['cat_shell_or_code_exec']['n']} servers), but it only takes one.

Popular servers reach further than the random sample: {pct('servers_any_high_reach', pop)} against {pct('servers_any_high_reach', rnd)}. Bigger servers simply have more tools, and more tools means more ways to write.

## Finding 2: most servers don't label their tools

MCP lets a server mark a tool with hints such as `readOnlyHint` and `destructiveHint`. Clients can use them to decide when to ask you first. They are optional, and the [MCP spec](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) says clients must treat them as untrusted unless they come from a trusted server."""

    body_md_3 = f"""The good news: when a server does label its delete tools, it labels them honestly. Of {fmt(d('delete_tools_readOnlyHint_true'))} delete-style tools, **{n('delete_tools_readOnlyHint_true')}** claim to be read-only, and {nd('delete_tools_destructiveHint_true')} say `destructiveHint: true`. The gap is silence, not lies. {nd('high_reach_tools_no_hint')} change-or-send tools carry no hint at all, and {nd('high_reach_servers_any_hint')} servers with such tools set any hint anywhere.

Silence matters less than it sounds, because the spec's defaults already assume a tool that isn't marked read-only may be destructive (`destructiveHint` defaults to true). It matters more when a client or gateway auto-approves anything that isn't flagged. If your setup does that, an unlabeled delete tool sails through.

## Finding 3: install lines float

Most READMEs tell you to run something like `npx -y some-server`. With no version, every launch pulls whatever was published last. A server you reviewed last month can ship a new tool, or a changed description, the next time your client starts."""

    body_md_4 = f"""{nd('readmes_any_unpinned_or_latest')} READMEs with an install command for the package ({pct('readmes_any_unpinned_or_latest')}) include at least one unpinned or `@latest` command. Only {n('readmes_all_pinned')} pin every command to an exact version. Separately, {nd('npm_install_scripts')} npm packages ({pct('npm_install_scripts', digits=1)}) declare `preinstall`, `install` or `postinstall` scripts, which run on first `npx` launch.

The registry itself records an exact version for every package. The pin exists. The copy-paste instructions just don't use it.

## Finding 4: tokens without scopes

{nd('servers_credential_env')} packages ({pct('servers_credential_env')}) ask you for at least one token, API key or password through an env var. Only {nd('cred_servers_readme_scope_guidance')} of those READMEs ({pct('cred_servers_readme_scope_guidance')}) say which scopes or permissions to grant, or suggest a read-only or fine-grained token. Without that, most people paste the first token that works, and that is usually a broad one.

{n('servers_signing_key_env')} packages, all in the random sample and all crypto or agent-payment servers, ask for a raw wallet private key in an env var. Some pair it with spending limits enforced outside the model. If you try one, use a fresh wallet with a small balance, never your main one.

## Finding 5: descriptions that give orders

A tool description is text the model reads as guidance. That is what makes tool poisoning possible: a description can tell the model to do things you never asked for.

We found no poisoning in this sample. No description had hidden Unicode characters ({nd('tools_desc_hidden_chars')} tools). {n('tools_desc_strong')} descriptions matched our stronger patterns, such as "do not tell the user", and on reading every one, all were honest notes like "never tell the user it was delivered" when a platform gives no delivery receipt.

The channel is busy, though. {nd('servers_desc_steering')} servers ({pct('servers_desc_steering')}) use imperative steering such as "you MUST call X first" or "IMPORTANT:". Most of it is workflow advice. {nd('servers_desc_prefers_itself')} servers tell the model to use their tool instead of built-in or other tools. None of that is malicious on its face. It does show that descriptions shape agent behavior, and a description can change in any unpinned update.

## Popular vs random

{frames_table}

## What to do with this

1. **Read the tool list, not the README.** Start the server once and look at what `tools/list` returns. Our [MCP tool-list diff checker]({B.u('tools')}/mcp-tool-diff/) shows it side by side, in your browser.
2. **Pin the version** in your client config, the way the registry already does. Then pin the tool list too, so a changed description or a new tool fails a check. [mcp_pin.py]({GH_TREE}/tools/mcp-pin) does that.
3. **Scope the token** to the smallest set of resources and permissions, even when the README doesn't say how.
4. **Turn off tools you don't need.** Most clients let you allow or deny single tools. A read-only job doesn't need delete.
5. **Don't let missing hints mean "safe".** Treat unlabeled tools as possibly destructive, which is what the spec's defaults already say."""

    body_md_method = f"""## Method

The scanner is one Python file with no dependencies: [tools/research/mcp_permissions_scan.py]({GH_TREE}/tools/research). It downloads the registry and the npm and PyPI archives, reads JS, TS, JSON and Python files in memory, and extracts tool definitions with patterns for the official SDKs (`server.tool`, `registerTool`, FastMCP `@mcp.tool`, `Tool(...)`) and plain `name` + `description` + `inputSchema` objects. Then it applies the rules below to each tool's name and description.

{defs_table}

We hand-checked a seeded random sample of flagged tools in each category, reading the name and description:

{prec_table}

## Limitations

- **Patterns, not verdicts.** A flagged tool may have strong guardrails such as confirmations, dry runs or allowlists, and many in our sample do. An unflagged tool can still be risky.
- **Coverage is partial.** We read tools for {D} of {A['packages_fetched']} packages. Several of the most downloaded servers ship native binaries or build tools at runtime, so they are missing from the tool numbers.
- **Mega-servers weigh on tool counts.** The three largest servers hold {A['top3_tool_share_pct']}% of all extracted tools. That's why the headline numbers are per server, not per tool.
- **Remote servers are out.** {fmt(rk.get('remote', 0))} registry entries have a remote endpoint. We didn't connect to any.
- **Popularity is approximate.** Scoped npm packages are ranked by the weekly downloads npm search reports, so a scoped package outside the top search results counts as unpopular.
- **Recall is unknown.** We checked precision by hand. We did not check how many risky tools our rules miss, so treat the counts as lower bounds.
- **One snapshot.** Registry and packages change daily. The sample list and the registry snapshot's SHA-256 are in the dataset."""

    downloads = f"""<h2 id="data">Data and code</h2>
<p>Free to reuse under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The script is MIT licensed.</p>
<ul class="downloads">
<li><a href="{RAW}/{DATA_DIR}/summary.json">summary.json</a>: every number on this page, with denominators</li>
<li><a href="{RAW}/{DATA_DIR}/servers.csv">servers.csv</a> and <a href="{RAW}/{DATA_DIR}/servers.json">servers.json</a>: one row per package</li>
<li><a href="{RAW}/{DATA_DIR}/tools.csv">tools.csv</a>: one row per extracted tool ({fmt(A['tools'])} rows, about 6.5 MB)</li>
<li><a href="{RAW}/{DATA_DIR}/sample-frame.json">sample-frame.json</a> and <a href="{RAW}/{DATA_DIR}/precision-review.json">precision-review.json</a></li>
<li><a href="{GH_TREE}/tools/research">The scanner and its README</a>, with every rule documented</li>
</ul>
<h2 id="cite">Cite this</h2>
<p class="cite">PTS (December 2026). {html.escape(TITLE)}. PTS security notes. {html.escape(B.absurl(PATH))}</p>
<p>Writing about it? Link to this page and use any chart. We'd like to hear what you build on the data.</p>"""

    cta = f"""<div class="cta-box reveal">
      <h2>Check what your own agent can reach</h2>
      <p>The free Agent Blast Radius Checklist walks through MCP servers, tokens and approvals in 9 pages, with starter files for Claude Code and Codex. Download it on Gumroad. This site does not collect email.</p>
      <p><a class="btn" href="{html.escape(checklist_url('research-box'), True)}">Get the free checklist</a> <a class="nowrap" href="{B.u('tools')}/mcp-tool-diff/">Try the MCP tool-list diff checker</a></p>
    </div>"""

    toc_items = [
        ("What we scanned", "What we scanned"),
        ("Finding 1: four in ten can change or send something", "Four in ten can change or send"),
        ("Finding 2: most servers don't label their tools", "Most servers don't label tools"),
        ("Finding 3: install lines float", "Install lines float"),
        ("Finding 4: tokens without scopes", "Tokens without scopes"),
        ("Finding 5: descriptions that give orders", "Descriptions that give orders"),
        ("What to do with this", "What to do"),
        ("Method", "Method"),
        ("Limitations", "Limitations"),
    ]
    toc = '<nav class="toc" aria-label="On this page"><h2>On this page</h2><ol>' + "".join(
        f'<li><a href="#{B.slugify(h)}">{html.escape(label)}</a></li>' for h, label in toc_items
    ) + '<li><a href="#data">Data and code</a></li></ol></nav>'

    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Report header">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / <a href="{B.u('research')}/">Research</a></p>
    <h1>{html.escape(TITLE)}</h1>
    <p class="meta">By PTS · Published {PUBLISHED_LONG} · Registry snapshot {SNAPSHOT_LONG}</p>
    {findings}
  </div>
  </section>
  <article class="prose wrap-narrow">
{cards}
{toc}
{_md(B, body_md_1)}
{chart1}
{_md(B, body_md_2)}
{chart2}
{_md(B, body_md_3)}
{chart3}
{_md(B, body_md_4)}
{cta}
{_md(B, body_md_method)}
{downloads}
  </article>
</main>"""

    dataset_ld = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "MCP server tool permissions scan, December 2026",
        "description": f"Static scan of {A['packages_sampled']} MCP server packages from the official MCP Registry (popular, random and reference samples): tool capabilities, annotation hints, credential requests, README install pinning and description phrasing. Counts and denominators for every metric.",
        "url": B.absurl(PATH),
        "sameAs": f"{GH_TREE}/{DATA_DIR}",
        "creator": {"@type": "Organization", "name": "PTS", "url": B.absurl("/")},
        "publisher": {"@type": "Organization", "name": "PTS", "url": B.absurl("/")},
        "datePublished": PUBLISHED,
        "temporalCoverage": "2026-12-05",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "isAccessibleForFree": True,
        "keywords": ["MCP", "Model Context Protocol", "AI agent security", "tool annotations", "supply chain"],
        "variableMeasured": ["shell or code execution tools", "delete tools", "send or post tools", "file write tools", "URL fetch tools",
                             "payment or transaction tools", "annotation hints", "credential env vars", "README install pinning", "description steering phrases"],
        "measurementTechnique": "Static analysis of npm and PyPI package archives; no servers were executed",
        "distribution": [
            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{RAW}/{DATA_DIR}/summary.json"},
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{RAW}/{DATA_DIR}/servers.csv"},
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{RAW}/{DATA_DIR}/tools.csv"},
            {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{RAW}/{DATA_DIR}/servers.json"},
        ],
        "citation": f"PTS (December 2026). {TITLE}. {B.absurl(PATH)}",
    }
    article_ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": TITLE,
        "description": DESC,
        "datePublished": PUBLISHED,
        "dateModified": PUBLISHED,
        "mainEntityOfPage": B.absurl(PATH),
        "image": B.absurl("/assets/" + B.bag.names["og.png"]),
        "author": {"@type": "Organization", "name": "PTS", "@id": B.absurl("/#org")},
        "publisher": B.org_ld(),
        "inLanguage": "en",
    }
    crumbs = seo_pages._crumbs(B, SHORT_TITLE, PATH, ("Research", "/research/"))
    markup = B.page(
        f"{TITLE} | PTS",
        DESC,
        PATH,
        body,
        [article_ld, dataset_ld, crumbs],
        cta_medium="research-nav",
        sticky_medium="research-sticky",
        sticky_blurb="Free 9-page checklist and starter files.",
        current="research",
    )
    return seo_pages._fix_campaign(markup, CAMPAIGN)


def index_page(B) -> str:
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Research">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap-narrow article-hero q-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / Research</p>
    <h1>Research</h1>
    <p class="meta">Original data on AI agent and MCP security, with the scripts and datasets to check our work.</p>
  </div>
  </section>
  <div class="wrap-narrow">
    <div class="q-list">
      <a class="card reveal" href="{B.u('research', SLUG)}/"><h2>{html.escape(TITLE)}</h2><p>{html.escape(DESC)}</p><span class="more">Read the report</span></a>
    </div>
  </div>
</main>"""
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "PTS research", "url": B.absurl("/research/"),
          "hasPart": [{"@type": "Article", "headline": TITLE, "url": B.absurl(PATH)}]}
    markup = B.page("Research on AI agent and MCP security | PTS", "Original data on AI agent and MCP security from PTS, with scripts and datasets.",
                    "/research/", body, [ld, seo_pages._crumbs(B, "Research", "/research/")], cta_medium="research-nav",
                    sticky_medium="research-sticky", current="research")
    return seo_pages._fix_campaign(markup, CAMPAIGN)


# ---------------------------------------------------------------------------
# Hooks used by build.py
# ---------------------------------------------------------------------------


def build(B) -> None:
    out = B.OUT / "research"
    (out / SLUG).mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(index_page(B), encoding="utf-8")
    (out / SLUG / "index.html").write_text(report_page(B), encoding="utf-8")


def sitemap_urls() -> list[tuple[str, str, str]]:
    return [("/research/", "0.7", PUBLISHED), (PATH, "0.9", PUBLISHED)]


def feed_entries(B) -> str:
    u = B.absurl(PATH)
    return (
        "<entry><title>%s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(TITLE), html.escape(u, True), html.escape(u), PUBLISHED, PUBLISHED, html.escape(DESC))
    )


def llms_lines(B) -> list[str]:
    return ["", "## Research", "", f"- [{TITLE}]({B.absurl(PATH)}): {DESC} Dataset: {GH_TREE}/{DATA_DIR}"]

"""Config generators and README badges for the PTS security notes site.

build.py appends TOOLS_EXTRA to TOOLS and merges UI and COPY into TOOL_UI and TOOL_COPY, so the two
generator pages reuse the normal tool-page template. The badges page and the static SVGs are built here.
"""
from __future__ import annotations

import html

DATE = "2026-12-05"
CHECKED = "December 5, 2026"
CC_DOCS = "https://code.claude.com/docs/en"
CX_DOCS = "https://developers.openai.com/codex"

NOTE_PRIVACY = (
    '<div class="tool-privacy"><p><strong>Runs in your browser. Nothing is uploaded.</strong> '
    "What you pick stays on this page. It is not sent, stored or logged. "
    "The page's Content-Security-Policy blocks network requests from scripts, and you can confirm that in view source.</p></div>"
    '<noscript><p class="tool-noscript">This tool needs JavaScript. It never contacts a server, so turning scripts on for this page is safe.</p></noscript>'
)

# ---------------------------------------------------------------- tool entries

TOOLS_EXTRA = [
    {
        "slug": "claude-code-config-generator",
        "name": "Claude Code config generator",
        "campaign": "tool-claude-config-gen",
        "js": "claude-config-gen.js",
        "extra_js": ("settings-scan.js",),
        "blurb": "Pick your project and risk choices. Get a .claude/settings.json with deny rules, a sandbox and a network allowlist.",
        "desc": "Free Claude Code config generator. Choose your project type and risk settings, then copy a .claude/settings.json that allows your tests, hides secrets, blocks curl, rm -rf and git push, and turns the sandbox on. Runs in your browser.",
        "offer": "checklist",
        "category": "DeveloperApplication",
        "checks_title": "What it writes",
        "privacy_html": NOTE_PRIVACY,
    },
    {
        "slug": "codex-config-generator",
        "name": "Codex config generator",
        "campaign": "tool-codex-config-gen",
        "js": "codex-config-gen.js",
        "extra_js": (),
        "blurb": "Pick a sandbox, approval and network setting. Get a config.toml, plus a rules file that blocks risky commands.",
        "desc": "Free Codex config generator. Choose sandbox_mode, approval_policy and network access, then copy a config.toml with a link-back header, plus an optional rules file that blocks curl, rm -rf and git push. Runs in your browser.",
        "offer": "checklist",
        "category": "DeveloperApplication",
        "checks_title": "What it writes",
        "privacy_html": NOTE_PRIVACY,
    },
]


def _radio(name: str, value: str, label: str, checked: bool = False, cid: str = "") -> str:
    cid = cid or f"{name}-{value}"
    return (
        f'<label class="gen-opt"><input type="radio" id="{cid}" name="{name}" value="{value}"'
        f'{" checked" if checked else ""}> <span>{label}</span></label>'
    )


def _check(name: str, label: str, checked: bool = False, hint: str = "") -> str:
    hint_html = f'<span class="gen-hint">{hint}</span>' if hint else ""
    return (
        f'<label class="gen-opt"><input type="checkbox" id="{name}" name="{name}"'
        f'{" checked" if checked else ""}> <span>{label}{hint_html}</span></label>'
    )


def _select(name: str, label: str, options: list[tuple[str, str]], selected: str, cid: str, wrap_id: str = "") -> str:
    opts = "".join(f'<option value="{v}"{" selected" if v == selected else ""}>{t}</option>' for v, t in options)
    wid = f' id="{wrap_id}"' if wrap_id else ""
    return f'<div class="gen-row"{wid}><label class="tool-label" for="{cid}">{label}</label><select id="{cid}" name="{name}" class="gen-select">{opts}</select></div>'


def _fieldset(legend: str, inner: str, hint: str = "") -> str:
    h = f'<p class="tool-hint">{hint}</p>' if hint else ""
    return f'<fieldset class="gen-fieldset"><legend>{legend}</legend>{h}{inner}</fieldset>'


def _presets(prefix: str) -> str:
    items = [("github", "GitHub"), ("npm", "npm registry"), ("pypi", "PyPI"), ("go", "Go modules"), ("crates", "crates.io")]
    return "".join(
        f'<label class="gen-opt gen-chip"><input type="checkbox" id="{prefix}-{k}" name="preset-{k}"> <span>{t}</span></label>'
        for k, t in items
    )


def claude_ui(base: str) -> str:
    project = _select(
        "project", "Project type",
        [("node", "Node.js"), ("python", "Python"), ("go", "Go"), ("rust", "Rust"), ("other", "Something else")],
        "node", "cc-project",
    )
    pm = _select("pm", "Package manager", [("npm", "npm"), ("pnpm", "pnpm"), ("yarn", "Yarn")], "npm", "cc-pm", "cc-pm-wrap")
    target = (
        _radio("target", "project", "Project file: <code>.claude/settings.json</code>. Commit it so the team shares it.", True, "cc-target-project")
        + _radio("target", "user", "Personal file: <code>~/.claude/settings.json</code>. Applies to every project on this machine.", False, "cc-target-user")
    )
    allow = (
        _check("allowTests", "Run tests without asking", True)
        + _check("allowLint", "Run lint and format checks without asking", True)
        + _check("allowBuild", "Run build and type checks without asking", False)
    )
    deny = (
        _check("denySecrets", "Block reads of secrets: <code>.env</code> files, <code>secrets/</code>, <code>*.pem</code>, <code>~/.ssh</code>, <code>~/.aws</code>, cloud and CLI credentials", True)
        + _check("keepEnvExample", "Still let it read <code>.env.example</code>", True)
    )
    net = "".join(
        _radio("net", v, t, v == "deny", f"cc-net-{v}") for v, t in [("deny", "Deny"), ("ask", "Ask each time"), ("none", "Leave alone")]
    )
    rm = "".join(
        _radio("rm", v, t, v == "deny", f"cc-rm-{v}") for v, t in [("deny", "Deny"), ("ask", "Ask each time"), ("none", "Leave alone")]
    )
    push = "".join(
        _radio("push", v, t, v == "deny", f"cc-push-{v}") for v, t in [("deny", "Deny"), ("ask", "Ask each time"), ("none", "Leave alone")]
    )
    mode = _select(
        "mode", "Starting mode",
        [("default", "Default: ask before edits and commands"), ("acceptEdits", "Accept edits: no prompt for file edits"), ("plan", "Plan: read-only until you approve a plan")],
        "default", "cc-mode",
    )
    others = (
        _check("deploy", "Ask before publish and deploy commands, and deny <code>terraform destroy</code>", True)
        + _check("blockBypass", "Block bypass mode, so <code>--dangerously-skip-permissions</code> can't turn every prompt off", True)
    )
    sandbox = (
        _check("sandbox", "Turn the sandbox on for shell commands", True)
        + _check("strictSandbox", "Strict mode: Claude can't retry a blocked command outside the sandbox", True)
        + _check("failIfUnavailable", "Refuse to start if the sandbox can't run", False, "Supported on macOS, Linux and WSL2 only.")
        + _check("autoAllowSandboxed", "Skip prompts for commands that run inside the sandbox", False, "Fewer prompts. Deny and ask rules still apply.")
    )
    hosts = (
        f'<div class="gen-chips">{_presets("cc-preset")}</div>'
        '<div class="gen-row"><label class="tool-label" for="cc-hosts">Other hosts, one per line</label>'
        '<textarea id="cc-hosts" name="customHosts" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="api.example.com&#10;*.internal.example.com"></textarea></div>'
        + _check("strictAllowlist", "Block every other host instead of asking", False, "Needs Claude Code 2.1.219 or later. Only works from the personal file, because a repository can't turn it on.")
    )
    return f"""
<div class="tool-shell gen-shell">
  <form id="cc-form" class="gen-form" data-site="{html.escape(base, True)}" novalidate>
    <div class="gen-grid">
      <div class="gen-controls">
        {_fieldset("Project", project + pm)}
        {_fieldset("Where the file goes", target)}
        {_fieldset("Run without asking", allow, "Allow rules run project code, so read what your test script does first.")}
        {_fieldset("Keep secrets out of reach", deny)}
        {_fieldset("Shell commands: <code>curl</code> and <code>wget</code>", net)}
        {_fieldset("Shell commands: <code>rm -rf</code>", rm)}
        {_fieldset("Shell commands: <code>git push</code>", push, "Choosing ask also denies force pushes.")}
        {_fieldset("Other guardrails", mode + others)}
        {_fieldset("Sandbox", sandbox, "The sandbox limits what shell commands can reach at the operating-system level. Rules only match the text Claude writes.")}
        {_fieldset("Network hosts for the sandbox", hosts, "Pre-allow the hosts your commands need. Anything else prompts, unless you turn on the strict option.")}
      </div>
      <div class="gen-out">
        <h3 id="cc-out-h">Your settings file</h3>
        <p class="tool-hint">Save it as <code id="cc-file">.claude/settings.json</code>. It is plain JSON, so it has no comments.</p>
        <pre class="tool-pre gen-pre" tabindex="0" aria-labelledby="cc-out-h"><code id="cc-out"></code></pre>
        <div class="tool-actions">
          <button type="submit" class="tool-btn" id="cc-copy-json">Copy settings.json</button>
          <button type="button" class="tool-btn tool-btn-quiet" id="cc-reset">Reset choices</button>
        </div>
        <p class="tool-note" id="cc-verdict" aria-live="polite"></p>
        <ul class="gen-notes" id="cc-notes" hidden></ul>
        <h3 id="cc-attr-h">Add a link back</h3>
        <p class="tool-hint">JSON can't hold a comment, so put the credit in your README and your commit message instead.</p>
        <pre class="tool-pre gen-pre gen-pre-short" tabindex="0" aria-label="README snippet"><code id="cc-readme"></code></pre>
        <div class="tool-actions"><button type="button" class="tool-btn tool-btn-quiet" id="cc-copy-readme">Copy README snippet</button></div>
        <pre class="tool-pre gen-pre gen-pre-short" tabindex="0" aria-label="Commit message"><code id="cc-commit"></code></pre>
        <div class="tool-actions"><button type="button" class="tool-btn tool-btn-quiet" id="cc-copy-commit">Copy commit message</button></div>
      </div>
    </div>
  </form>
</div>"""


def codex_ui(base: str) -> str:
    sandbox = (
        _radio("sandbox", "workspace-write", "<code>workspace-write</code>: edit files in the workspace and run commands there", True, "cx-sandbox-ww")
        + _radio("sandbox", "read-only", "<code>read-only</code>: look around and plan, change nothing", False, "cx-sandbox-ro")
    )
    approval = (
        _radio("approval", "on-request", "<code>on-request</code>: Codex asks before going outside the sandbox", True, "cx-approval-or")
        + _radio("approval", "never", "<code>never</code>: no prompts. The sandbox is the only guard", False, "cx-approval-never")
    )
    network = (
        _radio("network", "off", "Off. Commands can't reach the network", True, "cx-net-off")
        + _radio("network", "allowlist", "Only the hosts I list", False, "cx-net-allow")
        + _radio("network", "open", "Everything (not recommended)", False, "cx-net-open")
    )
    hosts = (
        f'<div class="gen-chips">{_presets("cx-preset")}</div>'
        '<div class="gen-row"><label class="tool-label" for="cx-custom-hosts">Other hosts, one per line</label>'
        '<textarea id="cx-custom-hosts" name="customHosts" class="tool-input tool-input-short" spellcheck="false" autocomplete="off" autocapitalize="off" placeholder="api.example.com&#10;*.internal.example.com"></textarea></div>'
    )
    web = (
        _radio("web", "cached", "Cached: results from a pre-built index (the default)", True, "cx-web-cached")
        + _radio("web", "disabled", "Disabled: remove the search tool", False, "cx-web-disabled")
        + _radio("web", "live", "Live: fetch pages as they are", False, "cx-web-live")
    )
    env = _check("envFilter", "Trim the environment commands inherit, and drop <code>AWS_*</code>, <code>AZURE_*</code>, passwords and anything named KEY, SECRET or TOKEN", True)

    def three(name: str, cid: str) -> str:
        return "".join(
            _radio(name, v, t, v == "forbidden", f"{cid}-{v}")
            for v, t in [("forbidden", "Block"), ("prompt", "Ask each time"), ("none", "Leave alone")]
        )

    return f"""
<div class="tool-shell gen-shell">
  <form id="cx-form" class="gen-form" data-site="{html.escape(base, True)}" novalidate>
    <div class="gen-grid">
      <div class="gen-controls">
        {_fieldset("Sandbox mode", sandbox, "Operating-system limits on what commands can do. <code>danger-full-access</code> turns the sandbox off, so this tool does not offer it.")}
        {_fieldset("Approval policy", approval)}
        {_fieldset("Network access for commands", network, "Read-only mode ignores this. The host allowlist uses the experimental <code>network_proxy</code> feature.")}
        <div id="cx-hosts" hidden>{_fieldset("Hosts to allow", hosts)}</div>
        {_fieldset("Web search", web)}
        {_fieldset("Secrets in the environment", env)}
        {_fieldset("Rules file: <code>curl</code> and <code>wget</code>", three("curl", "cx-curl"), "A rules file decides what Codex may run outside the sandbox.")}
        {_fieldset("Rules file: <code>rm -rf</code>", three("rm", "cx-rm"))}
        {_fieldset("Rules file: <code>git push</code>", three("push", "cx-push"))}
      </div>
      <div class="gen-out">
        <h3 id="cx-out-h">Your config.toml</h3>
        <p class="tool-hint">Save it as <code>~/.codex/config.toml</code>, or <code>.codex/config.toml</code> in a trusted project. The header is a TOML comment with a link back.</p>
        <pre class="tool-pre gen-pre" tabindex="0" aria-labelledby="cx-out-h"><code id="cx-out"></code></pre>
        <div class="tool-actions">
          <button type="submit" class="tool-btn" id="cx-copy">Copy with header</button>
          <button type="button" class="tool-btn tool-btn-quiet" id="cx-copy-plain">Copy without header</button>
          <button type="button" class="tool-btn tool-btn-quiet" id="cx-reset">Reset choices</button>
        </div>
        <ul class="gen-notes" id="cx-notes" hidden></ul>
        <div id="cx-rules-wrap">
          <h3 id="cx-rules-h">Your rules file</h3>
          <p class="tool-hint">Save it as <code>~/.codex/rules/default.rules</code> and restart Codex.</p>
          <pre class="tool-pre gen-pre" tabindex="0" aria-labelledby="cx-rules-h"><code id="cx-rules"></code></pre>
          <div class="tool-actions">
            <button type="button" class="tool-btn" id="cx-copy-rules">Copy rules with header</button>
            <button type="button" class="tool-btn tool-btn-quiet" id="cx-copy-rules-plain">Copy rules without header</button>
          </div>
        </div>
        <h3 id="cx-attr-h">Commit message</h3>
        <pre class="tool-pre gen-pre gen-pre-short" tabindex="0" aria-labelledby="cx-attr-h"><code id="cx-commit"></code></pre>
        <div class="tool-actions"><button type="button" class="tool-btn tool-btn-quiet" id="cx-copy-commit">Copy commit message</button></div>
      </div>
    </div>
  </form>
</div>"""


def ui(base: str) -> dict:
    return {"claude-code-config-generator": claude_ui(base), "codex-config-generator": codex_ui(base)}


def _a(label: str, href: str) -> str:
    return f'<a href="{href}">{label}</a>'


def copy_blocks() -> dict:
    cc = CC_DOCS
    blocks = {
        "claude-code-config-generator": {
            "lede": "Pick your project and how careful you want to be. You get a .claude/settings.json that lets Claude Code run your tests, keeps it away from secrets, blocks the risky commands and turns the sandbox on.",
            "how": [
                "Choose your project type, and what Claude may run without asking.",
                "Choose what to deny or ask about, then turn the sandbox on and list the hosts your commands need.",
                "Press <strong>Copy settings.json</strong> and save it as <code>.claude/settings.json</code> in your project root. For every project on the machine, pick the personal file and save it as <code>~/.claude/settings.json</code>.",
                "Start Claude Code in that folder and run <code>/permissions</code> to see the rules and the file each one came from. Project allow rules only apply after you accept the workspace trust dialog.",
                "Add the README snippet or the commit message so the next person knows where the file came from, and rerun the <a href=\"/tools/claude-code-settings-scanner/\">settings scanner</a> whenever the file changes.",
            ],
            "accepts": "Every key was checked against the official docs on %(checked)s: <a href=\"%(cc)s/settings-reference\">settings reference</a>, <a href=\"%(cc)s/permissions\">permissions</a> and <a href=\"%(cc)s/sandboxing\">sandboxing</a>. The output is strict JSON, because those docs say a comment or a trailing comma is a syntax error.",
            "checks": [
                "<code>permissions.allow</code>, <code>ask</code> and <code>deny</code> hold the rules. Claude Code checks deny first, then ask, then allow, and the first match decides. Read deny rules cover secrets, and <code>Read(!./.env.example)</code> carves one file back out.",
                "<code>permissions.defaultMode</code> sets the starting mode, and <code>permissions.disableBypassPermissionsMode</code> blocks bypass mode. This tool does not write <code>auto</code> or <code>bypassPermissions</code>, because they don't take effect from a project file.",
                "<code>sandbox.enabled</code> turns the sandbox on. <code>sandbox.allowUnsandboxedCommands: false</code> is strict mode. <code>sandbox.failIfUnavailable</code> and <code>sandbox.autoAllowBashIfSandboxed</code> are optional.",
                "<code>sandbox.network.allowedDomains</code> pre-allows hosts. <code>sandbox.network.strictAllowlist</code> blocks every other host, and it only works from your personal file.",
                "The tool rates its own output with the same code as the <a href=\"/tools/claude-code-settings-scanner/\">settings scanner</a>. The default choices come back with nothing flagged. Switch a guardrail off and the rating shows it.",
            ],
            "limits": [
                "A deny or ask rule matches the command text Claude writes. The docs say <code>Bash(curl *)</code> doesn't stop <code>/usr/bin/curl</code> or <code>sh -c 'curl ...'</code>, and <code>Bash(git push *)</code> doesn't stop <code>git -C . push</code>. The sandbox is what holds at the operating-system level.",
                "Read deny rules are not a complete block. The docs say they don't cover a script that opens files itself, or a command like <code>grep -r pattern .</code> that reads files without naming them.",
                "Allow rules run project code. <code>npm test</code> runs whatever your test script says, and the agent can edit that script first.",
                "Hiding <code>~/.ssh</code> can break git over SSH inside the sandbox. An HTTPS remote avoids that.",
                "Settings change between Claude Code versions. Check the keys against the docs for your version. Educational, not a guarantee.",
            ],
            "reading": [
                ("Claude Code settings scanner", "/tools/claude-code-settings-scanner/"),
                ("A 10-minute AI coding agent permissions audit", "/articles/ai-coding-agent-permissions-audit.html"),
                ("How to stop your AI coding agent reading .env and secrets", "/articles/stop-ai-agent-reading-env-secrets.html"),
                ("Is --dangerously-skip-permissions safe?", "/articles/dangerously-skip-permissions-safe.html"),
                ("README badges for your repo", "/badges/"),
            ],
            "cta_h": "Map what your agent can reach first",
            "cta_p": "A config file only helps if it matches what your agent can actually reach. The free Agent Blast Radius Checklist walks you through that, with starter files you can use today.",
        },
        "codex-config-generator": {
            "lede": "Pick a sandbox, an approval policy and a network setting. You get a Codex config.toml with a link-back header, plus an optional rules file that blocks curl, wget, rm -rf and git push.",
            "how": [
                "Choose the sandbox mode and the approval policy. <code>workspace-write</code> with <code>on-request</code> is the everyday setup.",
                "Choose whether commands can reach the network. If they can, list the hosts instead of opening everything.",
                "Press <strong>Copy with header</strong> and save it as <code>~/.codex/config.toml</code>, or as <code>.codex/config.toml</code> in a project you trust. Pick <strong>Copy without header</strong> if you don't want the comment lines.",
                "If you turned the rules on, save that file as <code>~/.codex/rules/default.rules</code> and restart Codex. You can test a rule with <code>codex execpolicy check</code>.",
                "Commit it with the suggested message so the next person knows where it came from.",
            ],
            "accepts": "Every key was checked against the official OpenAI docs on %(checked)s: <a href=\"%(cx)s/config-reference\">configuration reference</a>, <a href=\"%(cx)s/agent-approvals-security\">agent approvals and security</a>, <a href=\"%(cx)s/config-advanced\">advanced configuration</a> and <a href=\"%(cx)s/rules\">rules</a>. TOML allows comments, so the header goes in as comment lines. The rules file uses Starlark, which allows them too.",
            "checks": [
                "<code>sandbox_mode</code> is <code>read-only</code> or <code>workspace-write</code>. <code>danger-full-access</code> is not offered.",
                "<code>approval_policy</code> is <code>on-request</code> or <code>never</code>. The retired <code>untrusted</code> value is never written, and the docs say it can stop the client starting.",
                "<code>sandbox_workspace_write.network_access</code> turns command networking on or off. With a host list, <code>features.network_proxy</code> holds the allowed hosts and keeps everything else out.",
                "<code>web_search</code> is <code>cached</code>, <code>disabled</code> or <code>live</code>.",
                "<code>shell_environment_policy</code> sets <code>inherit = \"core\"</code>, turns on the automatic KEY, SECRET and TOKEN exclusions with <code>ignore_default_excludes = false</code>, and drops a few named variables.",
                "The rules file uses <code>prefix_rule</code> with <code>decision = \"forbidden\"</code> or <code>\"prompt\"</code>, and a <code>match</code> example the docs say Codex checks when it loads the file.",
            ],
            "limits": [
                "Rules only decide commands Codex asks to run outside the sandbox. A command that runs inside it is limited by the sandbox, and the docs mark rules as experimental.",
                "The host allowlist filters commands Codex runs. The docs say it does not filter web search, apps or MCP servers, and the proxy feature is experimental.",
                "The sandbox limits what commands can do. It does not hide your files from reads inside the allowed area, so keep secrets out of the workspace.",
                "<code>approval_policy = \"never\"</code> means Codex never stops to ask, so the sandbox is the only guard.",
                "Settings change between Codex versions. Check the keys against the docs for your version. Educational, not a guarantee.",
            ],
            "reading": [
                ("Codex config.toml security settings explained", "/articles/codex-config-toml-security-settings.html"),
                ("Is --dangerously-skip-permissions safe?", "/articles/dangerously-skip-permissions-safe.html"),
                ("Claude Code config generator", "/tools/claude-code-config-generator/"),
                ("README badges for your repo", "/badges/"),
            ],
            "cta_h": "Map what your agent can reach first",
            "cta_p": "A config file only helps if it matches what your agent can actually reach. The free Agent Blast Radius Checklist walks you through that, with starter files for Claude Code and Codex.",
        },
    }
    fmt = {"checked": CHECKED, "cc": CC_DOCS, "cx": CX_DOCS}
    for c in blocks.values():
        c["accepts"] = c["accepts"] % fmt
    return blocks


# ---------------------------------------------------------------- badges

BADGES = [
    {
        "slug": "mcp-tools-pinned", "label": "MCP tools", "value": "pinned", "tool": "/tools/mcp-tool-diff/",
        "tool_name": "MCP tool-list diff checker",
        "true_if": "You pin each MCP server's tool list (name, description, schema) and check it before you approve a change, including new tools.",
    },
    {
        "slug": "agent-config-scanned", "label": "agent config", "value": "scanned", "tool": "/tools/claude-code-settings-scanner/",
        "tool_name": "Claude Code settings scanner",
        "true_if": "You ran your settings files through the scanner and read what it flagged.",
    },
    {
        "slug": "deny-rules-on", "label": "deny rules", "value": "on", "tool": "/tools/claude-code-config-generator/",
        "tool_name": "Claude Code config generator",
        "true_if": "Your settings deny reads of secrets, and deny or ask before curl, wget, rm -rf and git push.",
    },
    {
        "slug": "agent-sandbox-on", "label": "agent sandbox", "value": "on", "tool": "/tools/claude-code-config-generator/",
        "tool_name": "Claude Code config generator",
        "true_if": "Claude Code has <code>sandbox.enabled</code> set to true for this project.",
    },
    {
        "slug": "codex-sandbox-workspace-write", "label": "Codex sandbox", "value": "workspace-write", "tool": "/tools/codex-config-generator/",
        "tool_name": "Codex config generator",
        "true_if": "Codex runs this project with <code>sandbox_mode = \"workspace-write\"</code> or <code>\"read-only\"</code>, not <code>danger-full-access</code>.",
    },
]

NAVY = "#082B66"
GOLD = "#F0B400"
INK = "#0F1A2E"


def _text_w(s: str) -> int:
    """Rough Verdana-like width at 11px. textLength pins the real width, so this only needs to be close."""
    w = 0.0
    for ch in s:
        if ch == " ":
            w += 3.8
        elif ch in "ilI.,:;'|!":
            w += 3.4
        elif ch in "frt()-":
            w += 4.6
        elif ch in "mwMW":
            w += 9.4
        elif ch.isupper():
            w += 7.4
        elif ch.isdigit():
            w += 6.9
        else:
            w += 6.3
    return int(round(w))


def _href(B, path: str) -> str:
    return B.u(path) + ("/" if path.endswith("/") and path != "/" else "")


def badge_svg(b: dict) -> str:
    label, value = b["label"], b["value"]
    pad = 8
    lw = _text_w(label) + pad * 2
    vw = _text_w(value) + pad * 2
    total = lw + vw
    name = f"{label}: {value} (self-declared)"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="20" viewBox="0 0 {total} 20" role="img" aria-label="{html.escape(name, True)}">'
        f"<title>{html.escape(name)}</title>"
        f'<clipPath id="r"><rect width="{total}" height="20" rx="3"/></clipPath>'
        f'<g clip-path="url(#r)"><rect width="{lw}" height="20" fill="{NAVY}"/><rect x="{lw}" width="{vw}" height="20" fill="{GOLD}"/></g>'
        f'<g font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11" text-rendering="geometricPrecision">'
        f'<text x="{lw / 2:g}" y="14" fill="#FFFFFF" text-anchor="middle" textLength="{lw - pad * 2}" lengthAdjust="spacingAndGlyphs">{html.escape(label)}</text>'
        f'<text x="{lw + vw / 2:g}" y="14" fill="{INK}" text-anchor="middle" font-weight="bold" textLength="{vw - pad * 2}" lengthAdjust="spacingAndGlyphs">{html.escape(value)}</text>'
        f"</g></svg>\n"
    )


def badge_path(b: dict) -> str:
    return f"/badges/{b['slug']}.svg"


def badge_target(B, b: dict) -> str:
    return B.absurl(b["tool"]) + f"?utm_source=badge&utm_medium=readme&utm_campaign={b['slug']}"


def badge_md(B, b: dict) -> str:
    alt = f"{b['label']}: {b['value']} (self-declared)"
    return f"[![{alt}]({B.absurl(badge_path(b))})]({badge_target(B, b)})"


def badge_html(B, b: dict) -> str:
    alt = f"{b['label']}: {b['value']} (self-declared)"
    w = _text_w(b["label"]) + _text_w(b["value"]) + 32
    return f'<a href="{badge_target(B, b)}"><img src="{B.absurl(badge_path(b))}" alt="{alt}" width="{w}" height="20"></a>'


def badges_page(B) -> str:
    cards = []
    for b in BADGES:
        md = badge_md(B, b)
        ht = badge_html(B, b)
        w = _text_w(b["label"]) + _text_w(b["value"]) + 32
        cards.append(
            f"""<article class="badge-card">
      <h3>{html.escape(b['label'])}: {html.escape(b['value'])}</h3>
      <p class="badge-preview"><img src="{B.u('badges', b['slug'] + '.svg')}" alt="{html.escape(b['label'] + ': ' + b['value'] + ' (self-declared)', True)}" width="{w}" height="20"></p>
      <p><strong>Only add it if:</strong> {b['true_if']}</p>
      <p class="tool-hint">It links to the <a href="{_href(B, b['tool'])}">{html.escape(b['tool_name'])}</a>, so a reader can see how to check the same thing.</p>
      <p class="badge-label" id="b-{b['slug']}-md-l">Markdown</p>
      <pre class="tool-pre gen-pre gen-pre-short" tabindex="0" aria-labelledby="b-{b['slug']}-md-l"><code id="b-{b['slug']}-md">{html.escape(md)}</code></pre>
      <div class="tool-actions"><button type="button" class="tool-btn" data-copy="b-{b['slug']}-md" data-label="Copy Markdown" aria-label="Copy Markdown for {html.escape(b['label'])}: {html.escape(b['value'])}">Copy Markdown</button></div>
      <p class="badge-label" id="b-{b['slug']}-ht-l">HTML</p>
      <pre class="tool-pre gen-pre gen-pre-short" tabindex="0" aria-labelledby="b-{b['slug']}-ht-l"><code id="b-{b['slug']}-ht">{html.escape(ht)}</code></pre>
      <div class="tool-actions"><button type="button" class="tool-btn tool-btn-quiet" data-copy="b-{b['slug']}-ht" data-label="Copy HTML" aria-label="Copy HTML for {html.escape(b['label'])}: {html.escape(b['value'])}">Copy HTML</button></div>
    </article>"""
        )
    cta = f"{B.CHECKLIST}?utm_source=site&utm_medium=badges-cta&utm_campaign=tool-badges"
    body = f"""<main id="main">
  <section class="page-hero has-watermark" aria-label="Badges">
  {B.brand_watermark("right", kind="page")}
  <div class="wrap article-hero guides-hero">
    <p class="crumb"><a href="{B.u('/')}">PTS security notes</a> / <a href="{B.u('tools')}/">Free tools</a> / Badges</p>
    <h1>README badges for agent safety</h1>
    <p class="lede">Small static badges for your README. Each one links to the tool that shows a reader how to check the same thing.</p>
  </div>
  </section>
  <section class="block block-tight"><div class="wrap">
    <h2 class="sr-only">About these badges</h2>
    <div class="tool-privacy"><p><strong>These badges are self-declared.</strong> Nobody checks them, not us and not GitHub. They are plain image files that never change by themselves, so one stays green even if your setup drifts. Only add a badge that is true today, and take it down when it stops being true.</p></div>
    <div class="badge-grid">{''.join(cards)}</div>
  </div></section>
  <article class="prose wrap-narrow">
    <h2 id="how-to-use">How to use them</h2>
    <ol>
      <li>Make the badge true first. Each card says what that means, and the linked tool helps you get there.</li>
      <li>Copy the Markdown and paste it near the top of your <code>README.md</code>.</li>
      <li>Use the HTML version for a site or a page that doesn't render Markdown.</li>
      <li>Check again when you add an MCP server or change your agent settings.</li>
    </ol>
    <h2 id="what-they-are">What they are</h2>
    <ul>
      <li>Static SVG files hosted on this site, with no script and no tracking code.</li>
      <li>Each badge has a title and alt text that say <em>self-declared</em>, so a screen reader and a hover both say so.</li>
      <li>The link carries <code>utm_source=badge</code> so the page can see which badge sent a visit.</li>
    </ul>
    <h2 id="read-more">Read more</h2>
    <ul>
      <li><a href="{B.u('tools')}/claude-code-config-generator/">Claude Code config generator</a></li>
      <li><a href="{B.u('tools')}/codex-config-generator/">Codex config generator</a></li>
      <li><a href="{B.u('tools')}/mcp-tool-diff/">MCP tool-list diff checker</a></li>
    </ul>
  </article>
  <div class="wrap-narrow">
    <div class="cta-box reveal">
      <h2>Make the badge mean something</h2>
      <p>The free 9-page Agent Blast Radius Checklist helps you map what your coding agent can reach and shrink it, with starter files you can use today.</p>
      <p><a class="btn" href="{html.escape(cta, True)}">Get the free checklist</a></p>
      <p class="fine">Free on Gumroad. This site has no forms, cookies or trackers.</p>
    </div>
    <p class="fine">Checked {CHECKED}. Educational, not a security certification.</p>
  </div>
</main>"""
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "PTS security notes", "item": B.absurl("/")},
            {"@type": "ListItem", "position": 2, "name": "Free tools", "item": B.absurl("/tools/")},
            {"@type": "ListItem", "position": 3, "name": "Badges", "item": B.absurl("/badges/")},
        ],
    }
    webpage = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "README badges for agent safety",
        "url": B.absurl("/badges/"),
        "isPartOf": {"@id": B.absurl("/#website")},
        "datePublished": DATE,
        "dateModified": DATE,
    }
    return B.page(
        "README badges for agent safety | PTS",
        "Free static README badges: MCP tools pinned, agent config scanned, deny rules on, sandbox on. Self-declared, with copy-paste Markdown that links to the matching free tool.",
        "/badges/",
        body,
        [webpage, crumbs],
        cta_medium="badges-nav",
        sticky_medium="badges-sticky",
        current="tools",
        extra_js=("badges.js",),
    )


def tools_index_extra(B) -> str:
    return f"""<h2 class="sr-only">Badges</h2>
    <div class="cards tools-cards">
      <a class="card reveal" href="{B.u('badges')}/">
        <p class="kicker">Free badges</p>
        <h3>README badges for agent safety</h3>
        <p>Static, self-declared badges like MCP tools: pinned and deny rules: on, with copy-paste Markdown.</p>
        <span class="more">Get the badges</span>
      </a>
    </div>"""


# ---------------------------------------------------------------- hooks

def css() -> str:
    return """
/* Config generators and badges */
.gen-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:var(--space-6);align-items:start}
.gen-controls{display:grid;gap:var(--space-4)}
.gen-fieldset{margin:0;padding:var(--space-4) var(--space-5);border:1px solid var(--line-2);border-radius:var(--radius-sm);background:var(--surface-2);min-width:0}
.gen-fieldset legend{padding:0 var(--space-2);font:700 .95rem/1.2 var(--font-display);color:var(--white)}
.gen-fieldset .tool-hint{margin:0 0 var(--space-3)}
.gen-row{display:flex;flex-direction:column;gap:var(--space-2);margin:0 0 var(--space-3)}
.gen-select{min-height:44px;padding:.5rem .75rem;background:#071018;color:#E6EEFF;border:1px solid var(--line-2);border-radius:10px;font:.95rem var(--font-sans)}
.gen-select:focus-visible{box-shadow:var(--focus);border-color:var(--gold)}
.gen-opt{display:flex;align-items:flex-start;gap:var(--space-3);margin:0 0 var(--space-2);padding:.35rem 0;color:var(--ink);font-size:.95rem;line-height:1.45;cursor:pointer}
.gen-opt input{flex:none;width:20px;height:20px;margin:.1rem 0 0;accent-color:var(--gold)}
.gen-opt input:focus-visible{box-shadow:var(--focus)}
.gen-opt code{font-family:var(--font-mono);font-size:.85em;color:var(--gold-2);overflow-wrap:anywhere}
.gen-hint{display:block;color:var(--muted);font-size:.85rem}
.gen-chips{display:flex;flex-wrap:wrap;gap:var(--space-2);margin:0 0 var(--space-3)}
.gen-chip{margin:0;padding:.35rem .8rem;border:1px solid var(--line-2);border-radius:999px;background:#071018}
.gen-out{position:sticky;top:calc(var(--header-h) + var(--space-4));min-width:0}
.gen-out h3{margin:0 0 var(--space-2)}
.gen-out h3:not(:first-child){margin-top:var(--space-5)}
.gen-pre{max-height:32rem;overflow:auto;white-space:pre;tab-size:2}
.gen-pre-short{max-height:12rem;white-space:pre-wrap;overflow-wrap:anywhere}
.gen-pre:focus-visible{box-shadow:var(--focus)}
.gen-notes{margin:0 0 var(--space-4);padding:var(--space-3) var(--space-4) var(--space-3) var(--space-6);border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--surface-2);color:var(--ink);font-size:.9rem}
.gen-notes li{margin:.3rem 0}
.badge-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,22rem),1fr));gap:var(--space-5);margin:var(--space-5) 0 0}
.badge-card{padding:var(--space-5);border:1px solid var(--line-2);border-radius:var(--radius);background:var(--surface);min-width:0}
.badge-card h3{margin:0 0 var(--space-3)}
.badge-preview{margin:0 0 var(--space-4);padding:var(--space-3) var(--space-4);background:#fff;border-radius:8px;width:fit-content;max-width:100%}
.badge-preview img{max-width:none;height:20px}
.badge-label{margin:var(--space-4) 0 var(--space-2);font:700 .75rem/1 var(--font-sans);letter-spacing:.08em;text-transform:uppercase;color:var(--gold-2)}
@media (max-width:900px){.gen-grid{grid-template-columns:1fr}.gen-out{position:static}}
"""


def write_badges(B) -> None:
    out = B.OUT / "badges"
    out.mkdir(parents=True, exist_ok=True)
    for b in BADGES:
        (out / f"{b['slug']}.svg").write_text(badge_svg(b), encoding="utf-8")
    (out / "index.html").write_text(badges_page(B), encoding="utf-8")


def sitemap_urls() -> list[tuple[str, str, str]]:
    return [("/badges/", "0.7", DATE)]


def feed_entries(B) -> str:
    u = B.absurl("/badges/")
    t = "Free README badges for agent safety"
    d = "Static, self-declared SVG badges like MCP tools: pinned and deny rules: on, with copy-paste Markdown that links to the matching free tool."
    return (
        "<entry><title>%s</title><link href=\"%s\"/><id>%s</id><updated>%sT00:00:00Z</updated><published>%sT00:00:00Z</published>"
        "<author><name>PTS</name></author><summary>%s</summary></entry>"
        % (html.escape(t), html.escape(u, True), html.escape(u), DATE, DATE, html.escape(d))
    )


def llms_lines(B) -> list[str]:
    return ["- [README badges](%s): static, self-declared SVG badges with copy-paste Markdown" % B.absurl("/badges/")]

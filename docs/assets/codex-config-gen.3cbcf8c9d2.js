/* Codex config generator. Runs fully in the browser. Nothing is sent anywhere.
   Every key it can write is listed in KEYS and was checked against the official OpenAI Codex docs:
   https://developers.openai.com/codex/config-reference , /agent-approvals-security , /config-advanced and /rules. */
(function (root) {
  "use strict";

  const DEFAULT_SITE = "https://agents.paxtechnologyservices.com";
  const SLUG = "/tools/codex-config-generator/";
  const CAMPAIGN = "codex-config-generator";
  const CHECKED = "December 5, 2026";

  // Every TOML key path this tool can write. The tests fail if the output uses anything else.
  const KEYS = [
    "sandbox_mode", "approval_policy", "web_search",
    "sandbox_workspace_write.network_access",
    "features.network_proxy.enabled", "features.network_proxy.domains",
    "shell_environment_policy.inherit", "shell_environment_policy.ignore_default_excludes",
    "shell_environment_policy.filters"
  ];

  const ENV_FILTERS = ["AWS_*", "AZURE_*", "GOOGLE_APPLICATION_CREDENTIALS", "*PASSWORD*"];

  const HOST_PRESETS = {
    github: { label: "GitHub", hosts: ["github.com", "api.github.com"] },
    npm: { label: "npm registry", hosts: ["registry.npmjs.org"] },
    pypi: { label: "PyPI", hosts: ["pypi.org", "files.pythonhosted.org"] },
    go: { label: "Go modules", hosts: ["proxy.golang.org", "sum.golang.org"] },
    crates: { label: "crates.io", hosts: ["crates.io", "index.crates.io", "static.crates.io"] }
  };

  const DEFAULTS = {
    sandbox: "workspace-write",   // workspace-write | read-only
    approval: "on-request",       // on-request | never
    network: "off",               // off | allowlist | open
    presets: [],
    customHosts: "",
    web: "cached",                // cached | disabled | live
    envFilter: true,
    curl: "forbidden",            // forbidden | prompt | none (rules file)
    rm: "forbidden",
    push: "forbidden"
  };

  // *.name = subdomains only, **.name = apex plus subdomains. No bare star, no whole-TLD wildcard.
  const HOST_RE = /^(\*\*?\.)?([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}$/;

  function parseHosts(text) {
    const out = [], bad = [];
    String(text || "").split(/[\s,]+/).forEach(function (raw) {
      const h = raw.trim().toLowerCase();
      if (!h) return;
      if (HOST_RE.test(h) && !/^\*\*?\.[a-z]{2,}$/.test(h)) out.push(h);
      else bad.push(raw.trim());
    });
    return { hosts: out, bad: bad };
  }

  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  function q(s) { return JSON.stringify(String(s)); } // TOML basic strings and JSON strings agree for plain ASCII
  function siteOf(opts) { return String((opts && opts.site) || DEFAULT_SITE).replace(/\/+$/, ""); }
  function pageUrl(site, medium) { return site + SLUG + "?utm_source=generated&utm_medium=" + medium + "&utm_campaign=" + CAMPAIGN; }

  function header(site, medium, what, note) {
    return "# " + what + "\n# Generated with PTS agent config generator: " + pageUrl(site, medium) + "\n# " + note + " checked against the OpenAI Codex docs on " + CHECKED + ". Check your Codex version.\n\n";
  }

  const RULES = {
    curl: {
      pattern: '["curl"]', name: "curl", match: "curl https://example.com", not_match: null,
      why: { forbidden: "Network downloads are off limits. Fetch the file yourself, then ask Codex to use it.", prompt: "Confirm before anything is sent to or fetched from an outside host." }
    },
    wget: {
      pattern: '["wget"]', name: "wget", match: "wget https://example.com/file", not_match: null,
      why: { forbidden: "Network downloads are off limits. Fetch the file yourself, then ask Codex to use it.", prompt: "Confirm before anything is fetched from an outside host." }
    },
    rm: {
      pattern: '["rm", ["-rf", "-fr"]]', name: "rm -rf", match: "rm -rf build", not_match: "rm notes.txt",
      why: { forbidden: "Recursive deletes are blocked. List what should go and delete it yourself.", prompt: "Confirm before a recursive delete." }
    },
    push: {
      pattern: '["git", "push"]', name: "git push", match: "git push origin main", not_match: "git status",
      why: { forbidden: "Pushing is blocked. Commit here and push yourself.", prompt: "Confirm before code leaves this machine." }
    }
  };

  function ruleBlock(key, decision) {
    const r = RULES[key];
    const lines = [
      "prefix_rule(",
      "    pattern = " + r.pattern + ",",
      "    decision = " + q(decision) + ",",
      "    justification = " + q(r.why[decision]) + ","
    ];
    lines.push("    match = [" + q(r.match) + "],");
    if (r.not_match) lines.push("    not_match = [" + q(r.not_match) + "],");
    lines.push(")");
    return lines.join("\n");
  }

  function generate(input) {
    const o = Object.assign({}, DEFAULTS, input || {});
    const site = siteOf(input);
    const warnings = [], errors = [];

    const sandbox = o.sandbox === "read-only" ? "read-only" : "workspace-write";
    const approval = o.approval === "never" ? "never" : "on-request";
    const web = ["cached", "disabled", "live"].indexOf(o.web) !== -1 ? o.web : "cached";

    let hosts = [];
    (o.presets || []).forEach(function (k) { if (HOST_PRESETS[k]) hosts = hosts.concat(HOST_PRESETS[k].hosts); });
    const parsed = parseHosts(o.customHosts);
    if (parsed.bad.length) errors.push("These hosts are not valid, so they were left out: " + parsed.bad.join(", ") + ". Use names like registry.npmjs.org or *.example.com. A bare * or a whole-domain wildcard like *.com is not accepted.");
    hosts = uniq(hosts.concat(parsed.hosts));

    let network = o.network === "open" || o.network === "allowlist" ? o.network : "off";
    if (sandbox === "read-only" && network !== "off") {
      warnings.push("Read-only mode ignores the network setting, so it was left out. Pick workspace-write to allow network access.");
      network = "off";
    }
    if (network === "allowlist" && !hosts.length) {
      errors.push("Pick at least one host for the allowlist, or switch network access off. With no hosts, nothing outside can be reached.");
    }

    const lines = ["sandbox_mode = " + q(sandbox), "approval_policy = " + q(approval), "web_search = " + q(web), ""];
    if (sandbox === "workspace-write") {
      lines.push("[sandbox_workspace_write]");
      lines.push("network_access = " + (network === "off" ? "false" : "true"));
      lines.push("");
    }
    if (network === "allowlist" && hosts.length) {
      lines.push("[features.network_proxy]");
      lines.push("enabled = true");
      lines.push("domains = { " + hosts.map(function (h) { return q(h) + " = \"allow\""; }).join(", ") + " }");
      lines.push("");
    }
    if (o.envFilter) {
      lines.push("[shell_environment_policy]");
      lines.push('inherit = "core"');
      lines.push("ignore_default_excludes = false");
      lines.push("");
      lines.push("[shell_environment_policy.filters]");
      ENV_FILTERS.forEach(function (f) { lines.push(q(f) + ' = "exclude"'); });
      lines.push("");
    }
    const body = lines.join("\n").replace(/\n+$/, "\n");

    if (approval === "never") warnings.push("approval_policy = \"never\" means Codex never stops to ask. The sandbox is the only guard, so keep it on workspace-write or read-only.");
    if (network === "open") warnings.push("Network access is on with no host limits. Prompt injection from a web page can steer the agent, and anything in reach can be sent out. Prefer an allowlist.");
    if (network === "allowlist") warnings.push("The host allowlist uses the experimental network_proxy feature, and it only filters commands Codex runs. It does not filter web search, apps or MCP servers.");
    if (web === "live") warnings.push("Live web search reads pages as they are. Treat results as untrusted. The default, cached, uses a pre-built index.");
    if (o.envFilter) warnings.push("The environment filter trims what commands inherit. If a tool fails for lack of a variable, add it back with shell_environment_policy.set or remove the filter.");

    const toml = header(site, "toml-header", "Codex config.toml", "Setting names") + body;

    // Rules file (Starlark). It decides what Codex may run outside the sandbox.
    const ruleKeys = [];
    if (o.curl === "forbidden" || o.curl === "prompt") { ruleKeys.push(["curl", o.curl]); ruleKeys.push(["wget", o.curl]); }
    if (o.rm === "forbidden" || o.rm === "prompt") ruleKeys.push(["rm", o.rm]);
    if (o.push === "forbidden" || o.push === "prompt") ruleKeys.push(["push", o.push]);
    const rulesBody = ruleKeys.length ? ruleKeys.map(function (p) { return ruleBlock(p[0], p[1]); }).join("\n\n") + "\n" : "";
    const rules = ruleKeys.length ? header(site, "rules-header", "Codex rules file", "Rule syntax") + rulesBody : "";
    if (ruleKeys.length) warnings.push("Rules only decide commands Codex asks to run outside the sandbox. A command that runs inside it is still limited by the sandbox, not by these rules.");

    const commit = "Add Codex config\n\nGenerated with PTS agent config generator: " + pageUrl(site, "commit") + "\n";

    return {
      toml: toml, tomlPlain: body, rules: rules, rulesPlain: rulesBody, commit: commit,
      warnings: warnings, errors: errors, hosts: hosts, network: network
    };
  }

  const api = { generate: generate, parseHosts: parseHosts, KEYS: KEYS, DEFAULTS: DEFAULTS, HOST_PRESETS: HOST_PRESETS, ENV_FILTERS: ENV_FILTERS };
  root.PTSCodexConfigGen = api;

  /* ---------- page wiring ---------- */
  if (typeof document === "undefined") return;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function init() {
    const form = $("cx-form");
    if (!form) return;
    const siteAttr = form.getAttribute("data-site") || DEFAULT_SITE;
    const outToml = $("cx-out");
    const outRules = $("cx-rules");
    const rulesWrap = $("cx-rules-wrap");
    const outCommit = $("cx-commit");
    const notes = $("cx-notes");
    let current = null;

    function val(name) {
      const f = form.elements[name];
      if (!f) return "";
      if (f.length !== undefined && !f.tagName) {
        for (let i = 0; i < f.length; i++) if (f[i].checked) return f[i].value;
        return "";
      }
      return f.value;
    }
    function checked(name) { const f = form.elements[name]; return !!(f && f.checked); }

    function read() {
      const presets = [];
      Object.keys(HOST_PRESETS).forEach(function (k) { if (checked("preset-" + k)) presets.push(k); });
      return {
        site: siteAttr, sandbox: val("sandbox"), approval: val("approval"), network: val("network"),
        presets: presets, customHosts: val("customHosts"), web: val("web"), envFilter: checked("envFilter"),
        curl: val("curl"), rm: val("rm"), push: val("push")
      };
    }

    function syncControls(o) {
      const readOnly = o.sandbox === "read-only";
      const netRadios = form.elements.network;
      for (let i = 0; i < netRadios.length; i++) netRadios[i].disabled = readOnly;
      const hostsOn = !readOnly && o.network === "allowlist";
      $("cx-hosts").hidden = !hostsOn;
    }

    function run() {
      const o = read();
      syncControls(o);
      current = generate(o);
      outToml.textContent = current.toml;
      outCommit.textContent = current.commit;
      rulesWrap.hidden = !current.rules;
      outRules.textContent = current.rules;
      while (notes.firstChild) notes.removeChild(notes.firstChild);
      current.errors.concat(current.warnings).forEach(function (t) { notes.appendChild(el("li", "", t)); });
      notes.hidden = notes.childNodes.length === 0;
    }

    function copy(btn, text, label) {
      function done() { btn.textContent = "Copied"; setTimeout(function () { btn.textContent = label; }, 1600); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { btn.textContent = "Select and copy"; });
      } else {
        btn.textContent = "Select and copy";
      }
    }

    form.addEventListener("input", run);
    form.addEventListener("change", run);
    // The main button submits the form, so Enter copies the file too. Nothing is ever sent.
    form.addEventListener("submit", function (e) { e.preventDefault(); copy($("cx-copy"), current.toml, "Copy with header"); });
    $("cx-copy-plain").addEventListener("click", function (e) { copy(e.currentTarget, current.tomlPlain, "Copy without header"); });
    $("cx-copy-rules").addEventListener("click", function (e) { copy(e.currentTarget, current.rules, "Copy rules with header"); });
    $("cx-copy-rules-plain").addEventListener("click", function (e) { copy(e.currentTarget, current.rulesPlain, "Copy rules without header"); });
    $("cx-copy-commit").addEventListener("click", function (e) { copy(e.currentTarget, current.commit, "Copy commit message"); });
    $("cx-reset").addEventListener("click", function () { form.reset(); run(); });
    run();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(typeof globalThis !== "undefined" ? globalThis : this);

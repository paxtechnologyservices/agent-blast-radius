/* Claude Code config generator. Runs fully in the browser. Nothing is sent anywhere.
   Every key it can write is listed in KEYS and was checked against the official docs:
   https://code.claude.com/docs/en/settings-reference , /permissions and /sandboxing. */
(function (root) {
  "use strict";

  const DEFAULT_SITE = "https://agents.paxtechnologyservices.com";
  const SLUG = "/tools/claude-code-config-generator/";
  const SCANNER = "/tools/claude-code-settings-scanner/";
  const CAMPAIGN = "claude-config-generator";

  // Every JSON path this tool can write. The tests fail if the output uses anything else.
  const KEYS = [
    "$schema",
    "permissions", "permissions.allow", "permissions.ask", "permissions.deny", "permissions.defaultMode",
    "permissions.disableBypassPermissionsMode",
    "sandbox", "sandbox.enabled", "sandbox.failIfUnavailable", "sandbox.autoAllowBashIfSandboxed",
    "sandbox.allowUnsandboxedCommands", "sandbox.network", "sandbox.network.allowedDomains",
    "sandbox.network.strictAllowlist"
  ];

  const SCHEMA = "https://json.schemastore.org/claude-code-settings.json";

  // Test, lint and build commands per project type. Each rule is the plain command prefix.
  const PROJECTS = {
    node: {
      label: "Node.js",
      tools: {
        npm: { test: ["npm test *", "npm run test *"], lint: ["npm run lint *", "npm run format:check *"], build: ["npm run build *", "npm run typecheck *"], publish: ["npm publish *"] },
        pnpm: { test: ["pnpm test *", "pnpm run test *"], lint: ["pnpm run lint *", "pnpm run format:check *"], build: ["pnpm run build *", "pnpm run typecheck *"], publish: ["pnpm publish *"] },
        yarn: { test: ["yarn test *", "yarn run test *"], lint: ["yarn lint *", "yarn format:check *"], build: ["yarn build *", "yarn typecheck *"], publish: ["yarn npm publish *"] }
      },
      hosts: ["registry.npmjs.org"]
    },
    python: {
      label: "Python",
      tools: { default: { test: ["pytest *"], lint: ["ruff check *", "ruff format --check *"], build: ["mypy *", "pyright *"], publish: ["twine upload *", "uv publish *"] } },
      hosts: ["pypi.org", "files.pythonhosted.org"]
    },
    go: {
      label: "Go",
      tools: { default: { test: ["go test *"], lint: ["go vet *", "gofmt -l *"], build: ["go build *"], publish: [] } },
      hosts: ["proxy.golang.org", "sum.golang.org"]
    },
    rust: {
      label: "Rust",
      tools: { default: { test: ["cargo test *"], lint: ["cargo clippy *", "cargo fmt --check *"], build: ["cargo build *", "cargo check *"], publish: ["cargo publish *"] } },
      hosts: ["crates.io", "index.crates.io", "static.crates.io"]
    },
    other: {
      label: "Something else",
      tools: { default: { test: [], lint: [], build: [], publish: [] } },
      hosts: []
    }
  };

  const HOST_PRESETS = {
    github: { label: "GitHub", hosts: ["github.com", "api.github.com"] },
    npm: { label: "npm registry", hosts: ["registry.npmjs.org"] },
    pypi: { label: "PyPI", hosts: ["pypi.org", "files.pythonhosted.org"] },
    go: { label: "Go modules", hosts: ["proxy.golang.org", "sum.golang.org"] },
    crates: { label: "crates.io", hosts: ["crates.io", "index.crates.io", "static.crates.io"] }
  };

  const SECRET_DENY = [
    "Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)", "Read(**/*.pem)",
    "Read(~/.ssh/**)", "Read(~/.aws/**)", "Read(~/.config/gcloud/**)", "Read(~/.kube/**)",
    "Read(~/.config/gh/**)", "Read(~/.npmrc)", "Read(~/.netrc)"
  ];

  const DEFAULTS = {
    project: "node",
    pm: "npm",
    target: "project",
    allowTests: true,
    allowLint: true,
    allowBuild: false,
    denySecrets: true,
    keepEnvExample: true,
    net: "deny",      // curl and wget: deny | ask | none
    rm: "deny",       // rm -rf: deny | ask | none
    push: "deny",     // git push: deny | ask | none
    deploy: true,     // ask before publish and deploy, deny terraform destroy
    blockBypass: true,
    mode: "default",  // default | acceptEdits | plan
    sandbox: true,
    strictSandbox: true,
    failIfUnavailable: false,
    autoAllowSandboxed: false,
    presets: [],
    customHosts: "",
    strictAllowlist: false
  };

  // A host entry: exact name, *.name for subdomains, optional :port. No bare star, no whole-TLD wildcard.
  const HOST_RE = /^(\*\.)?([a-z0-9]([a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}(:\d{1,5})?$/;

  function parseHosts(text) {
    const out = [], bad = [];
    String(text || "").split(/[\s,]+/).forEach(function (raw) {
      const h = raw.trim().toLowerCase();
      if (!h) return;
      if (HOST_RE.test(h) && !/^\*\.[a-z]{2,}(:\d+)?$/.test(h)) out.push(h);
      else bad.push(raw.trim());
    });
    return { hosts: out, bad: bad };
  }

  function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
  function bash(p) { return "Bash(" + p + ")"; }

  function siteOf(opts) { return String((opts && opts.site) || DEFAULT_SITE).replace(/\/+$/, ""); }
  function pageUrl(site, medium) { return site + SLUG + "?utm_source=generated&utm_medium=" + medium + "&utm_campaign=" + CAMPAIGN; }
  function scannerUrl(site, medium) { return site + SCANNER + "?utm_source=generated&utm_medium=" + medium + "&utm_campaign=" + CAMPAIGN; }

  function generate(input) {
    const o = Object.assign({}, DEFAULTS, input || {});
    const site = siteOf(input);
    const warnings = [], errors = [];
    const proj = PROJECTS[o.project] || PROJECTS.other;
    const tool = proj.tools[o.pm] || proj.tools.default || proj.tools[Object.keys(proj.tools)[0]];

    const allow = [], ask = [], deny = [];

    if (o.allowTests) tool.test.forEach(function (p) { allow.push(bash(p)); });
    if (o.allowLint) tool.lint.forEach(function (p) { allow.push(bash(p)); });
    if (o.allowBuild) tool.build.forEach(function (p) { allow.push(bash(p)); });
    if ((o.allowTests || o.allowLint || o.allowBuild) && !tool.test.length) {
      warnings.push("No test or lint rules for this project type. Add your own, like Bash(make test), after you read what it runs.");
    }

    if (o.denySecrets) {
      SECRET_DENY.forEach(function (r) {
        deny.push(r);
        // A "!" rule listed after a deny rule carves one file back out of it.
        if (r === "Read(./.env.*)" && o.keepEnvExample) deny.push("Read(!./.env.example)");
      });
    }

    const net = [bash("curl *"), bash("wget *")];
    if (o.net === "deny") net.forEach(function (r) { deny.push(r); });
    else if (o.net === "ask") net.forEach(function (r) { ask.push(r); });

    const rm = [bash("rm -rf *"), bash("rm -fr *")];
    if (o.rm === "deny") rm.forEach(function (r) { deny.push(r); });
    else if (o.rm === "ask") rm.forEach(function (r) { ask.push(r); });

    if (o.push === "deny") deny.push(bash("git push *"));
    else if (o.push === "ask") {
      ask.push(bash("git push *"));
      deny.push(bash("git push --force *"), bash("git push -f *"));
    }

    if (o.deploy) {
      uniq(tool.publish.concat(["terraform apply *", "kubectl apply *", "docker push *"])).forEach(function (p) { ask.push(bash(p)); });
      deny.push(bash("terraform destroy *"));
    }

    const perms = {};
    if (allow.length) perms.allow = uniq(allow);
    if (ask.length) perms.ask = uniq(ask);
    if (deny.length) perms.deny = uniq(deny);
    if (o.mode === "acceptEdits" || o.mode === "plan") perms.defaultMode = o.mode;
    if (o.blockBypass) perms.disableBypassPermissionsMode = "disable";

    const doc = { "$schema": SCHEMA };
    if (Object.keys(perms).length) doc.permissions = perms;

    // Network hosts.
    let hosts = [];
    (o.presets || []).forEach(function (k) { if (HOST_PRESETS[k]) hosts = hosts.concat(HOST_PRESETS[k].hosts); });
    const parsed = parseHosts(o.customHosts);
    if (parsed.bad.length) errors.push("These hosts are not valid, so they were left out: " + parsed.bad.join(", ") + ". Use names like registry.npmjs.org or *.example.com. A bare * or a whole-domain wildcard like *.com is not accepted.");
    hosts = uniq(hosts.concat(parsed.hosts));

    if (o.sandbox) {
      const sb = { enabled: true };
      if (o.failIfUnavailable) sb.failIfUnavailable = true;
      if (o.autoAllowSandboxed) sb.autoAllowBashIfSandboxed = true;
      if (o.strictSandbox) sb.allowUnsandboxedCommands = false;
      const network = {};
      if (hosts.length) network.allowedDomains = hosts;
      if (o.strictAllowlist) {
        if (o.target === "user") {
          if (hosts.length) network.strictAllowlist = true;
          else warnings.push("Strict allowlist needs at least one host. Pick a preset or add your own.");
        } else {
          warnings.push("Strict allowlist only works from ~/.claude/settings.json, because a repository can't turn it on. Choose the personal file to include it.");
        }
      }
      if (Object.keys(network).length) sb.network = network;
      doc.sandbox = sb;
    } else {
      warnings.push("The sandbox is off. Deny and ask rules only match the command text Claude writes. The sandbox is what holds at the operating system level.");
    }

    if (o.autoAllowSandboxed && !o.sandbox) warnings.push("Skipping prompts for sandboxed commands needs the sandbox on.");
    if (o.mode === "plan") warnings.push("Plan mode starts every session read-only until you approve a plan.");
    if (o.denySecrets && o.sandbox) warnings.push("Claude Code also applies Read deny rules to sandboxed commands. On Linux, git over SSH then fails if it can't read your key in ~/.ssh. On macOS, SSH remotes fail inside the sandbox anyway. An HTTPS remote avoids both.");
    if (o.push === "deny") warnings.push("git push is denied outright. Claude can commit but you push yourself.");

    const json = JSON.stringify(doc, null, 2) + "\n";
    const file = o.target === "user" ? "~/.claude/settings.json" : ".claude/settings.json";

    const readme = "## Agent permissions\n\nClaude Code permissions and sandbox settings for this repo live in `.claude/settings.json`. "
      + "Generated with PTS agent config generator: " + pageUrl(site, "readme") + "\n"
      + "Check the file any time with the free in-browser scanner: " + scannerUrl(site, "readme") + "\n";
    const commit = "Add Claude Code permissions and sandbox settings\n\n"
      + "Generated with PTS agent config generator: " + pageUrl(site, "commit") + "\n";

    return { json: json, doc: doc, file: file, readme: readme, commit: commit, warnings: warnings, errors: errors, hosts: hosts };
  }

  const api = { generate: generate, parseHosts: parseHosts, KEYS: KEYS, DEFAULTS: DEFAULTS, PROJECTS: PROJECTS, HOST_PRESETS: HOST_PRESETS, SECRET_DENY: SECRET_DENY };
  root.PTSClaudeConfigGen = api;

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
    const form = $("cc-form");
    if (!form) return;
    const siteAttr = form.getAttribute("data-site") || DEFAULT_SITE;
    const outJson = $("cc-out");
    const outReadme = $("cc-readme");
    const outCommit = $("cc-commit");
    const notes = $("cc-notes");
    const verdict = $("cc-verdict");
    const fileName = $("cc-file");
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
        site: siteAttr,
        project: val("project"), pm: val("pm"), target: val("target"), mode: val("mode"),
        allowTests: checked("allowTests"), allowLint: checked("allowLint"), allowBuild: checked("allowBuild"),
        denySecrets: checked("denySecrets"), keepEnvExample: checked("keepEnvExample"),
        net: val("net"), rm: val("rm"), push: val("push"),
        deploy: checked("deploy"), blockBypass: checked("blockBypass"),
        sandbox: checked("sandbox"), strictSandbox: checked("strictSandbox"),
        failIfUnavailable: checked("failIfUnavailable"), autoAllowSandboxed: checked("autoAllowSandboxed"),
        presets: presets, customHosts: val("customHosts"), strictAllowlist: checked("strictAllowlist") && val("target") === "user"
      };
    }

    function syncControls(o) {
      const nodeOnly = $("cc-pm-wrap");
      if (nodeOnly) nodeOnly.hidden = o.project !== "node";
      const sub = ["strictSandbox", "failIfUnavailable", "autoAllowSandboxed"];
      sub.forEach(function (n) { form.elements[n].disabled = !o.sandbox; });
      form.elements.keepEnvExample.disabled = !o.denySecrets;
      form.elements.strictAllowlist.disabled = o.target !== "user" || !o.sandbox;
    }

    function setList(box, items, cls) {
      while (box.firstChild) box.removeChild(box.firstChild);
      items.forEach(function (t) { box.appendChild(el("li", cls, t)); });
      box.hidden = items.length === 0;
    }

    function run() {
      const o = read();
      syncControls(o);
      current = generate(o);
      outJson.textContent = current.json;
      outReadme.textContent = current.readme;
      outCommit.textContent = current.commit;
      fileName.textContent = current.file;
      setList(notes, current.errors.concat(current.warnings), "");
      if (root.PTSSettingsScan) {
        const r = root.PTSSettingsScan.scan(current.json);
        const c = r.counts;
        const total = r.findings.length;
        verdict.textContent = total === 0
          ? "PTS settings scanner: nothing flagged. That does not prove the file is safe. See the limits below."
          : "PTS settings scanner: " + c.high + " high, " + c.medium + " medium, " + c.low + " low, " + c.info + " notes. Turning guardrails off shows up here.";
      }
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
    form.addEventListener("submit", function (e) { e.preventDefault(); copy($("cc-copy-json"), current.json, "Copy settings.json"); });
    $("cc-copy-readme").addEventListener("click", function (e) { copy(e.currentTarget, current.readme, "Copy README snippet"); });
    $("cc-copy-commit").addEventListener("click", function (e) { copy(e.currentTarget, current.commit, "Copy commit message"); });
    $("cc-reset").addEventListener("click", function () { form.reset(); run(); });
    run();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(typeof globalThis !== "undefined" ? globalThis : this);

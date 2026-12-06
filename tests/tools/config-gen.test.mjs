import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { loadTool } from "./load.mjs";

const C = loadTool("claude-config-gen.js", "PTSClaudeConfigGen");
const S = loadTool("settings-scan.js", "PTSSettingsScan");
const root = join(dirname(fileURLToPath(import.meta.url)), "../..");
const plain = (x) => JSON.parse(JSON.stringify(x));

function paths(obj, prefix = "") {
  const out = [];
  for (const [k, v] of Object.entries(obj)) {
    const p = prefix ? prefix + "." + k : k;
    out.push(p);
    if (v && typeof v === "object" && !Array.isArray(v)) out.push(...paths(v, p));
  }
  return out;
}

// Every combination of the choices that the scanner treats as guardrails.
function* combos() {
  for (const project of ["node", "python", "go", "rust", "other"])
    for (const pm of project === "node" ? ["npm", "pnpm", "yarn"] : ["npm"])
      for (const net of ["deny", "ask"])
        for (const rm of ["deny", "ask"])
          for (const push of ["deny", "ask"])
            for (const target of ["project", "user"])
              for (const mode of ["default", "acceptEdits", "plan"])
                for (const hosts of [[], ["github", "npm"]])
                  yield { project, pm, net, rm, push, target, mode, presets: hosts, allowBuild: pm === "npm", strictAllowlist: target === "user" && hosts.length > 0, autoAllowSandboxed: push === "ask", failIfUnavailable: mode === "plan" };
}

test("Claude generator output is strict JSON and uses only verified keys", () => {
  let n = 0;
  for (const o of combos()) {
    const r = C.generate(o);
    assert.ok(!r.json.split("\n").some((l) => /^\s*(\/\/|\/\*|#)/.test(l)), "no comment lines");
    assert.ok(!/,\s*[}\]]/.test(r.json), "no trailing commas");
    const doc = JSON.parse(r.json);
    assert.deepEqual(plain(doc), plain(r.doc));
    for (const p of paths(doc)) assert.ok(C.KEYS.includes(p), "unverified key " + p);
    n += 1;
  }
  assert.ok(n > 500);
});

test("the scanner rates every generated config as clean", () => {
  for (const o of combos()) {
    const r = C.generate(o);
    const res = S.scan(r.json);
    assert.deepEqual(plain(res.findings.map((f) => f.title)), [], JSON.stringify(o));
    assert.equal(r.errors.length, 0);
  }
});

test("defaults write the settings from the brief", () => {
  const { doc } = C.generate({});
  assert.equal(doc.$schema, "https://json.schemastore.org/claude-code-settings.json");
  assert.deepEqual(plain(doc.sandbox), { enabled: true, allowUnsandboxedCommands: false });
  assert.equal(doc.permissions.disableBypassPermissionsMode, "disable");
  for (const r of ["Read(./.env)", "Read(./.env.*)", "Read(~/.ssh/**)", "Bash(curl *)", "Bash(wget *)", "Bash(rm -rf *)", "Bash(git push *)"]) {
    assert.ok(doc.permissions.deny.includes(r), r);
  }
  assert.ok(doc.permissions.allow.includes("Bash(npm run test *)"));
  assert.ok(!doc.permissions.allow.some((r) => /^Bash\((\*|npm \*|git \*)\)$/.test(r)));
  // the "!" carve-out comes after the rule it carves from
  const d = doc.permissions.deny;
  assert.ok(d.indexOf("Read(!./.env.example)") > d.indexOf("Read(./.env.*)"));
});

test("allow rules never include the shapes the scanner flags as open-ended", () => {
  for (const project of Object.keys(C.PROJECTS)) {
    for (const pm of ["npm", "pnpm", "yarn"]) {
      const { doc } = C.generate({ project, pm, allowBuild: true });
      for (const rule of doc.permissions.allow || []) {
        const spec = rule.slice(5, -1);
        assert.ok(!/^(python3?|node|bash|sh|npx|sudo|curl|wget|rm|docker|aws) /.test(spec), rule);
        assert.ok(/ \*$/.test(spec), "star goes last, after a space: " + rule);
      }
    }
  }
});

test("choices change the output", () => {
  const ask = C.generate({ push: "ask", net: "ask", rm: "none" }).doc.permissions;
  assert.ok(ask.ask.includes("Bash(git push *)") && ask.deny.includes("Bash(git push --force *)"));
  assert.ok(ask.ask.includes("Bash(curl *)") && !ask.deny.includes("Bash(curl *)"));
  assert.ok(!ask.deny.includes("Bash(rm -rf *)"));
  const off = C.generate({ sandbox: false });
  assert.equal(off.doc.sandbox, undefined);
  assert.ok(off.warnings.some((w) => /sandbox is off/.test(w)));
  assert.ok(S.scan(off.json).findings.some((f) => /sandbox/i.test(f.title)), "the scanner notices");
  assert.equal(C.generate({ mode: "acceptEdits" }).doc.permissions.defaultMode, "acceptEdits");
  assert.equal(C.generate({ mode: "bypassPermissions" }).doc.permissions.defaultMode, undefined);
  assert.equal(C.generate({ blockBypass: false }).doc.permissions.disableBypassPermissionsMode, undefined);
  assert.equal(C.generate({ denySecrets: false }).doc.permissions.deny.some((r) => r.startsWith("Read(")), false);
});

test("network hosts: presets and custom hosts, bad entries refused", () => {
  const r = C.generate({ presets: ["github"], customHosts: "api.example.com\n*.internal.example.com, EXAMPLE.org:8443", strictAllowlist: true, target: "user" });
  assert.deepEqual(plain(r.doc.sandbox.network.allowedDomains), ["github.com", "api.github.com", "api.example.com", "*.internal.example.com", "example.org:8443"]);
  assert.equal(r.doc.sandbox.network.strictAllowlist, true);
  for (const bad of ["*", "*.*", "*.com", "localhost", "a b", "http://x.com", "x..com", "-x.com", "x.com/path"]) {
    const g = C.generate({ customHosts: bad });
    assert.equal(g.doc.sandbox.network, undefined, bad);
    assert.ok(g.errors.length > 0, bad);
  }
  // strictAllowlist only works from the personal file
  const proj = C.generate({ presets: ["npm"], strictAllowlist: true, target: "project" });
  assert.equal(proj.doc.sandbox.network.strictAllowlist, undefined);
  assert.ok(proj.warnings.some((w) => /personal file|settings.json/.test(w)));
  assert.ok(C.generate({ strictAllowlist: true, target: "user" }).warnings.some((w) => /at least one host/.test(w)));
});

test("attribution goes in the README snippet and commit message, with tracked links", () => {
  const r = C.generate({});
  for (const text of [r.readme, r.commit]) {
    assert.match(text, /Generated with PTS agent config generator: https:\/\/agents\.paxtechnologyservices\.com\/tools\/claude-code-config-generator\/\?utm_source=generated&utm_medium=(readme|commit)&utm_campaign=claude-config-generator/);
  }
  assert.ok(!/\bAI\b|assistant/i.test(r.readme + r.commit));
  assert.ok(!r.json.includes("Generated with"), "the JSON itself stays clean");
  assert.match(C.generate({ site: "http://127.0.0.1:8000/" }).readme, /^## Agent permissions[\s\S]*http:\/\/127\.0\.0\.1:8000\/tools\//);
});

// ---- the built pages

const page = (p) => readFileSync(join(root, "docs", p, "index.html"), "utf8");
const built = existsSync(join(root, "docs/tools/claude-code-config-generator/index.html"));

test("built generator pages: CSP, defaults, links back", { skip: !built }, () => {
  for (const p of ["tools/claude-code-config-generator", "tools/codex-config-generator", "badges"]) {
    const h = page(p);
    assert.match(h, /connect-src 'none'/, p);
    assert.match(h, /utm_source=site&amp;utm_medium=[a-z-]+&amp;utm_campaign=tool-(claude-config-gen|codex-config-gen|badges)/, p + " checklist CTA");
    assert.ok(!/<script(?![^>]*\b(src=|type="application\/ld\+json"))/.test(h), "no inline scripts");
    assert.ok(!/ style="/.test(h), "no inline styles");
  }
  // form defaults in the HTML match DEFAULTS in the script
  const h = page("tools/claude-code-config-generator");
  const checked = [...h.matchAll(/<input type="checkbox" id="(\w+)" name="(\w+)"( checked)?>/g)].reduce((a, m) => ({ ...a, [m[2]]: !!m[3] }), {});
  for (const k of ["allowTests", "allowLint", "allowBuild", "denySecrets", "keepEnvExample", "deploy", "blockBypass", "sandbox", "strictSandbox", "failIfUnavailable", "autoAllowSandboxed", "strictAllowlist"]) {
    assert.equal(checked[k], !!C.DEFAULTS[k], k);
  }
  for (const k of ["net", "rm", "push", "target"]) {
    const m = h.match(new RegExp(`name="${k}" value="(\\w+)" checked`));
    assert.equal(m && m[1], C.DEFAULTS[k], k);
  }
});

test("built pages link to each other and to the README", { skip: !built }, () => {
  const idx = page("tools");
  for (const p of ["/tools/claude-code-config-generator/", "/tools/codex-config-generator/", "/badges/"]) assert.ok(idx.includes(`href="${p}"`), "tools index links " + p);
  const scanner = page("tools/claude-code-settings-scanner");
  assert.ok(scanner.includes('href="/tools/claude-code-config-generator/"'), "scanner links the generator");
  assert.ok(page("tools/mcp-tool-diff").includes('href="/badges/"'), "diff checker links the badges");
  const readme = readFileSync(join(root, "README.md"), "utf8");
  assert.match(readme, /claude-code-config-generator/);
  assert.match(readme, /codex-config-generator/);
  assert.match(readme, /\/badges\//);
});

test("badges: static SVGs, honest wording, Markdown links with utm_source=badge", { skip: !built }, () => {
  const h = page("badges");
  assert.match(h, /These badges are self-declared/);
  const slugs = ["mcp-tools-pinned", "agent-config-scanned", "deny-rules-on", "agent-sandbox-on", "codex-sandbox-workspace-write"];
  for (const s of slugs) {
    const svg = readFileSync(join(root, "docs/badges", s + ".svg"), "utf8");
    assert.match(svg, /^<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg"/);
    assert.ok(!/<script|href=|onload|<image|<foreignObject/i.test(svg), "static, no script or external refs");
    assert.match(svg, /<title>[^<]*\(self-declared\)<\/title>/);
    assert.match(svg, /role="img" aria-label="[^"]*\(self-declared\)"/);
    const md = h.match(new RegExp(`\\[!\\[[^\\]]*self-declared\\)\\]\\(https://agents\\.paxtechnologyservices\\.com/badges/${s}\\.svg\\)\\]\\((https://agents\\.paxtechnologyservices\\.com/tools/[a-z-]+/\\?utm_source=badge&amp;utm_medium=readme&amp;utm_campaign=${s})\\)`));
    assert.ok(md, "markdown snippet for " + s);
  }
  assert.ok(!/\bAI\b|assistant/i.test(h.match(/<main[\s\S]*<\/main>/)[0]));
});

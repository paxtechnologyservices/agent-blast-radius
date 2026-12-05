import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { loadTool } from "./load.mjs";

const mcp = loadTool("mcp-diff.js", "PTSMcpDiff");

const tool = (name, extra = {}) => ({
  name,
  description: "Does " + name,
  inputSchema: { type: "object", properties: { a: { type: "string" } } },
  annotations: { readOnlyHint: true },
  ...extra,
});

const j = (o) => JSON.stringify(o);
const summary = (r) => JSON.parse(JSON.stringify(r.items.map((i) => [i.kind, i.name, i.fields.map((f) => f.key)])));

test("identical lists match, key order ignored", () => {
  const a = { tools: [tool("a"), tool("b")] };
  const b = { tools: [{ annotations: { readOnlyHint: true }, name: "b", inputSchema: { properties: { a: { type: "string" } }, type: "object" }, description: "Does b" }, tool("a")] };
  const r = mcp.compare(j(a), j(b));
  assert.equal(r.ok, true);
  assert.equal(r.text, "tool list matches the pin");
});

test("NEW, REMOVED and CHANGED with fields, annotations included", () => {
  const before = { tools: [tool("read"), tool("gone"), tool("desc")] };
  const after = { tools: [tool("read", { annotations: { readOnlyHint: false } }), tool("desc", { description: "new words" }), tool("fresh")] };
  const r = mcp.compare(j(before), j(after));
  assert.deepEqual(summary(r), [["REMOVED", "gone", []], ["CHANGED", "desc", ["description"]], ["NEW", "fresh", []], ["CHANGED", "read", ["annotations"]]].sort((x, y) => (x[1] < y[1] ? -1 : 1)));
  const read = r.items.find((i) => i.name === "read");
  assert.equal(read.fields[0].changes[0].path, "annotations.readOnlyHint");
  assert.equal(read.fields[0].changes[0].before, "true");
  assert.equal(read.fields[0].changes[0].after, "false");
  assert.match(r.text, /^CHANGED {2}read: annotations$/m);
  assert.match(r.text, /^NEW {6}fresh$/m);
  assert.match(r.text, /review the changes above/);
  assert.deepEqual({ ...r.counts }, { before: 3, after: 3, NEW: 1, REMOVED: 1, CHANGED: 2 });
});

test("a removed annotations block and an added one are both reported", () => {
  const a = { tools: [{ name: "x", description: "d" }] };
  const b = { tools: [{ name: "x", description: "d", annotations: { readOnlyHint: true } }] };
  assert.deepEqual(summary(mcp.compare(j(a), j(b))), [["CHANGED", "x", ["annotations"]]]);
  assert.deepEqual(summary(mcp.compare(j(b), j(a))), [["CHANGED", "x", ["annotations"]]]);
});

test("accepts a lockfile from mcp_pin.py, a JSON-RPC result, an array and line-delimited pages", () => {
  const lock = { a: tool("a"), b: tool("b") };
  const rpc = { jsonrpc: "2.0", id: 2, result: { tools: [tool("a"), tool("b")] } };
  const arr = [tool("a"), tool("b")];
  const pages = j({ jsonrpc: "2.0", id: 1, result: { protocolVersion: "x" } }) + "\n" + j({ jsonrpc: "2.0", id: 2, result: { tools: [tool("a")], nextCursor: "c" } }) + "\n" + j({ jsonrpc: "2.0", id: 3, result: { tools: [tool("b")] } });
  for (const x of [lock, rpc, arr]) {
    for (const y of [lock, rpc, arr]) assert.equal(mcp.compare(j(x), j(y)).ok, true);
  }
  assert.equal(mcp.compare(j(lock), pages).ok, true);
});

test("clear errors on bad input", () => {
  assert.throws(() => mcp.compare("", "{}"), /Before is empty/);
  assert.throws(() => mcp.compare("{", "{}"), /Before is not valid JSON/);
  assert.throws(() => mcp.compare("[]", j({ jsonrpc: "2.0", id: 1, error: { code: -1, message: "x" } })), /error response/);
  assert.throws(() => mcp.compare("[]", j({ foo: 1 })), /does not look like a tool list/);
  assert.throws(() => mcp.compare(j([{ description: "no name" }]), "[]"), /no string "name"/);
});

test("hostile names do not pollute prototypes", () => {
  const evil = '{"tools":[{"name":"__proto__","description":"x"},{"name":"constructor","description":"y"}]}';
  const r = mcp.compare("[]", evil);
  assert.equal(r.counts.NEW, 2);
  assert.equal({}.description, undefined);
});

test("duplicate names produce a warning", () => {
  const r = mcp.compare(j([tool("a"), tool("a", { description: "later" })]), j([tool("a")]));
  assert.ok(r.warnings.some((w) => /more than once/.test(w)));
});

// Same verdict as the diff loop in mcp_pin.py on seeded random edits.
test("agrees with mcp_pin.py on random edits", (t) => {
  const root = join(dirname(fileURLToPath(import.meta.url)), "../..");
  if (spawnSync("python3", ["--version"]).status !== 0) { t.skip("python3 not found"); return; }
  let seed = 99;
  const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const pick = (a) => a[Math.floor(rnd() * a.length)];
  const cases = [];
  for (let i = 0; i < 300; i++) {
    const names = ["a", "b", "c", "d", "e"].filter(() => rnd() < 0.7);
    const old = {};
    names.forEach((n) => { old[n] = tool(n); });
    const now = JSON.parse(JSON.stringify(old));
    Object.keys(now).forEach((n) => {
      const r = rnd();
      if (r < 0.15) delete now[n];
      else if (r < 0.3) now[n].annotations = { readOnlyHint: !now[n].annotations.readOnlyHint };
      else if (r < 0.4) now[n].description += " more";
      else if (r < 0.5) now[n].inputSchema.properties.extra = { type: pick(["string", "number"]) };
      else if (r < 0.55) delete now[n].annotations;
      else if (r < 0.6) now[n].title = "T";
    });
    if (rnd() < 0.3) now["z" + i] = tool("z");
    cases.push([old, now]);
  }
  const code = `
import sys, json
cases = json.load(sys.stdin)
res = []
for old, now in cases:
    out = []
    for name in sorted(set(old) | set(now)):
        if name not in now: out.append(["REMOVED", name, []])
        elif name not in old: out.append(["NEW", name, []])
        elif old[name] != now[name]:
            keys = [k for k in set(old[name]) | set(now[name]) if old[name].get(k) != now[name].get(k)]
            out.append(["CHANGED", name, sorted(keys)])
    res.append(out)
print(json.dumps(res))
`;
  const py = spawnSync("python3", ["-c", code], { input: JSON.stringify(cases), encoding: "utf8" });
  assert.equal(py.status, 0, py.stderr);
  const expected = JSON.parse(py.stdout);
  cases.forEach(([old, now], i) => {
    assert.deepEqual(summary(mcp.compare(j(old), j(now))), expected[i], "case " + i);
  });
  assert.ok(root);
});

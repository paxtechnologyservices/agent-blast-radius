import test from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { loadTool } from "./load.mjs";

const btc = loadTool("btc-script.js", "PTSBtcScript");
const hex = (h) => btc.fromHex(h);

// Same vectors as test_classify.py from the BIP-361 article, plus the classifier's other shapes.
const VECTORS = {
  "4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac": ["p2pk (uncompressed)", true],
  "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac": ["p2pkh", false],
  "0014751e76e8199196d454941c45d1b3a323f1433bd6": ["p2wpkh", false],
  "512079be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798": ["p2tr (output key is on-chain)", true],
  "00201863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262": ["p2wsh", false],
  ["a914" + "11".repeat(20) + "87"]: ["p2sh", false],
  ["5220" + "00".repeat(32)]: ["witness v2 (proposed P2MR in BIP-360; not active)", false],
  ["21" + "02" + "11".repeat(32) + "ac"]: ["p2pk (compressed)", true],
  "6a0b68656c6c6f20776f726c64": ["op_return (data, unspendable)", false],
  ["5121" + "02" + "11".repeat(32) + "51ae"]: ["bare multisig", true],
  "51020102": ["unknown witness v1", null],
  "00": ["nonstandard/unknown", null],
};

test("classifier matches the Python vectors", () => {
  for (const [h, [kind, exposed]] of Object.entries(VECTORS)) {
    assert.deepEqual(Array.from(btc.classify(hex(h))), [kind, exposed], h);
  }
});

test("sha256 matches node crypto", () => {
  for (const len of [0, 1, 3, 55, 56, 63, 64, 65, 119, 120, 1000]) {
    const data = Uint8Array.from({ length: len }, (_, i) => (i * 7 + 3) & 255);
    assert.equal(btc.toHex(btc.sha256(data)), createHash("sha256").update(data).digest("hex"), "len " + len);
  }
});

const ADDRESSES = [
  // [address, expected scriptPubKey, kind]
  ["1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa", "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac", "p2pkh"],
  ["3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy", "a914b472a266d0bd89c13706a4132ccfb16f7c3b9fcb87", "p2sh"],
  ["BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4", "0014751e76e8199196d454941c45d1b3a323f1433bd6", "p2wpkh"],
  ["bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4", "0014751e76e8199196d454941c45d1b3a323f1433bd6", "p2wpkh"],
  ["tb1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3q0sl5k7", "00201863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262", "p2wsh"],
  ["bc1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3qccfmv3", "00201863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262", "p2wsh"],
  ["bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0", "512079be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798", "p2tr (output key is on-chain)"],
  ["tb1pqqqqp399et2xygdj5xreqhjjvcmzhxw4aywxecjdzew6hylgvsesf3hn0c", "5120000000c4a5cad46221b2a187905e5266362b99d5e91c6ce24d165dab93e86433", "p2tr (output key is on-chain)"],
  // BIP350 valid vectors for other witness versions
  ["BC1SW50QGDZ25J", "6002751e", "unknown witness v16"],
  ["bc1zw508d6qejxtdg4y5r3zarvaryvaxxpcs", "5210751e76e8199196d454941c45d1b3a323", "unknown witness v2"],
  ["mipcBbFg9gMiCh81Kj8tqqdgoZub1ZJRfn", "76a914243f1394f44554f4ce3fd68649c19adc483ce92488ac", "p2pkh"],
  ["2MzQwSSnBHWHqSAqtTVQ6v47XtaisrJa1Vc", "a9144e9f39ca4688ff102128ea4ccda34105324305b087", "p2sh"],
];

test("addresses decode to the right scriptPubKey and type", () => {
  for (const [addr, spk, kind] of ADDRESSES) {
    const r = btc.check(addr);
    assert.equal(r.error, undefined, addr + " -> " + r.error);
    assert.equal(r.scriptHex, spk, addr);
    assert.equal(r.kind, kind, addr);
  }
});

test("exposure flag per type", () => {
  assert.equal(btc.check("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa").exposed, false);
  assert.equal(btc.check("bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0").exposed, true);
  assert.equal(btc.check("4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac").exposed, true);
});

// Invalid vectors from BIP173 and BIP350
const INVALID = [
  "tc1qw508d6qejxtdg4y5r3zarvary0c5xw7kg3g4ty",
  "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t5",
  "BC13W508D6QEJXTDG4Y5R3ZARVARY0C5XW7KN40WF2",
  "bc1rw5uspcuh",
  "bc10w508d6qejxtdg4y5r3zarvary0c5xw7kw508d6qejxtdg4y5r3zarvary0c5xw7kw5rljs90",
  "BC1QR508D6QEJXTDG4Y5R3ZARVARYV98GJ9P",
  "tb1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3q0sL5k7",
  "bc1zw508d6qejxtdg4y5r3zarvaryvqyzf3du",
  "tb1qrp33g0q5c5txsp9arysrx4k6zdkfs4nce4xj0gdcccefvpysxf3pjxtptv",
  "bc1gmk9yu",
  "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqh2y7hd", // bech32, not bech32m
  "tb1z0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqglt7rf",
  "BC1S0XLXVLHEMJA6C4DQV22UAPCTQUPFHLXM9H8Z3K2E72Q4K9HCZ7VQ54WELL",
  "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kemeawh",
  "tb1q0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vq24jc47",
  "bc1p38j9r5y49hruaue7wxjce0updqjuyyx0kh56v8s25huc6995vvpql3jow4",
  "BC130XLXVLHEMJA6C4DQV22UAPCTQUPFHLXM9H8Z3K2E72Q4K9HCZ7VQ7ZWS8R",
  "bc1pw5dgrnzv",
  "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7v8n0nx0muaewav253zgeav",
  "BC1QR508D6QEJXTDG4Y5R3ZARVARYV98GJ9P",
  "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vq47Zagq",
  "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7v07qwwzcrf",
  "tb1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vpggkg4j",
  "bc1gmk9yu",
];

test("invalid segwit addresses are rejected", () => {
  for (const a of INVALID) assert.ok(btc.check(a).error, a);
});

test("base58 checksum typos are rejected", () => {
  assert.ok(btc.check("1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNb").error);
  assert.ok(btc.check("3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLz").error);
});

test("private keys are refused", () => {
  const wif = "5HueCGU8rMjxEXxiPuD5BDku4MkFqeZyd4dZ1jvhTVqvbTLvyTJ"; // well-known test key from the Bitcoin wiki
  const r = btc.check(wif);
  assert.match(r.error, /private key/);
  assert.match(btc.check("xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi").error, /private key/);
});

test("hex input forms", () => {
  const spk = "0014751e76e8199196d454941c45d1b3a323f1433bd6";
  for (const form of [spk, "0x" + spk, spk.toUpperCase(), spk.replace(/(..)/g, "$1 ").trim()]) {
    assert.equal(btc.check(form).kind, "p2wpkh", form);
  }
  assert.match(btc.check("001").error, /odd number/);
  assert.match(btc.check("hello").error, /not hex/);
  assert.match(btc.check("").error, /Paste/);
  assert.match(btc.check("02" + "11".repeat(32)).error, /public key/);
});

// Parity with tools/classify_spk.py on seeded random scripts, when python3 is available.
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

test("classifier agrees with classify_spk.py on random scripts", (t) => {
  const root = join(dirname(fileURLToPath(import.meta.url)), "../..");
  const probe = spawnSync("python3", ["--version"]);
  if (probe.status !== 0) { t.skip("python3 not found"); return; }
  let seed = 12345;
  const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  const rb = (n) => Array.from({ length: n }, () => Math.floor(rnd() * 256));
  const hexOf = (a) => a.map((x) => x.toString(16).padStart(2, "0")).join("");
  const scripts = [];
  for (let i = 0; i < 3000; i++) {
    const kind = Math.floor(rnd() * 9);
    let s;
    if (kind === 0) s = [33, 2 + Math.floor(rnd() * 3), ...rb(32), 0xac];
    else if (kind === 1) s = [65, 4, ...rb(64), 0xac];
    else if (kind === 2) s = [0x76, 0xa9, 20, ...rb(20), 0x88, 0xac];
    else if (kind === 3) s = [0xa9, 20, ...rb(20), 0x87];
    else if (kind === 4) { const len = 2 + Math.floor(rnd() * 39); const ops = [0, ...Array.from({ length: 16 }, (_, k) => 0x51 + k)]; s = [ops[Math.floor(rnd() * ops.length)], len, ...rb(len)]; }
    else if (kind === 5) s = [0x51 + Math.floor(rnd() * 16), ...rb(Math.floor(rnd() * 80)), 0xae];
    else if (kind === 6) s = [0x6a, ...rb(Math.floor(rnd() * 40))];
    else if (kind === 7) { const len = [20, 32][Math.floor(rnd() * 2)]; s = [[0, 0x51, 0x52][Math.floor(rnd() * 3)], len, ...rb(len)]; }
    else s = rb(1 + Math.floor(rnd() * 70));
    scripts.push(hexOf(s));
  }
  const py = spawnSync("python3", ["-c", `
import sys, json
sys.path.insert(0, ${JSON.stringify(join(root, "tools"))})
from classify_spk import classify
print(json.dumps([list(classify(bytes.fromhex(h))) for h in json.load(sys.stdin)]))
`], { input: JSON.stringify(scripts), encoding: "utf8" });
  assert.equal(py.status, 0, py.stderr);
  const expected = JSON.parse(py.stdout);
  scripts.forEach((h, i) => {
    assert.deepEqual(Array.from(btc.classify(hex(h))), expected[i], h);
  });
});

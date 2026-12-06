/* Bitcoin script type checker. Runs fully in the browser. Nothing is sent anywhere.
   Classifier mirrors the shapes matched by Solver() in Bitcoin Core src/script/solver.cpp. Educational only. */
(function (root) {
  "use strict";

  const OP_DUP = 0x76, OP_HASH160 = 0xa9, OP_EQUAL = 0x87, OP_EQUALVERIFY = 0x88, OP_CHECKSIG = 0xac;
  const OP_RETURN = 0x6a, OP_CHECKMULTISIG = 0xae;

  /* Returns [kind, exposed]. exposed is true, false or null (unknown). Same logic as classify_spk.py. */
  function classify(spk) {
    const n = spk.length;
    if (n === 35 && spk[0] === 33 && spk[n - 1] === OP_CHECKSIG && (spk[1] === 2 || spk[1] === 3)) return ["p2pk (compressed)", true];
    if (n === 67 && spk[0] === 65 && spk[n - 1] === OP_CHECKSIG && spk[1] === 4) return ["p2pk (uncompressed)", true];
    if (n === 25 && spk[0] === OP_DUP && spk[1] === OP_HASH160 && spk[2] === 20 && spk[23] === OP_EQUALVERIFY && spk[24] === OP_CHECKSIG) return ["p2pkh", false];
    if (n === 23 && spk[0] === OP_HASH160 && spk[1] === 20 && spk[22] === OP_EQUAL) return ["p2sh", false];
    if (n >= 4 && n <= 42 && (spk[0] === 0 || (spk[0] >= 0x51 && spk[0] <= 0x60)) && spk[1] === n - 2) {
      const ver = spk[0] === 0 ? 0 : spk[0] - 0x50;
      const prog = n - 2;
      if (ver === 0 && prog === 20) return ["p2wpkh", false];
      if (ver === 0 && prog === 32) return ["p2wsh", false];
      if (ver === 1 && prog === 32) return ["p2tr (output key is on-chain)", true];
      if (ver === 2 && prog === 32) return ["witness v2 (proposed P2MR in BIP-360; not active)", false];
      return ["unknown witness v" + ver, null];
    }
    if (n > 3 && spk[n - 1] === OP_CHECKMULTISIG && spk[0] >= 0x51 && spk[0] <= 0x60) return ["bare multisig", true];
    if (n >= 1 && spk[0] === OP_RETURN) return ["op_return (data, unspendable)", false];
    return ["nonstandard/unknown", null];
  }

  /* ---------- hex ---------- */
  const HEXDIGITS = "0123456789abcdef";
  function toHex(bytes) {
    let s = "";
    for (let i = 0; i < bytes.length; i++) s += HEXDIGITS[bytes[i] >> 4] + HEXDIGITS[bytes[i] & 15];
    return s;
  }
  function fromHex(h) {
    const out = new Uint8Array(h.length / 2);
    for (let i = 0; i < out.length; i++) out[i] = parseInt(h.substr(i * 2, 2), 16);
    return out;
  }

  /* ---------- sha256 (sync, so the checksum check needs no promises) ---------- */
  const K = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ]);
  function sha256(data) {
    const h = new Uint32Array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]);
    const len = data.length;
    const padded = new Uint8Array(((len + 9 + 63) >> 6) << 6);
    padded.set(data);
    padded[len] = 0x80;
    const dv = new DataView(padded.buffer);
    dv.setUint32(padded.length - 8, Math.floor(len / 0x20000000), false);
    dv.setUint32(padded.length - 4, (len << 3) >>> 0, false);
    const w = new Uint32Array(64);
    const rotr = function (x, n) { return (x >>> n) | (x << (32 - n)); };
    for (let off = 0; off < padded.length; off += 64) {
      for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4, false);
      for (let i = 16; i < 64; i++) {
        const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (let i = 0; i < 64; i++) {
        const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        const ch = (e & f) ^ (~e & g);
        const t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
        const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        const maj = (a & b) ^ (a & c) ^ (b & c);
        const t2 = (S0 + maj) >>> 0;
        hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
      h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
    }
    const out = new Uint8Array(32);
    const odv = new DataView(out.buffer);
    for (let i = 0; i < 8; i++) odv.setUint32(i * 4, h[i], false);
    return out;
  }

  /* ---------- base58check ---------- */
  const B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz";
  function base58Decode(str) {
    let num = 0n;
    for (let i = 0; i < str.length; i++) {
      const v = B58.indexOf(str[i]);
      if (v < 0) return null;
      num = num * 58n + BigInt(v);
    }
    const bytes = [];
    while (num > 0n) { bytes.push(Number(num & 0xffn)); num >>= 8n; }
    let zeros = 0;
    while (zeros < str.length && str[zeros] === "1") zeros++;
    for (let i = 0; i < zeros; i++) bytes.push(0);
    return new Uint8Array(bytes.reverse());
  }

  /* ---------- bech32 / bech32m (BIP173, BIP350) ---------- */
  const CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l";
  const GEN = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3];
  function polymod(values) {
    let chk = 1;
    for (let i = 0; i < values.length; i++) {
      const top = chk >>> 25;
      chk = ((chk & 0x1ffffff) << 5) ^ values[i];
      for (let j = 0; j < 5; j++) if ((top >>> j) & 1) chk ^= GEN[j];
    }
    return chk >>> 0;
  }
  function hrpExpand(hrp) {
    const out = [];
    for (let i = 0; i < hrp.length; i++) out.push(hrp.charCodeAt(i) >> 5);
    out.push(0);
    for (let i = 0; i < hrp.length; i++) out.push(hrp.charCodeAt(i) & 31);
    return out;
  }
  function convertBits(data, from, to) {
    let acc = 0, bits = 0;
    const out = [], maxv = (1 << to) - 1;
    for (let i = 0; i < data.length; i++) {
      acc = (acc << from) | data[i];
      bits += from;
      while (bits >= to) { bits -= to; out.push((acc >> bits) & maxv); }
      acc &= (1 << bits) - 1;
    }
    // Strict padding: fewer than 5 leftover bits, all zero (BIP173).
    if (bits >= from || (acc << (to - bits)) & maxv) return null;
    return out;
  }
  function decodeSegwit(addr) {
    if (addr.length < 14 || addr.length > 90) return { error: "A segwit address is between 14 and 90 characters long." };
    if (addr !== addr.toLowerCase() && addr !== addr.toUpperCase()) return { error: "The address mixes upper and lower case, which bech32 does not allow." };
    const s = addr.toLowerCase();
    const pos = s.lastIndexOf("1");
    if (pos < 1 || pos + 7 > s.length) return { error: "The address has no valid separator or its checksum part is too short." };
    const hrp = s.slice(0, pos);
    const data = [];
    for (let i = pos + 1; i < s.length; i++) {
      const v = CHARSET.indexOf(s[i]);
      if (v < 0) return { error: "The address has a character that is not in the bech32 alphabet: " + s[i] };
      data.push(v);
    }
    const pm = polymod(hrpExpand(hrp).concat(data));
    let enc = null;
    if (pm === 1) enc = "bech32";
    else if (pm === 0x2bc830a3) enc = "bech32m";
    if (!enc) return { error: "The checksum does not match. One or more characters were mistyped." };
    const net = { bc: "mainnet", tb: "testnet", bcrt: "regtest" }[hrp];
    if (!net) return { error: "Unknown address prefix \"" + hrp + "\". Expected bc, tb or bcrt." };
    const payload = data.slice(0, -6);
    if (!payload.length) return { error: "The address has no witness version." };
    const ver = payload[0];
    if (ver > 16) return { error: "Witness version " + ver + " is out of range." };
    const prog = convertBits(payload.slice(1), 5, 8);
    if (!prog || prog.length < 2 || prog.length > 40) return { error: "The witness program has an invalid length or padding." };
    if (ver === 0 && prog.length !== 20 && prog.length !== 32) return { error: "A version 0 witness program must be 20 or 32 bytes." };
    if (ver === 0 && enc !== "bech32") return { error: "Version 0 addresses use bech32, but the checksum is bech32m." };
    if (ver !== 0 && enc !== "bech32m") return { error: "Version " + ver + " addresses use bech32m, but the checksum is plain bech32." };
    const spk = [ver === 0 ? 0 : 0x50 + ver, prog.length].concat(prog);
    return { spk: new Uint8Array(spk), network: net, encoding: enc };
  }

  function decodeBase58Address(addr) {
    const raw = base58Decode(addr);
    if (!raw) return null; // not base58
    if (raw.length < 5) return { error: "That is too short to be a base58 address." };
    const body = raw.slice(0, -4), sum = raw.slice(-4);
    const chk = sha256(sha256(body));
    for (let i = 0; i < 4; i++) {
      if (chk[i] !== sum[i]) return { error: "The checksum does not match. One or more characters were mistyped." };
    }
    const ver = body[0];
    if ((ver === 0x80 || ver === 0xef) && (body.length === 33 || body.length === 34)) {
      return { secret: true };
    }
    if (body.length !== 21) return { error: "A base58 address carries a 20-byte hash. This one carries " + (body.length - 1) + " bytes." };
    const h = Array.from(body.slice(1));
    const table = { 0x00: ["p2pkh", "mainnet"], 0x05: ["p2sh", "mainnet"], 0x6f: ["p2pkh", "testnet"], 0xc4: ["p2sh", "testnet"] };
    const t = table[ver];
    if (!t) return { error: "Unknown version byte 0x" + toHex([ver]) + ". Expected 00, 05, 6f or c4." };
    const spk = t[0] === "p2pkh"
      ? [OP_DUP, OP_HASH160, 20].concat(h, [OP_EQUALVERIFY, OP_CHECKSIG])
      : [OP_HASH160, 20].concat(h, [OP_EQUAL]);
    return { spk: new Uint8Array(spk), network: t[1], encoding: "base58check" };
  }

  const NOTES = {
    "p2pk (compressed)": "The public key sits inside the output script itself, so it is visible from the moment coins arrive. This is the oldest style. Early mining rewards used it.",
    "p2pk (uncompressed)": "The public key sits inside the output script itself, so it is visible from the moment coins arrive. This is the oldest style. Early mining rewards used it.",
    "p2pkh": "The output holds a hash of the public key, not the key. The key becomes public the first time coins are spent from this address, because the spending input carries it. If this address has ever spent, the key is already public.",
    "p2sh": "The output holds a hash of a script. What gets revealed depends on that script. A multisig script reveals its keys when it is spent. The script is unknown until then.",
    "p2wpkh": "The output holds a hash of the public key. The key becomes public the first time coins are spent from this address, because the witness carries it. If this address has ever spent, the key is already public.",
    "p2wsh": "The output holds a hash of a script. What gets revealed depends on that script and shows up when the coins are spent.",
    "p2tr (output key is on-chain)": "The output holds a 32-byte output key (an x-only public key, tweaked). That key is on-chain from the start, so it is the kind of exposure the quantum discussions are about.",
    "witness v2 (proposed P2MR in BIP-360; not active)": "Witness version 2 is not active on Bitcoin today. BIP-360 is a proposal that uses it for a script-tree-only output type, which would not put a key in the output. Today, coins locked this way are open to anyone, so real funds should not be here.",
    "bare multisig": "The public keys are listed inside the output script, so they are all visible from the start. This form is rare today.",
    "op_return (data, unspendable)": "This output carries data and cannot be spent, so no key is involved.",
    "nonstandard/unknown": "This does not match any of the common templates, so this tool cannot say whether a key is exposed."
  };

  function describeKind(kind) {
    if (NOTES[kind]) return NOTES[kind];
    if (/^unknown witness/.test(kind)) return "A witness version that this tool does not know. Software that does not know it treats it as spendable by anyone, so check the source before trusting it.";
    return "";
  }

  /* One entry point for the page and the tests. */
  function check(input) {
    let raw = String(input).trim();
    if (!raw) return { error: "Paste a scriptPubKey in hex, or a Bitcoin address." };
    if (/^(xprv|yprv|zprv|tprv)/.test(raw) || /^(5[HJK]|[KL][1-9A-HJ-NP-Za-km-z])[1-9A-HJ-NP-Za-km-z]{49,51}$/.test(raw)) {
      return { error: "That looks like a private key. Do not paste private keys into any website, ours included. Nothing left this page, but clear the box. If the key is real and holds funds, treat it as exposed." };
    }
    if (/^bc1|^tb1|^bcrt1/i.test(raw)) {
      const r = decodeSegwit(raw);
      if (r.error) return { error: r.error };
      return build(r.spk, "address", r.network, r.encoding);
    }
    const hex = raw.replace(/^0x/i, "").replace(/[\s:]/g, "");
    if (/^[0-9a-fA-F]+$/.test(hex) && hex.length % 2 === 0 && hex.length >= 2) {
      const bytes = fromHex(hex.toLowerCase());
      if ((bytes.length === 33 && (bytes[0] === 2 || bytes[0] === 3)) || (bytes.length === 65 && bytes[0] === 4)) {
        return { pubkey: true, scriptHex: hex.toLowerCase(), error: "That is a bare public key, not a script. A public key is public by definition. Paste the scriptPubKey of the output, or the address, instead." };
      }
      return build(bytes, "hex", null, null);
    }
    if (/^[0-9a-fA-F\s:]+$/.test(raw.replace(/^0x/i, "")) && hex.length % 2 === 1) {
      return { error: "That hex has an odd number of digits. Check for a missing or extra character." };
    }
    if (/^[123mn][1-9A-HJ-NP-Za-km-z]{24,34}$/.test(raw)) {
      const r = decodeBase58Address(raw);
      if (r && r.error) return { error: r.error };
      if (r && r.secret) return { error: "That looks like a private key. Do not paste private keys into any website, ours included. Nothing left this page, but clear the box." };
      if (r) return build(r.spk, "address", r.network, r.encoding);
    }
    return { error: "That is not hex and not a Bitcoin address this tool reads. It takes a scriptPubKey in hex, a base58 address (starts with 1 or 3) or a segwit address (starts with bc1)." };
  }

  function build(spk, source, network, encoding) {
    const c = classify(spk);
    return {
      source: source,
      network: network,
      encoding: encoding,
      scriptHex: toHex(spk),
      length: spk.length,
      kind: c[0],
      exposed: c[1],
      note: describeKind(c[0])
    };
  }

  const api = { classify: classify, check: check, sha256: sha256, toHex: toHex, fromHex: fromHex, decodeSegwit: decodeSegwit, decodeBase58Address: decodeBase58Address };
  root.PTSBtcScript = api;

  /* ---------- page wiring ---------- */
  if (typeof document === "undefined") return;

  const tr = (root.PTSI18N && root.PTSI18N.t) || function (s) { return s; };

  const EXAMPLES = [
    ["Genesis block output (P2PK)", "4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac"],
    ["Genesis address (P2PKH)", "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"],
    ["P2SH address", "3J98t1WpEZ73CNmQviecrnyiWrnqRhWNLy"],
    ["P2WPKH address (BIP173)", "bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4"],
    ["P2TR address (BIP350)", "bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0"]
  ];

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function init() {
    const input = document.getElementById("btc-input");
    const out = document.getElementById("btc-result");
    const exWrap = document.getElementById("btc-examples");
    if (!input || !out) return;
    function clearOut() { while (out.firstChild) out.removeChild(out.firstChild); }

    function run() {
      clearOut();
      const r = check(input.value);
      if (r.error) {
        const box = el("div", "tool-msg tool-msg-bad");
        box.setAttribute("role", "alert");
        box.appendChild(el("strong", "", tr("Cannot read that. ")));
        box.appendChild(document.createTextNode(tr(r.error)));
        out.appendChild(box);
        return;
      }
      const label = tr(r.exposed === true ? "Public key visible on-chain" : (r.exposed === false ? "Key not shown until spent" : "Unknown"));
      const cls = r.exposed === true ? "is-bad" : (r.exposed === false ? "is-ok" : "is-warn");
      const head = el("div", "tool-summary " + cls);
      head.appendChild(el("h3", "", tr(r.kind)));
      head.appendChild(el("p", "", label));
      out.appendChild(head);
      out.appendChild(el("p", "", tr(r.note)));
      const dl = el("dl", "facts");
      function row(k, v) { dl.appendChild(el("dt", "", k)); const dd = el("dd"); dd.appendChild(el("code", "", v)); dl.appendChild(dd); }
      row("scriptPubKey (hex)", r.scriptHex);
      row(tr("Length"), tr(r.length + " bytes"));
      if (r.source === "address") row(tr("Network"), r.network + " (" + r.encoding + ")");
      out.appendChild(dl);
      out.appendChild(el("p", "tool-note", tr("This reads the script only. It cannot see the chain, so it cannot tell you whether this address has already spent. A reused address can already have its key public.")));
    }

    document.getElementById("btc-run").addEventListener("click", run);
    document.getElementById("btc-clear").addEventListener("click", function () { input.value = ""; clearOut(); input.focus(); });
    input.addEventListener("keydown", function (e) { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) run(); });
    if (exWrap) {
      EXAMPLES.forEach(function (ex) {
        const b = el("button", "tool-btn tool-btn-quiet", tr(ex[0]));
        b.type = "button";
        b.addEventListener("click", function () { input.value = ex[1]; run(); });
        exWrap.appendChild(b);
      });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(typeof globalThis !== "undefined" ? globalThis : this);

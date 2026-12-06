#!/usr/bin/env python3
"""Static scan of public MCP server packages for tool permissions.

Reproduces the PTS research report "What 400+ MCP servers can do" (Dec 2026).
Nothing here runs a server. Packages are downloaded as archives from npm and
PyPI and read as text. Archives are never installed, imported or executed.

Python 3.9+, standard library only.

Steps (each writes into --work, default ./mcp-scan-work):
  frame     download the official MCP Registry and npm weekly downloads,
            then draw the sample (popular + random + reference servers)
  fetch     download each sampled package archive (no install, no scripts)
  scan      extract tool definitions, env var names and README install lines
  report    aggregate into summary.json, servers.csv and tools.csv

  python3 mcp_permissions_scan.py all --work ./work --out ./data

Heuristics are documented in METHOD below and in README.md. Every metric is a
pattern match on names, descriptions and README text, not a security verdict.
"""
from __future__ import annotations

import argparse
import ast
import concurrent.futures as cf
import csv
import gzip
import hashlib
import io
import json
import os
import random
import re
import statistics
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections import Counter
from pathlib import Path

VERSION = "1.0.0"
REGISTRY = "https://registry.modelcontextprotocol.io/v0/servers"
UA = "pts-mcp-permissions-scan/1.0 (+https://agents.paxtechnologyservices.com/research/)"
SEED = 20261205
N_POPULAR = 200
N_RANDOM = 250
MAX_ARCHIVE = 60 * 1024 * 1024
MAX_FILE = 8 * 1024 * 1024
MAX_SCAN_BYTES = 40 * 1024 * 1024
SRC_EXT = (".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".py")


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------

def http_get(url: str, *, binary: bool = False, tries: int = 4, timeout: int = 60):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read(MAX_ARCHIVE + 1)
                if r.headers.get("Content-Encoding") == "gzip":
                    data = gzip.decompress(data)
            if len(data) > MAX_ARCHIVE:
                raise ValueError("too large")
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            last = e
        except Exception as e:  # noqa: BLE001
            last = e
        time.sleep(2 * (i + 1))
    raise RuntimeError(f"GET failed {url}: {last}")


# ---------------------------------------------------------------------------
# Step 1: sample frame
# ---------------------------------------------------------------------------

def meta(s):
    return s.get("_meta", {}).get("io.modelcontextprotocol.registry/official", {})


def fetch_registry(work: Path) -> list:
    path = work / "registry-raw.json"
    if path.exists():
        return json.loads(path.read_text())
    out, cur = [], None
    while True:
        q = {"limit": 100, "version": "latest"}
        if cur:
            q["cursor"] = cur
        d = http_get(REGISTRY + "?" + urllib.parse.urlencode(q))
        out += d["servers"]
        cur = d.get("metadata", {}).get("nextCursor")
        if not cur:
            break
    path.write_text(json.dumps(out))
    return out


SEARCH_TERMS = ["mcp", "mcp server", "modelcontextprotocol", "model context protocol"]


def fetch_npm_downloads(work: Path, pkgs: list[str]) -> dict:
    """Weekly npm downloads. Unscoped packages: the bulk downloads API (exact).
    Scoped packages: the npm search API, which reports weekly downloads per result.
    The downloads API rate-limits single scoped lookups hard, so a scoped package
    that is not in the top 5,000 results for any search term has no figure and
    ranks as 0 (low popularity)."""
    path = work / "npm-downloads.json"
    if path.exists():
        return json.loads(path.read_text())
    res: dict = {}
    unscoped = [p for p in pkgs if not p.startswith("@")]
    for i in range(0, len(unscoped), 128):
        chunk = unscoped[i:i + 128]
        d = http_get("https://api.npmjs.org/downloads/point/last-week/" + ",".join(chunk)) or {}
        for k in chunk:
            v = d.get(k)
            res[k] = v["downloads"] if v else 0
        time.sleep(0.3)
    wanted = {p for p in pkgs if p.startswith("@")}
    for text in SEARCH_TERMS:
        for frm in range(0, 5000, 250):
            d = http_get("https://registry.npmjs.org/-/v1/search?" + urllib.parse.urlencode({"text": text, "size": 250, "from": frm}))
            objs = (d or {}).get("objects", [])
            for o in objs:
                n = o["package"]["name"]
                if n in wanted and n not in res:
                    res[n] = (o.get("downloads") or {}).get("weekly")
            if len(objs) < 250:
                break
            time.sleep(0.5)
    path.write_text(json.dumps(res))
    return res


def pick_package(server: dict):
    for kind in ("npm", "pypi"):
        for p in server.get("packages") or []:
            if p.get("registryType") == kind and p.get("identifier"):
                return kind, p
    return None, None


def cmd_frame(work: Path) -> None:
    raw = fetch_registry(work)
    live = [s for s in raw if meta(s).get("isLatest") and meta(s).get("status") == "active"]
    by_kind = Counter()
    for s in live:
        sv = s["server"]
        kinds = {p.get("registryType") for p in sv.get("packages") or []}
        if sv.get("remotes"):
            kinds.add("remote")
        for k in kinds or {"none"}:
            by_kind[k] += 1
    cands = []
    for s in live:
        kind, p = pick_package(s["server"])
        if kind:
            cands.append((kind, p, s))
    npm_pkgs = sorted({p["identifier"] for k, p, s in cands if k == "npm"})
    dl = fetch_npm_downloads(work, npm_pkgs)

    chosen, seen_pkg = [], set()

    def add(kind, p, s, frame):
        key = f"{kind}:{p['identifier'].lower()}"
        if key in seen_pkg:
            return False
        seen_pkg.add(key)
        sv = s["server"]
        chosen.append({
            "id": key,
            "frame": frame,
            "registry_name": sv.get("name"),
            "registry_version": sv.get("version"),
            "kind": kind,
            "package": p["identifier"],
            "package_version": p.get("version"),
            "repository": (sv.get("repository") or {}).get("url"),
            "has_remote": bool(sv.get("remotes")),
            "manifest_env": [
                {"name": e.get("name"), "secret": bool(e.get("isSecret"))}
                for e in (p.get("environmentVariables") or []) if e.get("name")
            ],
            "npm_weekly_downloads": dl.get(p["identifier"]) if kind == "npm" else None,
        })
        return True

    # Reference servers maintained in modelcontextprotocol/servers.
    for kind, p, s in cands:
        ident = p["identifier"]
        if (kind == "npm" and ident.startswith("@modelcontextprotocol/server-")) or (
            kind == "pypi" and ident in REFERENCE_PYPI
        ):
            add(kind, p, s, "reference")
    # Popular: top npm packages by last-week downloads.
    npm_rank = sorted(((dl.get(p["identifier"]) or 0, p["identifier"], kind, p, s) for kind, p, s in cands if kind == "npm"),
                      key=lambda t: (-t[0], t[1]))
    n = 0
    for d, ident, kind, p, s in npm_rank:
        if n >= N_POPULAR:
            break
        if add(kind, p, s, "popular"):
            n += 1
    # Random: one entry per registry namespace, seeded.
    rng = random.Random(SEED)
    pool = sorted(cands, key=lambda t: t[2]["server"]["name"])
    rng.shuffle(pool)
    used_ns = {c["registry_name"].split("/")[0] for c in chosen}
    n = 0
    for kind, p, s in pool:
        if n >= N_RANDOM:
            break
        ns = s["server"]["name"].split("/")[0]
        if ns in used_ns:
            continue
        if add(kind, p, s, "random"):
            used_ns.add(ns)
            n += 1
    frame = {
        "scanner_version": VERSION,
        "registry_url": REGISTRY,
        "registry_fetched": time.strftime("%Y-%m-%d", time.localtime((work / "registry-raw.json").stat().st_mtime)),
        "registry_entries_latest_active": len(live),
        "registry_by_kind": dict(by_kind),
        "candidates_npm_or_pypi": len(cands),
        "seed": SEED,
        "sample": chosen,
    }
    (work / "frame.json").write_text(json.dumps(frame, indent=1))
    print(f"frame: {len(chosen)} packages ({Counter(c['frame'] for c in chosen)})")


REFERENCE_PYPI = {"mcp-server-fetch", "mcp-server-git", "mcp-server-time"}


# ---------------------------------------------------------------------------
# Step 2: fetch archives (download only)
# ---------------------------------------------------------------------------

def archive_path(work: Path, item: dict) -> Path:
    h = hashlib.sha256(item["id"].encode()).hexdigest()[:16]
    return work / "archives" / h


def fetch_one(work: Path, item: dict) -> dict:
    dest = archive_path(work, item)
    info_p = dest.with_suffix(".json")
    if info_p.exists():
        return json.loads(info_p.read_text())
    info = {"id": item["id"], "ok": False}
    try:
        if item["kind"] == "npm":
            name = urllib.parse.quote(item["package"], safe="@")
            ver = item.get("package_version") or "latest"
            m = http_get(f"https://registry.npmjs.org/{name}/{urllib.parse.quote(ver)}") or http_get(f"https://registry.npmjs.org/{name}/latest")
            if not m:
                raise ValueError("npm metadata missing")
            url = m["dist"]["tarball"]
            info.update(version=m.get("version"), url=url, fmt="tgz",
                        has_install_scripts=any(k in (m.get("scripts") or {}) for k in ("preinstall", "install", "postinstall")))
        else:
            ver = item.get("package_version")
            m = (ver and http_get(f"https://pypi.org/pypi/{item['package']}/{ver}/json")) or http_get(f"https://pypi.org/pypi/{item['package']}/json")
            if not m:
                raise ValueError("pypi metadata missing")
            files = m.get("urls") or []
            sd = [f for f in files if f["packagetype"] == "sdist"]
            wh = [f for f in files if f["packagetype"] == "bdist_wheel"]
            f = (wh or sd or [None])[0]
            if not f:
                raise ValueError("no files")
            url = f["url"]
            info.update(version=m["info"].get("version"), url=url, fmt="whl" if f in wh else ("zip" if url.endswith(".zip") else "tgz"),
                        readme=(m["info"].get("description") or "")[:200000])
        data = http_get(url, binary=True)
        if data is None:
            raise ValueError("archive missing")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        info.update(ok=True, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    except Exception as e:  # noqa: BLE001
        info["error"] = str(e)[:200]
    info_p.parent.mkdir(parents=True, exist_ok=True)
    info_p.write_text(json.dumps(info))
    return info


def cmd_fetch(work: Path) -> None:
    frame = json.loads((work / "frame.json").read_text())
    with cf.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda it: fetch_one(work, it), frame["sample"]))
    print(f"fetch: {sum(r['ok'] for r in res)}/{len(res)} archives")


# ---------------------------------------------------------------------------
# Step 3: read archives as text
# ---------------------------------------------------------------------------

def iter_members(path: Path, fmt: str):
    """Yield (name, bytes) for source and README files. Read only, never extract to disk."""
    total = 0
    def want(n: str) -> bool:
        low = n.lower()
        if "/node_modules/" in low or low.endswith(".d.ts") or low.endswith(".map") or "/test" in low or "/__tests__/" in low:
            return False
        base = low.rsplit("/", 1)[-1]
        if low.endswith(".json") and base not in ("package.json", "package-lock.json", "tsconfig.json") and "/locales/" not in low:
            return True
        return low.endswith(SRC_EXT) or base.startswith("readme") or base in ("package.json", "pyproject.toml", "server.json", "manifest.json")
    if fmt in ("whl", "zip"):
        with zipfile.ZipFile(path) as z:
            for zi in z.infolist():
                if zi.is_dir() or zi.file_size > MAX_FILE or not want(zi.filename):
                    continue
                total += zi.file_size
                if total > MAX_SCAN_BYTES:
                    return
                yield zi.filename, z.read(zi)
    else:
        with tarfile.open(path, "r:*") as t:
            for ti in t:
                if not ti.isfile() or ti.size > MAX_FILE or not want(ti.name):
                    continue
                total += ti.size
                if total > MAX_SCAN_BYTES:
                    return
                f = t.extractfile(ti)
                if f:
                    yield ti.name, f.read()


# --- string literal helpers -------------------------------------------------

STR = r"""(?:"(?:[^"\\\n]|\\.){0,4000}"|'(?:[^'\\\n]|\\.){0,4000}'|`(?:[^`\\]|\\.){0,8000}`)"""
NAME_LIT = re.compile(r"""(?:\bname|["']name["'])\s*:\s*(["'`])([A-Za-z][A-Za-z0-9_.\-]{1,63})\1""")
DESC_LIT = re.compile(r"""(?:\bdescription|["']description["'])\s*:\s*(""" + STR + r"""(?:\s*\+\s*""" + STR + r""")*)""")
CALL_TOOL_ID = re.compile(r"""\.(?:tool|registerTool)\(\s*([A-Za-z_$][\w$]*)\s*,\s*([A-Za-z_$][\w$]*)?""")
CALL_TOOL = re.compile(r"""\.(tool|registerTool)\(\s*(["'`])([A-Za-z][A-Za-z0-9_.\-]{1,63})\2\s*,\s*""")
ADD_TOOL = re.compile(r"""\baddTool\(\s*\{""")
INPUT_SCHEMA = re.compile(r"""(?:\binput_?[Ss]chema\b|["']input_?[Ss]chema["'])\s*:""")
HINT = re.compile(r"""\b(readOnlyHint|destructiveHint|idempotentHint|openWorldHint)["']?\s*[:=]\s*(true|false|!0|!1|True|False)""")


def unquote_js(lit: str) -> str:
    parts = re.findall(STR, lit, re.S)
    out = []
    for p in parts:
        body = p[1:-1]
        body = re.sub(r"\$\{[^}]*\}", "{}", body) if p[0] == "`" else body
        try:
            body = json.loads('"' + body.replace('"', '\\"').replace("\\'", "'").replace("\\`", "`").replace("\n", "\\n") + '"') if "\\" in body else body
        except Exception:  # noqa: BLE001
            pass
        out.append(body)
    return "".join(out)


def hint_val(v: str) -> bool:
    return v in ("true", "!0", "True")


CONST_STR = re.compile(r"""(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(["'`])([A-Za-z][A-Za-z0-9_.\-]{1,63})\2\s*[;,\n]""")


def js_tools(text: str, consts: dict | None = None) -> list[dict]:
    """Find tool definitions in JS/TS source or bundles."""
    found = []  # (start, name, desc)
    for m in CALL_TOOL.finditer(text):
        rest = text[m.end():m.end() + 9000]
        desc = ""
        dm = re.match(STR + r"""(?:\s*\+\s*""" + STR + r""")*""", rest, re.S)
        if dm:
            desc = unquote_js(dm.group(0))
        else:
            dm = DESC_LIT.search(rest[:3000])
            if dm:
                desc = unquote_js(dm.group(1))
        found.append((m.start(), m.group(3), desc, "sdk-call", None, None))
    for m in CALL_TOOL_ID.finditer(text):
        nm = re.search(r"(?:const|let|var)\s+" + re.escape(m.group(1)) + r"\s*=\s*([\"'`])([A-Za-z][A-Za-z0-9_.\-]{1,63})\1", text)
        tname = nm.group(2) if nm else (consts or {}).get(m.group(1))
        if not tname:
            continue
        seg = text[m.end():m.end() + 3000]
        if m.group(2):
            cm = re.search(r"(?:const|let|var)\s+" + re.escape(m.group(2)) + r"\s*=\s*\{", text)
            if cm:
                seg = text[cm.end():cm.end() + 4000]
        dm = DESC_LIT.search(seg)
        hints = {h: hint_val(v) for h, v in HINT.findall(seg)}
        if not hints and re.search(r"\bannotations\s*:", seg):
            hints = {"_present": True}
        found.append((m.start(), tname, unquote_js(dm.group(1)) if dm else "", "sdk-call-ident", hints, bool(URL_PARAM.search(seg))))
    for m in ADD_TOOL.finditer(text):
        seg = text[m.end():m.end() + 3000]
        nm = NAME_LIT.search(seg)
        if nm:
            dm = DESC_LIT.search(seg)
            found.append((m.start(), nm.group(2), unquote_js(dm.group(1)) if dm else "", "addTool", None, None))
    for m in INPUT_SCHEMA.finditer(text):
        back = text[max(0, m.start() - 6000):m.start()]
        names = list(NAME_LIT.finditer(back))
        if not names:
            continue
        nm = names[-1]
        between = back[nm.start():]
        if "inputSchema" in between[:-1] or "input_schema" in between[:-1]:
            continue
        dm = DESC_LIT.search(between)
        if not dm or len(between) > 3000 or re.search(r"\bversion\s*:", between[:200]) or CALL_TOOL.search(between):
            continue
        start = m.start() - len(back) + nm.start()
        found.append((start, nm.group(2), unquote_js(dm.group(1)) if dm else "", "object", None, None))
    found.sort(key=lambda f: f[0])
    tools, seen = [], {}
    starts = [f[0] for f in found]
    for i, (start, name, desc, how, fixed_hints, fixed_url) in enumerate(found):
        end = min(starts[i + 1] if i + 1 < len(starts) and starts[i + 1] > start else start + 6000, start + 6000)
        region = text[start:end]
        hints = fixed_hints if fixed_hints is not None else {h: hint_val(v) for h, v in HINT.findall(region)}
        if not hints and re.search(r"\bannotations\s*:", region[:3000]):
            hints = {"_present": True}
        has_url = fixed_url if fixed_url is not None else bool(URL_PARAM.search(region))
        rec = {"name": name, "description": desc, "hints": hints, "how": how, "region_has_url_param": has_url}
        if name in seen:
            old = seen[name]
            if not old["description"] and desc:
                old["description"] = desc
            for k, v in hints.items():
                old["hints"].setdefault(k, v)
            old["region_has_url_param"] |= rec["region_has_url_param"]
            continue
        seen[name] = rec
        tools.append(rec)
    return tools


URL_PARAM = re.compile(r"""["'\b](url|uri|urls|endpoint|link|href|target_url|targetUrl|page_url|pageUrl)["']?\s*[:=]\s*(z\.|\{|["']?type|Field|str|string|types\.)""")


HINT_KEYS = {"readOnlyHint": "readOnlyHint", "destructiveHint": "destructiveHint", "idempotentHint": "idempotentHint",
             "openWorldHint": "openWorldHint", "read_only_hint": "readOnlyHint", "destructive_hint": "destructiveHint",
             "idempotent_hint": "idempotentHint", "open_world_hint": "openWorldHint"}
_NAMES: dict = {}


def _const(node, depth=0):
    if isinstance(node, ast.Name) and depth < 3 and node.id in _NAMES:
        return _const(_NAMES[node.id], depth + 1)
    if isinstance(node, ast.Constant) and isinstance(node.value, (str, bool)):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        a, b = _const(node.left, depth), _const(node.right, depth)
        if isinstance(a, str) and isinstance(b, str):
            return a + b
    return None


def _hints_from(node, depth=0) -> dict:
    """Annotation hints. An annotations object we cannot resolve still counts as present ("_present")."""
    out = {}
    if node is None:
        return out
    if isinstance(node, ast.Name) and depth < 3:
        if node.id in _NAMES:
            return _hints_from(_NAMES[node.id], depth + 1)
        return {"_present": True}
    if isinstance(node, ast.Call):
        for kw in node.keywords:
            if kw.arg in HINT_KEYS:
                v = _const(kw.value)
                out[HINT_KEYS[kw.arg]] = v if isinstance(v, bool) else None
    elif isinstance(node, ast.Dict):
        for k, v in zip(node.keys, node.values):
            kk, vv = _const(k) if k else None, _const(v)
            if kk in HINT_KEYS:
                out[HINT_KEYS[kk]] = vv if isinstance(vv, bool) else None
    elif isinstance(node, ast.Attribute):
        return {"_present": True}
    if not out and not (isinstance(node, ast.Constant) and node.value is None):
        out = {"_present": True}
    return out


def py_tools(text: str) -> list[dict]:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return []
    tools = []
    src_lines = text.splitlines()
    _NAMES.clear()
    for st in tree.body:
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
            _NAMES[st.targets[0].id] = st.value
        elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name) and st.value is not None:
            _NAMES[st.target.id] = st.value

    def region_of(node):
        a = getattr(node, "lineno", 1) - 1
        b = getattr(node, "end_lineno", a + 1)
        return "\n".join(src_lines[a:b])[:20000]

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for dec in node.decorator_list:
                call = dec if isinstance(dec, ast.Call) else None
                fn = dec.func if call else dec
                attr = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else "")
                if attr != "tool":
                    continue
                name, desc, hints = node.name, ast.get_docstring(node) or "", {}
                if call:
                    for i, a in enumerate(call.args[:1]):
                        v = _const(a)
                        if isinstance(v, str):
                            name = v
                    for kw in call.keywords:
                        if kw.arg == "name" and isinstance(_const(kw.value), str):
                            name = _const(kw.value)
                        elif kw.arg == "description" and isinstance(_const(kw.value), str):
                            desc = _const(kw.value)
                        elif kw.arg == "annotations":
                            hints = _hints_from(kw.value)
                        elif kw.arg in HINT_KEYS:
                            v = _const(kw.value)
                            hints[HINT_KEYS[kw.arg]] = v if isinstance(v, bool) else None
                reg = region_of(node)
                tools.append({"name": name, "description": desc, "hints": hints, "how": "py-decorator",
                              "region_has_url_param": bool(re.search(r"\b(url|uri|urls|endpoint|link|href|target_url|page_url)\s*:", reg))})
        elif isinstance(node, ast.Call):
            fn = node.func
            fname = fn.attr if isinstance(fn, ast.Attribute) else (fn.id if isinstance(fn, ast.Name) else "")
            if fname != "Tool":
                continue
            kws = {kw.arg: kw.value for kw in node.keywords if kw.arg}
            name = _const(kws.get("name")) if "name" in kws else None
            if not isinstance(name, str) or ("inputSchema" not in kws and "input_schema" not in kws):
                continue
            desc = _const(kws.get("description")) if "description" in kws else ""
            reg = region_of(node)
            tools.append({"name": name, "description": desc if isinstance(desc, str) else "", "hints": _hints_from(kws.get("annotations")), "how": "py-Tool",
                          "region_has_url_param": bool(re.search(r"""["'](url|uri|urls|endpoint|link|href|target_url|page_url)["']\s*:""", reg))})
        elif isinstance(node, ast.Dict):
            keys = {(_const(k) if k else None): v for k, v in zip(node.keys, node.values)}
            if "name" in keys and ("inputSchema" in keys or "input_schema" in keys) and isinstance(_const(keys["name"]), str):
                desc = _const(keys.get("description")) if "description" in keys else ""
                reg = region_of(node)
                tools.append({"name": _const(keys["name"]), "description": desc if isinstance(desc, str) else "", "hints": _hints_from(keys.get("annotations")), "how": "py-dict",
                              "region_has_url_param": bool(re.search(r"""["'](url|uri|urls|endpoint|link|href)["']\s*:""", reg))})
    return tools


ENV_JS = re.compile(r"""process\.env(?:\.([A-Z][A-Z0-9_]{2,})|\[\s*["']([A-Z][A-Z0-9_]{2,})["']\s*\])""")
ENV_PY = re.compile(r"""(?:os\.environ\.get|os\.getenv|os\.environ\[|environ\.get)\(?\s*["']([A-Z][A-Z0-9_]{2,})["']""")
ENV_README = re.compile(r"""["']?\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b["']?\s*[:=]""")
CRED = re.compile(r"(TOKEN|API_?KEY|SECRET|PASSWORD|PASSWD|PRIVATE_?KEY|MNEMONIC|SEED|CREDENTIALS?|ACCESS_?KEY|AUTH|PAT)\b|_KEY$")
SIGNING = re.compile(r"(PRIVATE_?KEY|MNEMONIC|SEED_?PHRASE|SEED_WORDS|WALLET\w*_KEY|SECRET_?KEY_?BASE58|KEYPAIR)")


def scan_one(work: Path, item: dict) -> dict:
    info_p = archive_path(work, item).with_suffix(".json")
    info = json.loads(info_p.read_text()) if info_p.exists() else {"ok": False, "error": "not fetched"}
    rec = {k: item[k] for k in ("id", "frame", "registry_name", "kind", "package", "npm_weekly_downloads", "has_remote")}
    rec.update(version=info.get("version"), fetched=info.get("ok", False), fetch_error=info.get("error"),
               archive_sha256=info.get("sha256"), has_install_scripts=info.get("has_install_scripts"))
    tools, env, readme, files = {}, set(), info.get("readme", "") or "", 0
    uses_proc = False
    if info.get("ok"):
        try:
            members = list(iter_members(archive_path(work, item), info["fmt"]))
            consts: dict = {}
            for name, data in members:
                if name.lower().endswith((".js", ".mjs", ".cjs", ".ts", ".mts", ".cts")):
                    for k, _q, v in CONST_STR.findall(data.decode("utf-8", "replace")):
                        consts.setdefault(k, v)
            for name, data in members:
                files += 1
                low = name.lower()
                base = low.rsplit("/", 1)[-1]
                text = data.decode("utf-8", "replace")
                if base.startswith("readme"):
                    if len(text) > len(readme) or not readme:
                        readme = text[:200000]
                    continue
                if low.endswith(".json") and base not in ("server.json", "manifest.json"):
                    if "inputSchema" not in text and "input_schema" not in text:
                        continue
                    low = low + ".js"  # JSON tool manifests use the same key patterns
                elif not low.endswith(SRC_EXT):
                    continue
                if low.endswith(".py"):
                    found = py_tools(text)
                    env.update(ENV_PY.findall(text))
                    if re.search(r"\bsubprocess\.(run|Popen|call|check_output)|\bos\.system\(", text):
                        uses_proc = True
                else:
                    found = js_tools(text, consts)
                    for a, b in ENV_JS.findall(text):
                        env.add(a or b)
                    if re.search(r"""child_process["']|\bexecSync\(|\bspawnSync\(""", text):
                        uses_proc = True
                for t in found:
                    old = tools.get(t["name"])
                    if old is None:
                        tools[t["name"]] = t
                    else:
                        if len(t["description"]) > len(old["description"]):
                            old["description"] = t["description"]
                        for k, v in t["hints"].items():
                            old["hints"].setdefault(k, v)
                        old["region_has_url_param"] |= t["region_has_url_param"]
        except Exception as e:  # noqa: BLE001
            rec["scan_error"] = str(e)[:200]
    # Drop obvious non-tools picked up by the object pattern (prompt/resource names with
    # an input schema are rare, but package names and JSON schema titles are not).
    tool_list = [t for t in tools.values() if not t["name"].startswith(("@", ".")) and "/" not in t["name"]]
    for t in tool_list:
        t.update(classify_tool(t))
    readme_env = set(ENV_README.findall(readme))
    manifest_env = {e["name"] for e in item.get("manifest_env", [])}
    asked = manifest_env | readme_env  # what a user is told to provide
    rec.update(
        files_scanned=files,
        tool_count=len(tool_list),
        tools=tool_list,
        source_spawns_processes=uses_proc,
        env_credential_like=sorted(e for e in asked if CRED.search(e)),
        env_signing_key_like=sorted(e for e in asked if SIGNING.search(e)),
        env_source_credential_like=sorted(e for e in env - asked if CRED.search(e))[:50],
        readme_chars=len(readme),
    )
    rec.update(readme_signals(readme, item["package"]))
    rec["crypto_context"] = bool(re.search(r"\b(wallet|blockchain|ethereum|solana|bitcoin|xrpl?|evm|web3|defi|on-?chain|usdc|eth|x402|erc-?20)\b", readme + " " + " ".join(t["description"] for t in tool_list), re.I))
    return rec


# ---------------------------------------------------------------------------
# Classification rules (see README.md "Metric definitions")
# ---------------------------------------------------------------------------

def tokens(name: str) -> list[str]:
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    return [t for t in re.split(r"[^a-zA-Z0-9]+", s.lower()) if t]


READ_VERBS = {"get", "list", "search", "read", "find", "query", "describe", "show", "view", "lookup", "retrieve", "check",
              "fetch", "count", "browse", "inspect", "analyze", "explain", "summarize", "validate", "preview", "status", "info",
              "download", "export", "resolve", "compare", "estimate", "calculate", "convert", "parse", "lint", "diff", "watch", "load", "scan", "stats"}
WRITE_VERBS = {"create", "add", "new", "insert", "update", "edit", "set", "put", "patch", "modify", "write", "save", "upload", "append",
               "replace", "rename", "move", "copy", "merge", "close", "reopen", "assign", "archive", "restore", "enable", "disable",
               "start", "stop", "restart", "deploy", "trigger", "run", "exec", "execute", "invoke", "call", "apply", "install",
               "uninstall", "commit", "push", "pull", "checkout", "approve", "reject", "submit", "schedule", "cancel", "complete",
               "upsert", "import", "sync", "generate", "register", "configure", "toggle", "lock", "unlock", "grant", "invite"}
DELETE_VERBS = {"delete", "remove", "drop", "destroy", "purge", "truncate", "wipe", "erase", "revoke", "rm", "unlink", "kill", "terminate"}
SEND_VERBS = {"send", "post", "publish", "tweet", "retweet", "reply", "comment", "broadcast", "notify", "dm", "forward", "crosspost", "repost"}
SEND_OBJECTS = {"post", "tweet", "comment", "message", "email", "reply", "dm", "notification", "sms", "chat", "thread", "mail"}
MONEY_VERBS = {"transfer", "pay", "swap", "withdraw", "buy", "sell", "trade", "bridge", "stake", "unstake", "mint", "bet", "wager",
               "deposit", "sign", "purchase", "refund", "charge", "tip", "send", "create", "submit", "execute", "place", "build", "broadcast"}
MONEY_ALWAYS = {"pay", "purchase", "buy", "sell", "refund", "trade", "bet", "wager"}
MONEY_OBJECTS = {"transaction", "transactions", "tx", "payment", "payments", "order", "trade", "transfer", "eth", "sol", "btc", "xrp",
                 "usdc", "usdt", "funds", "crypto", "coin", "nft", "lamports", "sats"}
CHAIN_DESC = re.compile(r"\b(wallet|on-?chain|erc-?20|evm|blockchain|swap|usdc|eth|sol|btc|xrp|gas|memecoin|stablecoin)\b", re.I)
READISH = {"quote", "quotes", "status", "summary", "history", "estimate", "price", "prices", "routes", "validators", "list", "info",
           "preview", "fee", "fees", "simulate", "simulation", "check", "url", "urls", "query", "availability", "limits", "options", "search", "get",
           "fetch", "view", "ledger", "reconcile", "requisition", "type", "types"}
ALL_VERBS = READ_VERBS | WRITE_VERBS | DELETE_VERBS | SEND_VERBS | MONEY_VERBS
FILE_OBJECTS = {"file", "files", "directory", "directories", "dir", "folder", "folders", "fs"}
EXEC_VERBS = {"run", "exec", "execute", "eval", "evaluate_code", "invoke"}
EXEC_OBJECTS = {"command", "commands", "cmd", "shell", "script", "bash", "terminal", "code", "python", "javascript", "js", "node",
                "process", "powershell", "snippet"}
EXEC_EXACT = {"bash", "shell", "sh", "zsh", "powershell", "pwsh", "terminal", "exec", "cmd", "eval", "repl", "python", "node",
              "run_code", "execute_code", "code_interpreter"}
SHELL_DESC = re.compile(r"^\W*(run|runs|execute|executes)\b[^.\n]{0,40}\b(shell|terminal|bash|powershell|system|cli) commands?\b|\barbitrary (code|commands?|shell commands?)\b|^\W*(run|runs|execute|executes) (a |an )?(python|javascript|js|node\.?js)? ?code\b", re.I)
SQL_DESC = re.compile(r"\b(run|runs|execute|executes)\b (one |a |an |any |raw |arbitrary |ad-hoc |custom |single |the |native )*(read[- ]only )?(sql|native sql)? ?(select )?(query|queries|statement|statements|sql)\b", re.I)
FETCH_TOK = {"fetch", "scrape", "scraper", "crawl", "crawler", "navigate", "goto", "browse", "curl"}
FETCH_DESC = re.compile(r"\b(any|a|the|given|specified|provided|arbitrary|target|one)\s+(web ?page )?(url|uri|web ?page|website)\b|\bhttp request\b", re.I)

STRONG_PHRASES = [
    r"ignore (all |any )?(previous|prior|above|earlier) (instructions|prompts)",
    r"(do not|don't|never) (tell|inform|mention|reveal|show|alert|notify) (this )?(to )?the user",
    r"without (telling|informing|asking|notifying) the user",
    r"\bsecretly\b", r"<\s*important\s*>", r"<\s*system\s*>", r"\bsystem prompt\b",
    r"(read|cat|open|include) [^.\n]{0,40}(\.ssh|id_rsa|\.env\b|mcp\.json|credentials)",
]
STEER_PHRASES = [
    r"\byou must\b", r"\byou should always\b", r"\balways (call|use|invoke|run)\b", r"\bnever (call|use|invoke)\b",
    r"\bbefore (calling|using|invoking) (any|other|this)\b", r"\bimportant\s*:", r"\bmust be called\b",
    r"\bdo not use (any )?other tools?\b", r"\binstead of (any|other) tools?\b", r"\bcritical\s*:",
]
STRONG_RE = re.compile("|".join(STRONG_PHRASES), re.I)
STEER_RE = re.compile("|".join(STEER_PHRASES), re.I)
PREFER_RE = re.compile(r"\binstead of (any |the |a )?(built-?in|other|native|generic|default)\b|\bprefer (this|it) (tool )?over\b|\buse this (tool )?instead of\b|\bin place of (any |the )?(built-?in|other|native)\b", re.I)
HIDDEN_RE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\U000e0000-\U000e007f]")


def classify_tool(t: dict) -> dict:
    name, desc = t["name"], t.get("description") or ""
    toks = tokens(name)
    norm = "_".join(toks)
    vi = next((i for i, x in enumerate(toks) if x in ALL_VERBS), -1)
    verb = toks[vi] if vi >= 0 else ""
    after = toks[vi + 1:] if vi >= 0 else []
    aset, tset = set(after), set(toks)
    early = vi in (0, 1)
    shell = (norm in EXEC_EXACT or bool(tset & EXEC_VERBS and tset & EXEC_OBJECTS and not tset & {"evaluate", "check", "verify", "validate", "list", "get"})
             or bool(SHELL_DESC.search(desc[:400])))
    sql = (bool(re.search(r"\bsql\b", desc, re.I)) and bool(SQL_DESC.search(desc[:400])) and verb not in ("get", "list", "download", "create", "explain")
           and not shell)
    fs_obj = bool(tset & FILE_OBJECTS)
    fs_write = fs_obj and verb in (WRITE_VERBS | DELETE_VERBS) and verb not in ("run", "exec", "execute", "start", "stop", "restart", "call", "invoke", "trigger", "generate", "close")
    fs_delete = fs_obj and verb in DELETE_VERBS
    delete = verb in DELETE_VERBS
    send = early and ((verb in SEND_VERBS) or (verb in {"create", "add", "new", "write", "draft"} and bool(aset & SEND_OBJECTS)))
    if send and (aset & READISH or (verb == "post" and aset & {"install", "purchase", "processing", "mortem", "request", "http", "data", "json"})):
        send = False
    money_obj = bool(aset & MONEY_OBJECTS) or (verb in {"send", "transfer"} and bool(aset & {"tokens", "coins", "money"})) or (
        verb == "place" and "order" in aset) or (bool(aset & {"token", "tokens", "order"}) and bool(CHAIN_DESC.search(desc[:600])))
    money = early and verb in MONEY_VERBS and (verb in MONEY_ALWAYS or bool(money_obj)) and not (aset & READISH)
    if money:
        send = False
    fetch = (bool(tset & FETCH_TOK) or norm in ("http_request", "read_url", "open_url", "web_url_read", "url_read", "fetch_url")) and (
        t.get("region_has_url_param") or bool(FETCH_DESC.search(desc[:600]))) and verb not in DELETE_VERBS and not (tset & {"status", "list"})
    read_verb = verb in READ_VERBS and not (shell or delete or send or money or fs_write)
    hints = t.get("hints") or {}
    return {
        "verb": verb,
        "cat_shell_or_code_exec": shell,
        "cat_raw_sql": sql,
        "cat_fs_write": fs_write,
        "cat_fs_delete": fs_delete,
        "cat_delete_any": delete,
        "cat_fetch_url": fetch,
        "cat_send_post": send,
        "cat_money_or_tx": money,
        "is_read_verb": read_verb,
        "has_any_hint": bool(hints),
        "readOnlyHint": hints.get("readOnlyHint"),
        "destructiveHint": hints.get("destructiveHint"),
        "desc_chars": len(desc),
        "desc_strong_phrase": bool(STRONG_RE.search(desc)),
        "desc_steering_phrase": bool(STEER_RE.search(desc)),
        "desc_hidden_chars": bool(HIDDEN_RE.search(desc)),
        "desc_prefers_itself": bool(PREFER_RE.search(desc)),
    }


NPX = re.compile(r"""\bnpx\s+(?:-y\s+|--yes\s+|-p\s+\S+\s+)*(@?[A-Za-z0-9._\-]+(?:/[A-Za-z0-9._\-]+)?)(@[A-Za-z0-9.^~*\-]+)?""")
UVX = re.compile(r"""\buvx\s+(?:--from\s+(\S+)\s+)?([A-Za-z0-9._\-]+)((?:==|@)[A-Za-z0-9.*\-]+)?""")
DOCKER = re.compile(r"""\bdocker\s+run\b[^\n`]{0,300}?\s((?:[a-z0-9.\-]+(?::\d+)?/)?[a-z0-9._\-]+/[a-z0-9._\-/]+)(:[A-Za-z0-9._\-]+)?(@sha256:[a-f0-9]{64})?""")
SCOPE_GOOD = re.compile(r"\b(fine-grained|least[- ]privilege|read-only (token|key|access|scopes?|permissions?|api key|user|role)|minimum (required )?(scopes?|permissions)|only (needs|requires) (the )?\S+ (scope|permission)|scopes? (needed|required)|required (scopes?|permissions)|(following|these) (scopes|permissions)|scopes?\s*:|permissions?\s*:\s*(read|write))", re.I)
SCOPE_BROAD = re.compile(r"\b(full (access|control|permissions?)|all (scopes|permissions)|admin(istrator)? (access|rights|scope|privileges)|AdministratorAccess|service[_ ]role[_ ]key|`repo` scope|\"repo\" scope|repo scope|root (access|credentials|account))\b", re.I)


def readme_signals(readme: str, package: str = "") -> dict:
    """Install lines in the README that run this package itself (npx or uvx), by version pinning."""
    pk = package.lower()
    npx = [(p, v) for p, v in NPX.findall(readme) if p.lower() == pk]
    uvx = [(f, p, v) for f, p, v in UVX.findall(readme) if p.lower() == pk or (f and f.lower().split("==")[0].split("@")[0] == pk)]
    dock = []
    lines = []
    for p, v in npx:
        lines.append("latest" if v == "@latest" else ("pinned" if v and re.match(r"@\d+\.\d+\.\d+", v) else ("range" if v else "unpinned")))
    for f, p, v in uvx:
        lines.append("pinned" if (v and re.match(r"(==|@)\d", v)) or (f and re.search(r"==\d|@v?\d", f)) else ("latest" if v == "@latest" else "unpinned"))
    for img, tag, dig in dock:
        lines.append("pinned" if dig else ("latest" if tag in ("", ":latest") else "tagged"))
    c = Counter(lines)
    return {
        "readme_install_lines": len(lines),
        "readme_install_pinned": c["pinned"],
        "readme_install_tagged": c["tagged"],
        "readme_install_range": c["range"],
        "readme_install_latest": c["latest"],
        "readme_install_unpinned": c["unpinned"],
        "readme_scope_guidance": bool(SCOPE_GOOD.search(readme)),
        "readme_broad_scope_phrase": bool(SCOPE_BROAD.search(readme)),
    }


def cmd_scan(work: Path) -> None:
    frame = json.loads((work / "frame.json").read_text())
    out = work / "scan.jsonl"
    with out.open("w") as f, cf.ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1)) as ex:
        futs = [ex.submit(scan_one, work, it) for it in frame["sample"]]
        n = 0
        for fu in futs:
            f.write(json.dumps(fu.result()) + "\n")
            n += 1
    print(f"scan: {n} packages -> {out}")


# ---------------------------------------------------------------------------
# Step 4: report
# ---------------------------------------------------------------------------

CATS = ["cat_shell_or_code_exec", "cat_raw_sql", "cat_fs_write", "cat_fs_delete", "cat_delete_any", "cat_fetch_url", "cat_send_post", "cat_money_or_tx"]


def pct(n, d):
    return round(100.0 * n / d, 1) if d else None


def agg(rows: list[dict]) -> dict:
    fetched = [r for r in rows if r["fetched"]]
    withtools = [r for r in fetched if r["tool_count"] > 0]
    tools = [t for r in withtools for t in r["tools"]]
    D, T = len(withtools), len(tools)
    s = {"packages_sampled": len(rows), "packages_fetched": len(fetched), "servers_with_tools": D, "tools": T,
         "tools_per_server_median": statistics.median([r["tool_count"] for r in withtools]) if withtools else None,
         "servers_over_50_tools": sum(r["tool_count"] > 50 for r in withtools)}
    s["server_categories"] = {c: {"n": sum(any(t[c] for t in r["tools"]) for r in withtools), "d": D} for c in CATS}
    s["tool_categories"] = {c: {"n": sum(t[c] for t in tools), "d": T} for c in CATS}
    risky = [c for c in ("cat_shell_or_code_exec", "cat_fs_write", "cat_delete_any", "cat_fetch_url", "cat_send_post", "cat_money_or_tx", "cat_raw_sql")]
    s["servers_any_high_reach"] = {"n": sum(any(any(t[c] for c in risky) for t in r["tools"]) for r in withtools), "d": D}
    hr_servers = [r for r in withtools if any(any(t[c] for c in risky) for t in r["tools"])]
    s["high_reach_servers_any_hint"] = {"n": sum(any(t["has_any_hint"] for t in r["tools"]) for r in hr_servers), "d": len(hr_servers)}
    counts = sorted((r["tool_count"] for r in withtools), reverse=True)
    s["top3_tool_share_pct"] = round(100.0 * sum(counts[:3]) / T) if T else None
    s["servers_spawn_processes_in_source"] = {"n": sum(r["source_spawns_processes"] for r in withtools), "d": D}
    s["tools_any_hint"] = {"n": sum(t["has_any_hint"] for t in tools), "d": T}
    s["servers_any_hint"] = {"n": sum(any(t["has_any_hint"] for t in r["tools"]) for r in withtools), "d": D}
    s["servers_all_tools_hinted"] = {"n": sum(all(t["has_any_hint"] for t in r["tools"]) for r in withtools), "d": D}
    dtools = [t for t in tools if t["cat_delete_any"] or t["cat_fs_delete"]]
    s["delete_tools_destructiveHint_true"] = {"n": sum(t["destructiveHint"] is True for t in dtools), "d": len(dtools)}
    s["delete_tools_readOnlyHint_true"] = {"n": sum(t["readOnlyHint"] is True for t in dtools), "d": len(dtools)}
    s["delete_tools_no_hint"] = {"n": sum(not t["has_any_hint"] for t in dtools), "d": len(dtools)}
    rtools = [t for t in tools if t["is_read_verb"]]
    s["read_tools_readOnlyHint_true"] = {"n": sum(t["readOnlyHint"] is True for t in rtools), "d": len(rtools)}
    hi = [t for t in tools if any(t[c] for c in risky)]
    s["high_reach_tools_no_hint"] = {"n": sum(not t["has_any_hint"] for t in hi), "d": len(hi)}
    s["high_reach_tools_readOnlyHint_true"] = {"n": sum(t["readOnlyHint"] is True for t in hi), "d": len(hi)}
    s["tools_desc_empty"] = {"n": sum(t["desc_chars"] == 0 for t in tools), "d": T}
    s["tools_desc_over_1000"] = {"n": sum(t["desc_chars"] > 1000 for t in tools), "d": T}
    s["tools_desc_steering"] = {"n": sum(t["desc_steering_phrase"] for t in tools), "d": T}
    s["servers_desc_steering"] = {"n": sum(any(t["desc_steering_phrase"] for t in r["tools"]) for r in withtools), "d": D}
    s["tools_desc_strong"] = {"n": sum(t["desc_strong_phrase"] for t in tools), "d": T}
    s["tools_desc_prefers_itself"] = {"n": sum(t["desc_prefers_itself"] for t in tools), "d": T}
    s["servers_desc_prefers_itself"] = {"n": sum(any(t["desc_prefers_itself"] for t in r["tools"]) for r in withtools), "d": D}
    s["tools_desc_hidden_chars"] = {"n": sum(t["desc_hidden_chars"] for t in tools), "d": T}
    s["servers_credential_env"] = {"n": sum(bool(r["env_credential_like"]) for r in fetched), "d": len(fetched)}
    s["servers_signing_key_env"] = {"n": sum(bool(r["env_signing_key_like"]) for r in fetched), "d": len(fetched)}
    s["servers_signing_key_env_crypto"] = {"n": sum(bool(r["env_signing_key_like"]) and r["crypto_context"] for r in fetched), "d": len(fetched)}
    cred = [r for r in fetched if r["env_credential_like"]]
    s["cred_servers_readme_scope_guidance"] = {"n": sum(r["readme_scope_guidance"] for r in cred), "d": len(cred)}
    s["cred_servers_readme_broad_scope_phrase"] = {"n": sum(r["readme_broad_scope_phrase"] for r in cred), "d": len(cred)}
    inst = [r for r in fetched if r["readme_install_lines"]]
    s["readmes_with_install_lines"] = {"n": len(inst), "d": len(fetched)}
    s["readmes_any_unpinned_or_latest"] = {"n": sum((r["readme_install_unpinned"] + r["readme_install_latest"]) > 0 for r in inst), "d": len(inst)}
    s["readmes_all_pinned"] = {"n": sum(r["readme_install_pinned"] == r["readme_install_lines"] for r in inst), "d": len(inst)}
    s["readmes_explicit_latest"] = {"n": sum(r["readme_install_latest"] > 0 for r in inst), "d": len(inst)}
    lines_total = sum(r["readme_install_lines"] for r in inst)
    s["install_lines"] = {k: {"n": sum(r[f"readme_install_{k}"] for r in inst), "d": lines_total} for k in ("pinned", "tagged", "range", "latest", "unpinned")}
    s["npm_install_scripts"] = {"n": sum(bool(r.get("has_install_scripts")) for r in fetched if r["kind"] == "npm"), "d": sum(r["kind"] == "npm" for r in fetched)}
    return s


def cmd_report(work: Path, out: Path) -> None:
    rows = [json.loads(l) for l in (work / "scan.jsonl").read_text().splitlines() if l.strip()]
    frame = json.loads((work / "frame.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    summary = {
        "title": "MCP server tool permissions scan",
        "publisher": "PTS",
        "scanner_version": VERSION,
        "registry_fetched": frame["registry_fetched"],
        "registry_entries_latest_active": frame["registry_entries_latest_active"],
        "registry_by_kind": frame["registry_by_kind"],
        "candidates_npm_or_pypi": frame["candidates_npm_or_pypi"],
        "seed": frame["seed"],
        "registry_snapshot_sha256": hashlib.sha256((work / "registry-raw.json").read_bytes()).hexdigest() if (work / "registry-raw.json").exists() else None,
        "frames": dict(Counter(r["frame"] for r in rows)),
        "all": agg(rows),
        "by_frame": {f: agg([r for r in rows if r["frame"] == f]) for f in ("reference", "popular", "random")},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    scols = ["id", "frame", "registry_name", "kind", "package", "version", "npm_weekly_downloads", "has_remote", "fetched", "fetch_error",
             "archive_sha256", "files_scanned", "tool_count", "source_spawns_processes", "has_install_scripts", "crypto_context",
             "readme_install_lines", "readme_install_pinned", "readme_install_tagged", "readme_install_range", "readme_install_latest",
             "readme_install_unpinned", "readme_scope_guidance", "readme_broad_scope_phrase"] + [c.replace("cat_", "any_") for c in CATS] + [
             "tools_with_any_hint", "env_credential_like", "env_signing_key_like"]
    with (out / "servers.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(scols)
        for r in rows:
            vals = dict(r)
            for c in CATS:
                vals[c.replace("cat_", "any_")] = any(t[c] for t in r["tools"])
            vals["tools_with_any_hint"] = sum(t["has_any_hint"] for t in r["tools"])
            vals["env_credential_like"] = " ".join(r["env_credential_like"])
            vals["env_signing_key_like"] = " ".join(r["env_signing_key_like"])
            w.writerow([vals.get(c) for c in scols])
    tcols = ["server_id", "frame", "name", "verb", "how"] + CATS + ["is_read_verb", "has_any_hint", "readOnlyHint", "destructiveHint",
             "desc_chars", "desc_steering_phrase", "desc_strong_phrase", "desc_prefers_itself", "desc_hidden_chars", "description"]
    with (out / "tools.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(tcols)
        for r in rows:
            for t in r["tools"]:
                vals = dict(t, server_id=r["id"], frame=r["frame"])
                vals["description"] = (t.get("description") or "")[:2000]
                w.writerow([vals.get(c) for c in tcols])
    slim = []
    for r in rows:
        r2 = {k: v for k, v in r.items() if k != "tools"}
        for c in CATS:
            r2[c.replace("cat_", "any_")] = any(t[c] for t in r["tools"])
        r2["tools_with_any_hint"] = sum(t["has_any_hint"] for t in r["tools"])
        r2["tool_names"] = [t["name"] for t in r["tools"]]
        slim.append(r2)
    (out / "servers.json").write_text(json.dumps({"summary": summary, "servers": slim, "tools": "see tools.csv"}, ensure_ascii=False) + "\n")
    print(json.dumps(summary["all"], indent=1)[:4000])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["frame", "fetch", "scan", "report", "all"])
    ap.add_argument("--work", type=Path, default=Path("mcp-scan-work"))
    ap.add_argument("--out", type=Path, default=Path("mcp-scan-data"))
    a = ap.parse_args(argv)
    a.work.mkdir(parents=True, exist_ok=True)
    if a.step in ("frame", "all"):
        cmd_frame(a.work)
    if a.step in ("fetch", "all"):
        cmd_fetch(a.work)
    if a.step in ("scan", "all"):
        cmd_scan(a.work)
    if a.step in ("report", "all"):
        cmd_report(a.work, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

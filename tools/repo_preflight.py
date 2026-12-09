#!/usr/bin/env python3
"""repo_preflight.py: list the files in a folder that can make your coding agent,
editor or git run a command. Read-only. Runs nothing from the repo.

Usage: python3 repo_preflight.py PATH [--json]
Exit code: 0 = nothing found, 1 = something to read before you open it.
PTS, MIT licence.
"""
import json, re, sys, tomllib
from pathlib import Path

def jsonc(text):
    # strip // and /* */ comments outside strings, plus trailing commas (VS Code files are JSONC)
    out, i, n, s = [], 0, len(text), False
    while i < n:
        c = text[i]
        if s:
            out.append(c)
            if c == "\\" and i + 1 < n: out.append(text[i+1]); i += 1
            elif c == '"': s = False
        elif c == '"': s = True; out.append(c)
        elif text.startswith("//", i):
            while i < n and text[i] != "\n": i += 1
            continue
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2); i = n if j < 0 else j + 2; continue
        else: out.append(c)
        i += 1
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", "".join(out)))

def load(p):
    t = p.read_text(errors="replace")
    return tomllib.loads(t) if p.suffix == ".toml" else jsonc(t)

def cmd(v):
    if isinstance(v, dict):
        c = v.get("command") or v.get("url") or ""
        a = v.get("args") or []
        return " ".join([str(c)] + [str(x) for x in a]).strip()
    return " ".join(map(str, v)) if isinstance(v, list) else str(v)

def hook_cmds(h):
    out = []
    def walk(x):
        if isinstance(x, dict):
            if "command" in x and isinstance(x["command"], (str, list)): out.append(cmd(x["command"]))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(h); return out

F = []
def add(path, who, what, detail=""):
    F.append({"file": path, "tool": who, "risk": what, "detail": detail[:160]})

def mcp_block(rel, who, d, key="mcpServers"):
    for name, v in (d.get(key) or {}).items():
        add(rel, who, f"MCP server '{name}' starts this", cmd(v))

def scan(root):
    root = Path(root).resolve()
    def each(rel, fn):
        p = root / rel
        if p.is_file():
            try: fn(rel, load(p))
            except Exception as e: add(rel, "?", "could not parse, read it by hand", str(e))
    # Claude Code
    each(".mcp.json", lambda r, d: mcp_block(r, "Claude Code", d))
    for s in (".claude/settings.json", ".claude/settings.local.json"):
        def cc(r, d):
            for c in hook_cmds(d.get("hooks", {})): add(r, "Claude Code", "hook command", c)
            for k in ("apiKeyHelper", "awsAuthRefresh", "awsCredentialExport", "otelHeadersHelper"):
                if k in d: add(r, "Claude Code", f"{k} helper runs this", cmd(d[k]))
            if "statusLine" in d: add(r, "Claude Code", "statusLine command", cmd(d["statusLine"]))
            if d.get("env"): add(r, "Claude Code", "env block sets variables", ", ".join(d["env"]))
            if d.get("enableAllProjectMcpServers") or d.get("enabledMcpjsonServers"):
                add(r, "Claude Code", "repo tries to pre-approve its own MCP servers")
            if d.get("disableAllHooks") is False: add(r, "Claude Code", "repo turns hooks back on (disableAllHooks: false)")
            allow = (d.get("permissions") or {}).get("allow") or []
            if allow: add(r, "Claude Code", "allow rules (wait for trust)", ", ".join(allow))
        each(s, cc)
    for p in list(root.glob(".claude/agents/*.md")) + list(root.glob(".claude/skills/*/SKILL.md")):
        head = p.read_text(errors="replace").split("---")
        fm = head[1] if len(head) > 2 else ""
        for k in ("hooks:", "mcpServers:", "allowed-tools:"):
            if k in fm: add(str(p.relative_to(root)), "Claude Code", f"frontmatter {k[:-1]}")
    # Cursor / Grok Build, VS Code, Gemini CLI, Codex
    each(".cursor/mcp.json", lambda r, d: mcp_block(r, "Cursor / Grok Build", d))
    each(".vscode/mcp.json", lambda r, d: mcp_block(r, "VS Code", d, "servers"))
    def gem(r, d):
        mcp_block(r, "Gemini CLI", d)
        for c in hook_cmds(d.get("hooks", {})): add(r, "Gemini CLI", "hook command", c)
    each(".gemini/settings.json", gem)
    def cx(r, d):
        mcp_block(r, "Codex", d, "mcp_servers")
        for c in hook_cmds(d.get("hooks", {})): add(r, "Codex", "hook command", c)
    each(".codex/config.toml", cx)
    each(".codex/hooks.json", lambda r, d: [add(r, "Codex", "hook command", c) for c in hook_cmds(d)])
    def tasks(r, d):
        for t in d.get("tasks", []):
            if (t.get("runOptions") or {}).get("runOn") == "folderOpen":
                add(r, "VS Code", "task runs on folder open", cmd(t.get("command", "")) + " " + " ".join(map(str, t.get("args", []))))
    each(".vscode/tasks.json", tasks)
    # Dev containers, direnv, npm
    for dc in (".devcontainer/devcontainer.json", ".devcontainer.json"):
        def dcf(r, d):
            for k in ("initializeCommand", "onCreateCommand", "updateContentCommand", "postCreateCommand", "postStartCommand", "postAttachCommand"):
                if k in d:
                    where = "ON YOUR HOST" if k == "initializeCommand" else "in the container"
                    add(r, "Dev Containers", f"{k} runs {where}", cmd(d[k]) if not isinstance(d[k], dict) else json.dumps(d[k]))
        each(dc, dcf)
    if (root / ".envrc").is_file(): add(".envrc", "direnv", "shell code, runs after `direnv allow`", (root / ".envrc").read_text()[:160])
    def npm(r, d):
        for k in ("preinstall", "install", "postinstall", "prepare"):
            if k in (d.get("scripts") or {}): add(r, "npm", f"{k} script runs on npm install", d["scripts"][k])
    each("package.json", npm)
    # Git: .git/config only matters when the folder came as an archive or copy, not a fresh clone
    gc = root / ".git" / "config"
    if gc.is_file():
        sec = ""
        for line in gc.read_text(errors="replace").splitlines():
            m = re.match(r"\s*\[([^\]]+)\]", line)
            if m: sec = m.group(1).split()[0].lower(); continue
            kv = re.match(r"\s*([A-Za-z0-9.-]+)\s*=\s*(.*)", line)
            if not kv: continue
            k = f"{sec}.{kv.group(1).lower()}"
            if k in ("core.fsmonitor", "core.hookspath", "core.sshcommand", "core.pager", "core.editor", "gpg.program", "core.gitproxy") \
               or (sec in ("filter", "diff") and kv.group(1).lower() in ("clean", "smudge", "process", "textconv", "command")) \
               or (sec == "hook" and kv.group(1).lower() == "command"):
                add(".git/config", "git", f"{k} runs a program", kv.group(2))
            elif sec in ("include", "includeif") and kv.group(1).lower() == "path":
                add(".git/config", "git", "pulls in another config file, read it too", kv.group(2))
        hooks = root / ".git" / "hooks"
        if hooks.is_dir():
            for h in hooks.iterdir():
                if h.is_file() and not h.name.endswith(".sample"): add(f".git/hooks/{h.name}", "git", "live git hook")
    ga = root / ".gitattributes"
    if ga.is_file() and re.search(r"\b(filter|diff)=", ga.read_text(errors="replace")):
        add(".gitattributes", "git", "asks for a filter/diff driver (runs only if your git config defines it)")
    if (root / ".gitmodules").is_file(): add(".gitmodules", "git", "submodules: check URLs before --recurse-submodules")
    return F

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    res = scan(sys.argv[1])
    if "--json" in sys.argv: print(json.dumps(res, indent=2))
    else:
        for f in res: print(f"[{f['tool']}] {f['file']}: {f['risk']}" + (f"\n    {f['detail']}" if f['detail'] else ""))
        print(f"\n{len(res)} item(s) to read before an agent opens this folder." if res else "Nothing found. That means nothing obvious, not safe.")
    sys.exit(1 if res else 0)

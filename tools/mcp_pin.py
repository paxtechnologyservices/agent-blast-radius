#!/usr/bin/env python3
"""Pin and diff the tool definitions an MCP stdio server advertises.

  python3 mcp_pin.py pin   mcp-tools.lock.json -- npx -y some-mcp-server
  python3 mcp_pin.py check mcp-tools.lock.json -- npx -y some-mcp-server
"""
import json, subprocess, sys

def rpc_session(cmd):
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True)
    def send(msg):
        p.stdin.write(json.dumps(msg) + "\n"); p.stdin.flush()
    def call(i, method, params=None):
        send({"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}})
        while True:
            line = p.stdout.readline()
            if not line:
                sys.exit("server closed the pipe")
            msg = json.loads(line)
            if msg.get("id") == i:
                if "error" in msg:
                    sys.exit(f"{method} failed: {msg['error']}")
                return msg["result"]
    call(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "mcp-pin", "version": "0.1"}})
    send({"jsonrpc": "2.0", "method": "notifications/initialized"})
    tools, cursor, i = [], None, 2
    while True:
        res = call(i, "tools/list", {"cursor": cursor} if cursor else {})
        tools += res["tools"]; i += 1
        cursor = res.get("nextCursor")
        if not cursor:
            break
    p.terminate()
    return {t["name"]: t for t in tools}

def main():
    mode, lock = sys.argv[1], sys.argv[2]
    cmd = sys.argv[sys.argv.index("--") + 1:]
    now = rpc_session(cmd)
    if mode == "pin":
        json.dump(now, open(lock, "w"), indent=2, sort_keys=True)
        print(f"pinned {len(now)} tools to {lock}")
        return
    old = json.load(open(lock))
    bad = False
    for name in sorted(set(old) | set(now)):
        if name not in now:
            print(f"REMOVED  {name}"); bad = True
        elif name not in old:
            print(f"NEW      {name}"); bad = True
        elif old[name] != now[name]:
            keys = [k for k in set(old[name]) | set(now[name]) if old[name].get(k) != now[name].get(k)]
            print(f"CHANGED  {name}: {', '.join(sorted(keys))}"); bad = True
    print("tool list matches the pin" if not bad else "review the changes above before you approve")
    sys.exit(1 if bad else 0)

main()

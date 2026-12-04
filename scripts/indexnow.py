#!/usr/bin/env python3
"""Submit published site URLs to IndexNow (Bing, Yandex and other participants)."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "agents.paxtechnologyservices.com"
BASE = f"https://{HOST}"
KEY_FILE = ROOT / "site" / "indexnow.key"
ENDPOINT = "https://api.indexnow.org/indexnow"
BING_SITEMAP_PING = "https://www.bing.com/indexnow"  # IndexNow is the current path; also try the sitemap ping below.
SITEMAP_PING = "https://www.bing.com/ping?sitemap="


def urls() -> list[str]:
    return [
        f"{BASE}/",
        f"{BASE}/guides/",
        f"{BASE}/articles/what-can-your-coding-agent-read.html",
        f"{BASE}/articles/stop-ai-agent-reading-env-secrets.html",
        f"{BASE}/articles/ai-coding-agent-permissions-audit.html",
        f"{BASE}/articles/mcp-server-security-checklist.html",
        f"{BASE}/sitemap.xml",
    ]


def post(url: str, data: bytes | None = None, content_type: str | None = None) -> tuple[int, str]:
    headers = {"User-Agent": "PTS-IndexNow/1.0"}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8", "replace")[:500]
            return resp.status, body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        return e.code, body


def main() -> int:
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not (8 <= len(key) <= 128):
        print("bad IndexNow key", file=sys.stderr)
        return 1
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{BASE}/{key}.txt",
        "urlList": urls(),
    }
    raw = json.dumps(payload).encode("utf-8")
    status, body = post(ENDPOINT, raw, "application/json; charset=utf-8")
    print(f"IndexNow POST {ENDPOINT} -> {status}")
    if body:
        print(body)
    # Optional sitemap ping (legacy; some engines still accept it)
    ping = SITEMAP_PING + f"{BASE}/sitemap.xml"
    pstatus, pbody = post(ping)
    print(f"Bing sitemap ping -> {pstatus}")
    if pbody:
        print(pbody[:300])
    # 200 or 202 are success for IndexNow
    if status not in (200, 202):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

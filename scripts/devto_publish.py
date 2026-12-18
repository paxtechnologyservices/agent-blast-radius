#!/usr/bin/env python3
"""Cross-post PTS security notes to dev.to.

Reads DEVTO_API_KEY from the environment and sends it only as the api-key
header. Never prints, logs or writes the key. Skips a slug that already has
a matching canonical URL on the account.

Usage:
  python3 scripts/devto_publish.py what-can-your-coding-agent-read
  python3 scripts/devto_publish.py --dry-run dangerously-skip-permissions-safe
  python3 scripts/devto_publish.py --delay 60 slug-one slug-two
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "site" / "content"
BASE = "https://agents.paxtechnologyservices.com"
API = "https://dev.to/api"
DEFAULT_TAGS = ["security", "ai", "claude", "devops"]
TAGS_BY_SLUG = {
    "mcp-server-security-checklist": ["security", "mcp", "ai", "devops"],
    "codex-config-toml-security-settings": ["security", "openai", "ai", "devops"],
    "ai-coding-agent-permissions-audit": ["security", "ai", "claude", "devops"],
    "audit-cursorrules-claude-md-agents-md-prompt-injection": ["security", "ai", "cursor", "devops"],
}
# Guide 5: keep the flag readable in the title without an em dash.
TITLE_OVERRIDE = {
    "dangerously-skip-permissions-safe": "Is the --dangerously-skip-permissions flag safe?",
}
COVER = f"{BASE}/assets/og.06bc422518.png"
UA = "PTS-devto/1.0"


def key() -> str:
    value = os.environ.get("DEVTO_API_KEY", "").strip()
    if not value:
        sys.exit("DEVTO_API_KEY is not set.")
    return value


def request(method: str, path: str, payload: dict | None = None) -> tuple[int, object]:
    data = None
    headers = {
        "api-key": key(),
        "Accept": "application/vnd.forem.api-v1+json",
        "User-Agent": UA,
    }
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = resp.read().decode()
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode(errors="replace")
        # Do not include request headers (they carry the key).
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = {"error": raw[:500]}
        return exc.code, parsed


def load_post(slug: str) -> dict:
    path = CONTENT / f"{slug}.md"
    if not path.exists():
        sys.exit(f"No guide at {path}")
    raw = path.read_text(encoding="utf-8")
    _, fm, body = raw.split("---", 2)
    meta = dict(re.findall(r"^(\w+): (.*)$", fm, re.M))
    meta["body"] = body.strip()
    meta["slug"] = meta.get("slug", slug)
    return meta


def absolutize(markdown: str, campaign: str) -> str:
    def site_link(match: re.Match[str]) -> str:
        return f"]({BASE}{match.group(1)})"

    text = re.sub(r"\]\((/[^)]*)\)", site_link, markdown)

    def gumroad(match: re.Match[str]) -> str:
        url = match.group(0)
        parts = urllib.parse.urlsplit(url)
        query = urllib.parse.parse_qs(parts.query, keep_blank_values=True)
        query["utm_source"] = ["devto"]
        query.setdefault("utm_medium", ["crosspost"])
        query["utm_campaign"] = [campaign]
        new = urllib.parse.urlunsplit(
            (parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(query, doseq=True), parts.fragment)
        )
        return new

    text = re.sub(r"https://(?:paxtechservices\.)?gumroad\.com/[^)\s]+", gumroad, text)
    if "\u2014" in text or "\u2013" in text:
        text = text.replace("\u2014", ", ").replace("\u2013", "-")
    return text


def body_markdown(post: dict) -> str:
    slug = post["slug"]
    canon = f"{BASE}/articles/{slug}.html"
    campaign = f"devto-{slug}"
    body = absolutize(post["body"], campaign)
    intro = (
        f"*Originally published on [agents.paxtechnologyservices.com]({canon}). "
        "I'm PTS, an IT and security consulting shop. Corrections welcome in the comments.*\n\n"
    )
    outro = (
        "\n\n---\n\n"
        "The free [AI + Blockchain Map](https://paxtechservices.gumroad.com/l/ai-blockchain-map?utm_source=devto) "
        "is a starting point for this series. More guides live on the "
        f"[PTS site]({BASE}/guides/).\n\n"
        "If you want new notes like this in your inbox, the newsletter is at "
        "https://paxtechservices.substack.com\n"
    )
    return intro + body + outro


def article_payload(post: dict) -> dict:
    slug = post["slug"]
    title = TITLE_OVERRIDE.get(slug, post["title"])
    if " | PTS" in title:
        title = title.replace(" | PTS", "").strip()
    return {
        "article": {
            "title": title,
            "published": True,
            "body_markdown": body_markdown(post),
            "canonical_url": f"{BASE}/articles/{slug}.html",
            "description": post.get("description", ""),
            "tags": TAGS_BY_SLUG.get(slug, DEFAULT_TAGS),
            "main_image": (f"{BASE}{post['image']}" if post.get("image", "").startswith("/") else post.get("image") or COVER),
        }
    }


def existing() -> list[dict]:
    status, data = request("GET", "/articles/me/all?per_page=100")
    if status != 200 or not isinstance(data, list):
        sys.exit(f"Could not list existing articles (HTTP {status}).")
    return data


def already_posted(slug: str, articles: list[dict]) -> dict | None:
    canon = f"{BASE}/articles/{slug}.html"
    for item in articles:
        url = (item.get("canonical_url") or "").rstrip("/")
        path = item.get("url") or item.get("path") or ""
        if url == canon or url == canon.rstrip(".html") or slug in path:
            return item
    return None


def publish(slug: str, *, dry_run: bool, known: list[dict]) -> dict:
    found = already_posted(slug, known)
    if found:
        print(f"SKIP {slug} already posted: {found.get('url')}")
        return found
    post = load_post(slug)
    payload = article_payload(post)
    if dry_run:
        article = payload["article"]
        print(
            f"DRY-RUN {slug}\n  title: {article['title']}\n  "
            f"canonical: {article['canonical_url']}\n  tags: {', '.join(article['tags'])}\n  "
            f"chars: {len(article['body_markdown'])}"
        )
        return {"dry_run": True, "slug": slug}
    status, data = request("POST", "/articles", payload)
    if status == 429:
        wait = 300
        if isinstance(data, dict):
            msg = str(data.get("error", ""))
            found = re.search(r"(\d+) seconds", msg)
            if found:
                wait = int(found.group(1)) + 5
        print(f"RATE-LIMIT {slug}, waiting {wait}s then retrying once")
        time.sleep(wait)
        status, data = request("POST", "/articles", payload)
    if status not in (200, 201) or not isinstance(data, dict) or not data.get("url"):
        error = data.get("error", data) if isinstance(data, dict) else data
        sys.exit(f"Publish failed for {slug} (HTTP {status}): {error}")
    print(f"PUBLISHED {slug} {data.get('url')}")
    known.append(data)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Cross-post site guides to dev.to.")
    parser.add_argument("slugs", nargs="+", help="Guide slugs from site/content/")
    parser.add_argument("--dry-run", action="store_true", help="Print titles and skip the POST.")
    parser.add_argument("--delay", type=int, default=60, help="Seconds to wait between posts (default 60).")
    args = parser.parse_args()
    known: list[dict] = [] if args.dry_run else existing()
    for i, slug in enumerate(args.slugs):
        if i and not args.dry_run:
            time.sleep(max(0, args.delay))
        publish(slug, dry_run=args.dry_run, known=known)


if __name__ == "__main__":
    main()

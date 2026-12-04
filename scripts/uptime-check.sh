#!/usr/bin/env bash
# Curl the live PTS security notes URLs. Suitable for a daily routine.
# Usage: LIVE=https://agents.paxtechnologyservices.com ./scripts/uptime-check.sh
set -euo pipefail
LIVE="${LIVE:-https://agents.paxtechnologyservices.com}"
LIVE="${LIVE%/}"
fail=0
check() {
  local path="$1"
  local expect="${2:-}"
  local url="$LIVE$path"
  local tmp code
  tmp="$(mktemp)"
  code="$(curl -sS -o "$tmp" -w "%{http_code}" -A "PTS-uptime-check/1.0" --max-time 20 "$url" || true)"
  if [[ "$code" != "200" ]]; then
    echo "FAIL $code $url"
    fail=1
  elif [[ -n "$expect" ]] && ! grep -q "$expect" "$tmp"; then
    echo "FAIL 200 but missing '$expect' $url"
    fail=1
  else
    echo "OK   $code $url"
  fi
  rm -f "$tmp"
}
check "/" "See what your coding agent can reach"
check "/guides/" "Guides"
check "/articles/what-can-your-coding-agent-read.html" "15-minute inventory"
check "/articles/stop-ai-agent-reading-env-secrets.html" "deny rules"
check "/articles/ai-coding-agent-permissions-audit.html" "10-minute"
check "/404.html" "That page is not here"
check "/sitemap.xml" "urlset"
check "/robots.txt" "Sitemap"
check "/humans.txt" "PTS"
check "/site.webmanifest" "theme_color"
check "/favicon.svg" "<svg"
check "/2cd63fd32c5005a6eb2dcda4f05cb0c9.txt" "2cd63fd32c5005a6eb2dcda4f05cb0c9"
check "/feed.xml" "feed"
check "/.well-known/security.txt" "Contact:"
if [[ "$fail" -ne 0 ]]; then
  echo "uptime-check: failures"
  exit 1
fi
echo "uptime-check: all good"

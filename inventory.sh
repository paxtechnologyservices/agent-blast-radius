#!/usr/bin/env bash
# PTS agent blast radius inventory. Prints names and identities only, never secret values.
# Run it in the same terminal and folder where you start your coding agent.
echo "== Who is the agent? =="; whoami; pwd
echo; echo "== Env variable NAMES that look like secrets =="
env | cut -d= -f1 | grep -iE 'key|token|secret|pass|auth|database_url|dsn' || echo "(none)"
echo; echo "== Logged-in accounts (skips tools you do not have) =="
command -v aws >/dev/null && aws sts get-caller-identity 2>&1 | head -5
command -v gcloud >/dev/null && gcloud auth list 2>&1 | head -5
command -v az >/dev/null && az account show --query user 2>&1 | head -5
command -v gh >/dev/null && gh auth status 2>&1 | head -5
command -v kubectl >/dev/null && kubectl config current-context 2>&1 | head -2
echo; echo "== Key files present =="
ls -a ~/.ssh ~/.aws ~/.kube ~/.config/gcloud 2>/dev/null
ls -a | grep -E '^\.env' || true
echo; echo "== Variable NAMES in .env (values are not printed) =="
[ -f .env ] && grep -oE '^[A-Za-z_][A-Za-z0-9_]*' .env || echo "(no .env here)"
echo; echo "== MCP config files =="
for f in .mcp.json .cursor/mcp.json ~/.cursor/mcp.json ~/.codex/config.toml; do [ -f "$f" ] && echo "found: $f (open it and check each server's token scope)"; done
echo; echo "Next: write down each account and role above, then see README.md."

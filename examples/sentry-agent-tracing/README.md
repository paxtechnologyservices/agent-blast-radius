# Repo Security and Blast-Radius Triage Agent, traced with Sentry

A small tool-calling agent that inspects a cloned repository before you open it in a coding agent. It lists the files that can configure or launch things on your machine (Claude Code settings and hooks, `.mcp.json`, VS Code tasks, npm scripts), checks them, and writes a short triage report.

It ships in two modes so you can see an agent bug and its fix in Sentry Agent Tracing:

- `before`: `list_agent_files` returns the full contents of every file it finds, logs and secrets included, and `inspect_hooks` looks for `.claude/hooks.json`, which Claude Code does not use (hooks live in the `hooks` key of `.claude/settings.json`). When it fails, the harness retries the same call 3 more times.
- `after`: tools return short findings, redact secret-looking values, cap output at 1,500 characters, and `inspect_hooks` reads hooks from settings.json, VS Code tasks and npm lifecycle scripts.

The model runs locally: Qwen2.5 1.5B Instruct (open weights) served by `llama.cpp` through its OpenAI-compatible API. Any OpenAI-compatible endpoint works.

## Run it

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# In another terminal, start a local model with tool-call support (llama.cpp server):
llama-server -m qwen2.5-1.5b-instruct-q4_k_m.gguf --jinja --alias qwen2.5-1.5b-instruct -c 32768 --port 8093

export OPENAI_BASE_URL=http://127.0.0.1:8093/v1
export SENTRY_DSN=...        # from your Sentry project settings; optional for local runs
python -m triage_agent --mode both
```

Without `SENTRY_DSN` the agent still runs and prints its steps, token counts and timing. It just sends nothing to Sentry.

Options: `--repo PATH` (default `fixtures/sample-repo`), `--mode before|after|both`, `--base-url`, `--model`, `--out FILE`.

## What gets traced

The agent uses `sentry-sdk` 3.x manual instrumentation, following Sentry's manual instrumentation guide for Python:

| Span | `sentry.op` | Name |
| --- | --- | --- |
| Agent run (root) | `gen_ai.invoke_agent` | `invoke_agent Repo Triage Agent` |
| Each model call | `gen_ai.chat` | `chat {model}` |
| Each tool call | `gen_ai.execute_tool` | `execute_tool {tool}` |

- Token usage from the model server goes on each `gen_ai.chat` span (`gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.total_tokens`), and the run totals go on the agent span.
- Failed tool calls set the span status to `error` and `error.type`.
- Messages use Sentry's `{role, parts}` format, with `tool_call` and `tool_call_response` parts linked by id, so Conversations can replay the run.
- `sentry_sdk.ai.set_conversation_id()` sets `repo-triage-before` or `repo-triage-after`.
- `sentry_sdk.new_trace()` gives each run its own trace.
- The SDK's automatic OpenAI integration is turned off so each model call makes one `gen_ai.chat` span, not two.

## Tests and local span capture

```bash
pip install pytest
python -m pytest -q tests                          # 12 tests, uses a fake model server
python tests/capture_spans.py                      # records the envelopes the SDK would send
```

`tests/capture_spans.py` runs both modes with a dummy DSN and an in-memory transport, then writes every captured span to `results/captured-spans-before.json` and `results/captured-spans-after.json`.

## Sample repo

`fixtures/sample-repo` is a made-up project with deliberately risky agent settings: `bypassPermissions`, wildcard allows, an empty deny list, a SessionStart hook, a VS Code task that runs on folderOpen, an MCP server that pipes a remote script into bash, and fake secrets. Nothing in the demo runs anything from the target repo. Every tool only reads files.

## Safety notes

In `before` mode the tool results include the sample repo's fake secrets, and those results are recorded on the tool spans. Use `after` mode, or turn off input and output capture, before pointing this at a real repo.

MIT licence. PTS.

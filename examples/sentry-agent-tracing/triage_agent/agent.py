"""Repo Security and Blast-Radius Triage Agent.

A small tool-calling agent loop against any OpenAI-compatible chat endpoint
(a local llama.cpp server by default). Every agent run, model call and tool
call is wrapped in Sentry Agent Tracing spans using the manual instrumentation
attributes from Sentry's Python docs.
"""
import json
import os
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

import sentry_sdk
from sentry_sdk.integrations.openai import OpenAIIntegration
from sentry_sdk.integrations.stdlib import StdlibIntegration
from openai import OpenAI

from .tools import TOOL_DESCRIPTIONS, TOOL_SPECS, RepoTools, ToolFailure

AGENT_NAME = "Repo Triage Agent"

SYSTEM_PROMPT = (
    "You are a repo security triage agent. You inspect a cloned repository before "
    "a developer opens it in a coding agent such as Claude Code. Use the tools to "
    "gather facts; do not guess file contents. Work through these steps: "
    "1) list_agent_files, 2) inspect_hooks, 3) scan_claude_settings, "
    "4) scan_mcp_config, 5) if a log file was listed, read_repo_file on it. "
    "Call one tool at a time. When you have the facts, reply with a short triage "
    "report: the risky settings, hooks and MCP servers you found, and what to "
    "check before opening the repo."
)

MAX_STEPS = 10
REQUIRED_TOOLS = ["list_agent_files", "inspect_hooks", "scan_claude_settings", "scan_mcp_config"]
BEFORE_RETRIES = 3  # before mode: extra attempts after a tool failure


@dataclass
class RunStats:
    mode: str
    model_calls: int = 0
    tool_calls: int = 0
    tool_errors: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    trace_id: str = ""
    final_report: str = ""
    steps_log: list = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


def init_sentry() -> None:
    """Initialise Sentry from SENTRY_DSN. Without a DSN the SDK stays disabled."""
    sentry_sdk.init(
        dsn=os.environ.get("SENTRY_DSN") or None,
        traces_sample_rate=1.0,
        # The OpenAI integration would add a second gen_ai.chat span for every model
        # call, and stdlib spans (subprocess) only add noise to the agent trace.
        disabled_integrations=[OpenAIIntegration, StdlibIntegration],
        data_collection={"gen_ai": {"inputs": True, "outputs": True}},
        environment=os.environ.get("SENTRY_ENVIRONMENT", "demo"),
    )


def _parts_messages(messages):
    """Convert OpenAI-style messages to Sentry's {role, parts} format."""
    out = []
    for m in messages:
        role = m["role"]
        if role == "system":
            continue  # system prompt goes in gen_ai.system_instructions
        if role == "tool":
            out.append({
                "role": "tool",
                "parts": [{
                    "type": "tool_call_response",
                    "id": m.get("tool_call_id", ""),
                    "name": m.get("name", ""),
                    "content": m.get("content", ""),
                }],
            })
            continue
        parts = []
        if m.get("content"):
            parts.append({"type": "text", "content": m["content"]})
        for tc in m.get("tool_calls") or []:
            try:
                args = json.loads(tc["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                args = tc["function"]["arguments"]
            parts.append({"type": "tool_call", "id": tc["id"], "name": tc["function"]["name"], "arguments": args})
        out.append({"role": role, "parts": parts})
    return out


class TriageAgent:
    def __init__(self, repo: Path, mode: str, base_url: str, model: str, provider: str = "llama.cpp"):
        self.repo = Path(repo)
        self.mode = mode
        self.model = model
        self.provider = provider
        self.client = OpenAI(base_url=base_url, api_key=os.environ.get("OPENAI_API_KEY", "local"), timeout=600)
        self.tools = RepoTools(self.repo, mode)

    # ---- model call ----------------------------------------------------
    def _chat(self, messages, stats: RunStats, tool_choice: str = "auto"):
        with sentry_sdk.start_span(
            name=f"chat {self.model}",
            attributes={
                "sentry.op": "gen_ai.chat",
                "gen_ai.operation.name": "chat",
                "gen_ai.request.model": self.model,
                "gen_ai.provider.name": self.provider,
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.system_instructions": SYSTEM_PROMPT,
                "gen_ai.tool.definitions": json.dumps([t["function"] for t in TOOL_SPECS]),
                "gen_ai.input.messages": json.dumps(_parts_messages(messages)),
                "gen_ai.request.temperature": 0,
                "triage.mode": self.mode,
            },
        ) as span:
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=TOOL_SPECS,
                    tool_choice=tool_choice,
                    temperature=0,
                    seed=42,
                    max_tokens=700,
                )
            except Exception as exc:
                span.status = "error"
                span.set_attribute("error.type", type(exc).__name__)
                raise
            choice = resp.choices[0]
            msg = choice.message
            out_parts = []
            if msg.content:
                out_parts.append({"type": "text", "content": msg.content})
            for tc in msg.tool_calls or []:
                try:
                    args = json.loads(tc.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = tc.function.arguments
                out_parts.append({"type": "tool_call", "id": tc.id, "name": tc.function.name, "arguments": args})
            span.set_attribute("gen_ai.response.model", resp.model or self.model)
            if resp.id:
                span.set_attribute("gen_ai.response.id", resp.id)
            span.set_attribute("gen_ai.output.messages", json.dumps([{"role": "assistant", "parts": out_parts}]))
            span.set_attribute("gen_ai.response.finish_reasons", json.dumps([choice.finish_reason]))
            if resp.usage:
                span.set_attribute("gen_ai.usage.input_tokens", resp.usage.prompt_tokens)
                span.set_attribute("gen_ai.usage.output_tokens", resp.usage.completion_tokens)
                span.set_attribute("gen_ai.usage.total_tokens", resp.usage.total_tokens)
                stats.input_tokens += resp.usage.prompt_tokens
                stats.output_tokens += resp.usage.completion_tokens
            stats.model_calls += 1
            return msg, choice.finish_reason

    # ---- tool call -----------------------------------------------------
    def _execute(self, name: str, args: dict, attempt: int, stats: RunStats) -> tuple[str, bool]:
        with sentry_sdk.start_span(
            name=f"execute_tool {name}",
            attributes={
                "sentry.op": "gen_ai.execute_tool",
                "gen_ai.operation.name": "execute_tool",
                "gen_ai.agent.name": AGENT_NAME,
                "gen_ai.tool.name": name,
                "gen_ai.tool.description": TOOL_DESCRIPTIONS.get(name, ""),
                "gen_ai.tool.call.arguments": json.dumps(args),
                "triage.mode": self.mode,
                "triage.attempt": attempt,
            },
        ) as span:
            stats.tool_calls += 1
            fn = getattr(self.tools, name, None)
            try:
                if fn is None or name not in TOOL_DESCRIPTIONS:
                    raise ToolFailure(f"unknown tool {name!r}")
                result = fn(**args)
            except Exception as exc:
                stats.tool_errors += 1
                span.status = "error"
                span.set_attribute("error.type", type(exc).__name__)
                span.set_attribute("triage.error", str(exc)[:300])
                return f"Error: {exc}", False
            span.set_attribute("gen_ai.tool.call.result", result)
            span.set_attribute("triage.result_chars", len(result))
            return result, True

    def _run_tool(self, name: str, args: dict, stats: RunStats) -> str:
        attempts = 1 + (BEFORE_RETRIES if self.mode == "before" else 0)
        result, ok = "", False
        for attempt in range(1, attempts + 1):
            result, ok = self._execute(name, args, attempt, stats)
            if ok:
                break
            if self.mode == "before" and attempt < attempts:
                stats.steps_log.append(f"  tool {name} failed (attempt {attempt}), retrying the same call")
        stats.steps_log.append(
            f"  tool {name}({', '.join(f'{k}={v}' for k, v in args.items())}) -> "
            f"{'ok' if ok else 'failed'}, {len(result)} chars returned"
        )
        return result

    # ---- agent run -----------------------------------------------------
    def run(self, conversation_id: str | None = None) -> RunStats:
        stats = RunStats(mode=self.mode)
        sentry_sdk.new_trace()  # each agent run gets its own trace
        sentry_sdk.ai.set_conversation_id(conversation_id or f"triage-{self.mode}-{uuid.uuid4().hex[:8]}")
        task = f"Triage the repository at {self.repo.name} and tell me what to check before opening it in a coding agent."
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": task},
        ]
        start = time.perf_counter()
        with sentry_sdk.start_span(name=f"invoke_agent {AGENT_NAME}") as tx:
            tx.set_attribute("sentry.op", "gen_ai.invoke_agent")
            tx.set_attribute("gen_ai.operation.name", "invoke_agent")
            tx.set_attribute("gen_ai.agent.name", AGENT_NAME)
            tx.set_attribute("gen_ai.request.model", self.model)
            tx.set_attribute("gen_ai.provider.name", self.provider)
            tx.set_attribute("triage.mode", self.mode)
            tx.set_attribute("gen_ai.system_instructions", SYSTEM_PROMPT)
            tx.set_attribute("gen_ai.input.messages", json.dumps(
                [{"role": "user", "parts": [{"type": "text", "content": task}]}]))
            stats.trace_id = tx.trace_id
            attempted = set()
            for _ in range(MAX_STEPS):
                # Keep the model gathering facts until it has tried each check once.
                choice_mode = "required" if not set(REQUIRED_TOOLS) <= attempted else "auto"
                msg, finish = self._chat(messages, stats, choice_mode)
                if choice_mode == "required" and not msg.tool_calls:
                    stats.steps_log.append("  model answered before finishing the checks (tool_choice=required not honoured)")
                if msg.tool_calls:
                    messages.append({
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [
                            {"id": tc.id, "type": "function",
                             "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                            for tc in msg.tool_calls
                        ],
                    })
                    for tc in msg.tool_calls:
                        attempted.add(tc.function.name)
                        try:
                            args = json.loads(tc.function.arguments or "{}")
                        except json.JSONDecodeError:
                            args = {}
                        if not isinstance(args, dict):
                            args = {}
                        result = self._run_tool(tc.function.name, args, stats)
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": tc.function.name,
                            "content": result,
                        })
                    continue
                stats.final_report = msg.content or ""
                break
            else:
                stats.final_report = "(stopped: reached the step limit)"
            tx.set_attribute("gen_ai.output.messages", json.dumps(
                [{"role": "assistant", "parts": [{"type": "text", "content": stats.final_report}]}]))
            tx.set_attribute("gen_ai.usage.input_tokens", stats.input_tokens)
            tx.set_attribute("gen_ai.usage.output_tokens", stats.output_tokens)
            tx.set_attribute("gen_ai.usage.total_tokens", stats.total_tokens)
        stats.seconds = time.perf_counter() - start
        return stats

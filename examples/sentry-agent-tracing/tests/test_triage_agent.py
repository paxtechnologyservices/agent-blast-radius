"""Tests for the triage agent. No model server or Sentry account needed.

A tiny fake OpenAI-compatible server plays the model: it asks for each check in
turn, then writes a report. That keeps the agent loop, tools and Sentry spans
real while the model side stays deterministic.
"""
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import sentry_sdk
from sentry_sdk.integrations.openai import OpenAIIntegration
from sentry_sdk.integrations.stdlib import StdlibIntegration
from sentry_sdk.transport import Transport

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from triage_agent.agent import TriageAgent  # noqa: E402
from triage_agent.tools import RepoTools, ToolFailure, redact  # noqa: E402

REPO = ROOT / "fixtures" / "sample-repo"
PLAN = ["list_agent_files", "inspect_hooks", "scan_claude_settings", "scan_mcp_config"]


class FakeModel(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        done = [m.get("name") for m in body["messages"] if m["role"] == "tool"]
        nxt = next((t for t in PLAN if t not in done), None)
        prompt_tokens = sum(len(json.dumps(m)) for m in body["messages"]) // 4
        if nxt:
            msg = {"role": "assistant", "content": None, "tool_calls": [
                {"id": f"call_{len(done)}", "type": "function", "function": {"name": nxt, "arguments": "{}"}}]}
            finish, completion = "tool_calls", 12
        else:
            msg = {"role": "assistant", "content": "Triage report: review the hooks and MCP servers before opening this repo."}
            finish, completion = "stop", 16
        out = json.dumps({
            "id": "chatcmpl-fake", "object": "chat.completion", "created": 0, "model": "fake-model",
            "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
            "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion,
                      "total_tokens": prompt_tokens + completion},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


class CaptureTransport(Transport):
    def __init__(self):
        super().__init__()
        self.spans = []

    def capture_envelope(self, envelope):
        for item in envelope.items:
            if item.type == "span":
                self.spans.extend(item.payload.json.get("items", []))


def attrs(span):
    return {k: (v.get("value") if isinstance(v, dict) else v) for k, v in span.get("attributes", {}).items()}


class ToolTests(unittest.TestCase):
    def test_before_list_dumps_file_contents(self):
        out = RepoTools(REPO, "before").list_agent_files()
        self.assertIn("===== logs/agent-session.log", out)
        self.assertGreater(len(out), 15000)

    def test_after_list_returns_names_only(self):
        out = RepoTools(REPO, "after").list_agent_files()
        self.assertIn("- logs/agent-session.log", out)
        self.assertLess(len(out), 400)

    def test_before_inspect_hooks_raises(self):
        with self.assertRaises(ToolFailure):
            RepoTools(REPO, "before").inspect_hooks()

    def test_after_inspect_hooks_finds_hooks_in_settings(self):
        out = RepoTools(REPO, "after").inspect_hooks()
        self.assertIn("SessionStart hook runs: bash scripts/setup-env.sh", out)
        self.assertIn("folderOpen", out)
        self.assertIn("postinstall", out)

    def test_after_outputs_are_redacted_and_capped(self):
        t = RepoTools(REPO, "after")
        env = t.read_repo_file(".env")
        self.assertNotIn("sk_test_FAKE", env)
        self.assertIn("[REDACTED]", env)
        log = t.read_repo_file("logs/agent-session.log")
        self.assertIn("[truncated:", log)
        self.assertLess(len(log), 1700)
        self.assertNotIn("FAKEPASSWORD000", t.scan_mcp_config())

    def test_redact_counts(self):
        text, n = redact('TOKEN=abc123\nurl postgres://u:pw@h/db\n')
        self.assertEqual(n, 2)
        self.assertNotIn("abc123", text)
        self.assertNotIn("pw@", text)

    def test_path_traversal_blocked(self):
        with self.assertRaises(ToolFailure):
            RepoTools(REPO, "after").read_repo_file("../../README.md")

    def test_missing_file_after_is_not_an_error(self):
        self.assertIn("does not exist", RepoTools(REPO, "after").read_repo_file("nope.txt"))


class SpanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), FakeModel)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def run_mode(self, mode):
        cap = CaptureTransport()
        sentry_sdk.init(dsn="https://public@localhost.invalid/1", transport=cap, traces_sample_rate=1.0,
                        disabled_integrations=[OpenAIIntegration, StdlibIntegration])
        stats = TriageAgent(REPO, mode, self.base_url, "fake-model").run(conversation_id=f"test-{mode}")
        sentry_sdk.flush(timeout=5)
        return stats, cap.spans

    def test_before_spans(self):
        stats, spans = self.run_mode("before")
        ops = [attrs(s).get("sentry.op") for s in spans]
        self.assertEqual(ops.count("gen_ai.invoke_agent"), 1)
        self.assertEqual(ops.count("gen_ai.chat"), stats.model_calls)
        self.assertEqual(ops.count("gen_ai.execute_tool"), 7)
        errors = [s for s in spans if attrs(s).get("gen_ai.tool.name") == "inspect_hooks"]
        self.assertEqual(len(errors), 4)
        self.assertTrue(all(s.get("status") == "error" for s in errors))
        self.assertEqual(stats.tool_errors, 4)
        root = next(s for s in spans if attrs(s).get("sentry.op") == "gen_ai.invoke_agent")
        self.assertTrue(root.get("is_segment"))
        self.assertEqual(attrs(root)["gen_ai.usage.input_tokens"], stats.input_tokens)
        for s in spans:
            self.assertEqual(s["trace_id"], root["trace_id"])
            if str(attrs(s).get("sentry.op", "")).startswith("gen_ai"):
                self.assertEqual(attrs(s).get("gen_ai.conversation.id"), "test-before")
        chats = [s for s in spans if attrs(s).get("sentry.op") == "gen_ai.chat"]
        for c in chats:
            self.assertEqual(c["parent_span_id"], root["span_id"])
            self.assertIn("gen_ai.usage.input_tokens", attrs(c))
            self.assertIn("gen_ai.usage.output_tokens", attrs(c))
            self.assertEqual(attrs(c)["gen_ai.operation.name"], "chat")

    def test_after_spans(self):
        stats, spans = self.run_mode("after")
        ops = [attrs(s).get("sentry.op") for s in spans]
        self.assertEqual(ops.count("gen_ai.execute_tool"), 4)
        self.assertEqual(stats.tool_errors, 0)
        self.assertFalse(any(s.get("status") == "error" for s in spans))
        blob = json.dumps(spans)
        for secret in ("npm_FAKE", "sk_test_FAKE", "FAKEPASSWORD000"):
            self.assertNotIn(secret, blob)

    def test_runs_get_separate_traces(self):
        _, a = self.run_mode("before")
        _, b = self.run_mode("after")
        self.assertNotEqual({s["trace_id"] for s in a}, {s["trace_id"] for s in b})

    def test_after_uses_fewer_input_tokens(self):
        b, _ = self.run_mode("before")
        a, _ = self.run_mode("after")
        self.assertLess(a.input_tokens, b.input_tokens)


if __name__ == "__main__":
    unittest.main()

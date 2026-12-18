"""Verify the Sentry Agent Tracing spans locally, without a Sentry account.

Runs the agent in both modes with a dummy DSN and an in-memory transport that
records every envelope the SDK would send. Writes the captured spans to
results/captured-spans-<mode>.json and prints a summary.
"""
import json
import sys
from pathlib import Path

import sentry_sdk
from sentry_sdk.transport import Transport

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from triage_agent.agent import TriageAgent, init_sentry  # noqa: E402
from sentry_sdk.integrations.openai import OpenAIIntegration  # noqa: E402
from sentry_sdk.integrations.stdlib import StdlibIntegration  # noqa: E402

DUMMY_DSN = "https://public@localhost.invalid/1"


class CaptureTransport(Transport):
    def __init__(self):
        super().__init__()
        self.envelopes = []

    def capture_envelope(self, envelope):
        self.envelopes.append(envelope)


def spans_from(envelopes):
    spans, transactions = [], []
    for env in envelopes:
        for item in env.items:
            kind = item.type
            payload = item.payload.json
            if kind == "span":
                spans.extend(payload.get("items", []))
            elif kind == "transaction":
                transactions.append(payload)
                spans.extend(payload.get("spans", []))
    return spans, transactions


def main():
    base_url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8093/v1"
    model = sys.argv[2] if len(sys.argv) > 2 else "qwen2.5-1.5b-instruct"
    summary = {}
    for mode in ("before", "after"):
        cap = CaptureTransport()
        sentry_sdk.init(
            dsn=DUMMY_DSN,
            transport=cap,
            traces_sample_rate=1.0,
            data_collection={"gen_ai": {"inputs": True, "outputs": True}},
            disabled_integrations=[OpenAIIntegration, StdlibIntegration],
        )
        agent = TriageAgent(ROOT / "fixtures" / "sample-repo", mode, base_url, model)
        stats = agent.run(conversation_id=f"repo-triage-{mode}")
        sentry_sdk.flush(timeout=10)
        spans, transactions = spans_from(cap.envelopes)
        out = ROOT / "results" / f"captured-spans-{mode}.json"
        out.write_text(json.dumps({"transactions": transactions, "spans": spans}, indent=2, default=str))
        ops = {}
        for s in spans:
            op = (s.get("attributes", {}).get("sentry.op", {}) or {}).get("value") or s.get("op")
            ops[op] = ops.get(op, 0) + 1
        summary[mode] = {
            "envelopes": len(cap.envelopes),
            "transactions": len(transactions),
            "spans": len(spans),
            "ops": ops,
            "trace_ids": sorted({s.get("trace_id") for s in spans}),
            "stats": {k: v for k, v in vars(stats).items() if k != "final_report"},
        }
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()

"""CLI: python -m triage_agent --repo fixtures/sample-repo --mode before|after|both"""
import argparse
import json
import os
from pathlib import Path

import sentry_sdk

from .agent import TriageAgent, init_sentry


def main(argv=None):
    ap = argparse.ArgumentParser(description="Repo Security and Blast-Radius Triage Agent, traced with Sentry.")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent / "fixtures" / "sample-repo"))
    ap.add_argument("--mode", choices=["before", "after", "both"], default="both")
    ap.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "http://127.0.0.1:8093/v1"))
    ap.add_argument("--model", default=os.environ.get("MODEL_NAME", "qwen2.5-1.5b-instruct"))
    ap.add_argument("--out", default=None, help="write run stats as JSON to this file")
    args = ap.parse_args(argv)

    init_sentry()
    if not os.environ.get("SENTRY_DSN"):
        print("SENTRY_DSN is not set: running without sending traces to Sentry.\n")

    modes = ["before", "after"] if args.mode == "both" else [args.mode]
    results = []
    for mode in modes:
        agent = TriageAgent(Path(args.repo), mode, args.base_url, args.model)
        stats = agent.run(conversation_id=f"repo-triage-{mode}")
        results.append(stats)
        print(f"=== mode: {mode} ===")
        for line in stats.steps_log:
            print(line)
        print(f"model calls: {stats.model_calls}  tool calls: {stats.tool_calls}  tool errors: {stats.tool_errors}")
        print(f"tokens: {stats.input_tokens} in + {stats.output_tokens} out = {stats.total_tokens}")
        print(f"time: {stats.seconds:.1f}s  trace: {stats.trace_id}")
        print("report:\n" + stats.final_report.strip() + "\n")

    if len(results) == 2:
        b, a = results
        print("=== before vs after ===")
        print(f"total tokens: {b.total_tokens} -> {a.total_tokens}")
        print(f"tool calls:   {b.tool_calls} -> {a.tool_calls}")
        print(f"tool errors:  {b.tool_errors} -> {a.tool_errors}")
        print(f"time:         {b.seconds:.1f}s -> {a.seconds:.1f}s")

    if args.out:
        Path(args.out).write_text(json.dumps([
            {k: v for k, v in vars(s).items()} | {"total_tokens": s.total_tokens} for s in results
        ], indent=2))
    sentry_sdk.flush(timeout=10)


if __name__ == "__main__":
    main()

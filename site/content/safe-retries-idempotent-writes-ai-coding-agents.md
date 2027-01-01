---
title: Safe retries for AI coding agents: what to do when a tool call times out
slug: safe-retries-idempotent-writes-ai-coding-agents
date: 2027-01-01
updated: 2027-01-01
checked: January 1, 2027
author: PTS
related: mcp-server-security-checklist,ai-coding-agent-permissions-audit,dangerously-skip-permissions-safe,what-can-your-coding-agent-read
description: A timeout does not tell your AI coding agent whether a write happened. Set up one ID per approved action, limit retries, and check the service before trying again.
---

You let your coding agent open an issue for a failing test. The tool times out. Was the issue created? The agent can't tell from that error alone, and "try again" may leave you with two identical issues.

The same problem comes up when an agent posts a review comment, starts a deployment or publishes a package. A write can succeed while the response gets lost. This guide shows how to decide which calls can be retried and how to build that decision into the code that runs the tool.

Start by listing the tools that can change anything outside your working copy. The [coding agent inventory](/articles/what-can-your-coding-agent-read.html) helps you find the accounts and credentials behind those tools.

## Decide what a missing response means

[AWS Builders' Library](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) points out that timeouts and other failures do not rule out completed side effects. So there are three possible explanations when a coding agent gets no answer:

- The request never reached the service.
- The service received it, but stopped before finishing or completed only part of it.
- The service finished the work, and the reply never made it back.

An operation is **idempotent** when repeating it has the same intended effect on the server as performing it once. Setting a file to known content can be idempotent. Appending a comment usually isn't. Check what the specific tool actually does rather than judging by its name.

For HTTP, [RFC 9110 section 9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) advises against automatic retries of non-idempotent requests. The exceptions are when the client knows repeating the call is safe, or can establish that the first attempt had no effect. Use the same rule for agent tool calls. If your wrapper only reports a generic failure, tell the agent that the outcome is **unknown** instead.

## Give each approved action one persistent ID

The code around the model should assign an operation ID when an action is approved. Save that ID together with the target and the exact parameters before sending the first request. Every retry then loads the saved record.

[AWS Builders' Library on idempotent APIs](https://builder.aws.com/content/3Ev0BENTyBr0XxzRk5FDZzgNYos/making-retries-safe-with-idempotent-apis) describes using a unique identifier supplied by the caller to recognize repeated requests. Matching on request contents alone is weaker, because a caller may intentionally want two identical results. Two separate approvals to rerun the same deployment are a reasonable example.

For a third-party service, send the ID using the mechanism that service documents. If the service has no idempotency support, adding an arbitrary header won't make retries safe.

For example, [Stripe's idempotent requests documentation](https://docs.stripe.com/api/idempotent_requests) describes an `Idempotency-Key` header. Stripe suggests random values such as version 4 UUIDs and says not to put sensitive data, such as email addresses, in the key. It rejects a reused key when the parameters differ. Stripe also saves API v1 responses for retries, including 500 errors, so repeating a request with the same key does not always produce a fresh attempt.

Write these rules into your wrapper:

- Create the ID once per approved action, outside the retry loop.
- Keep the ID and saved parameters across agent restarts and resumed sessions.
- If the agent changes the repository, command arguments or other parameters, stop and ask for a new approval.
- Scope stored records to the authenticated caller, so one agent can't read or reuse another agent's operation.

## Check MCP annotations against your own settings

The [MCP schema](https://modelcontextprotocol.io/specification/2026-07-28/schema) defines `idempotentHint`. A value of true means repeated calls with the same arguments should have no additional effect, and the default is false. The same schema says tool annotations are only hints, and that clients should never base tool use decisions on annotations from untrusted servers.

Keep a retry policy for each tool in configuration that you control. Record the server, the tool name, whether writes can be repeated, the field used for the operation ID, and how long the service remembers that ID. Leave automatic retries off for any write tool you haven't checked. Revisit the entry when the server or its tools change. The [MCP server security checklist](/articles/mcp-server-security-checklist.html) covers the rest of that review.

## A small example: creating an issue once

This example uses only the Python standard library. It simulates a tool that stores an issue and then loses the reply. Save it as `issue_retry.py` and run `python3 issue_retry.py`.

```python
import json
import sqlite3
import uuid

db = sqlite3.connect(":memory:", isolation_level=None)
db.executescript("""
CREATE TABLE operations (
    caller TEXT NOT NULL,
    op_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    issue_id INTEGER NOT NULL,
    PRIMARY KEY (caller, op_id)
);
CREATE TABLE issues (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
);
""")

def create_issue(caller, op_id, title):
    if not op_id:
        raise ValueError("operation ID required")
    payload = json.dumps({"title": title}, sort_keys=True)
    db.execute("BEGIN IMMEDIATE")
    try:
        old = db.execute(
            "SELECT payload, issue_id FROM operations "
            "WHERE caller = ? AND op_id = ?",
            (caller, op_id),
        ).fetchone()
        if old:
            if old[0] != payload:
                raise ValueError("same operation ID, different request")
            issue_id = old[1]
        else:
            cur = db.execute("INSERT INTO issues(title) VALUES (?)", (title,))
            issue_id = cur.lastrowid
            db.execute(
                "INSERT INTO operations VALUES (?, ?, ?, ?)",
                (caller, op_id, payload, issue_id),
            )
        db.execute("COMMIT")
        return issue_id
    except Exception:
        db.execute("ROLLBACK")
        raise

# One approved action. Keep this ID and title for every attempt.
approved_id = str(uuid.uuid4())
approved_title = "Fix flaky login test"

try:
    create_issue("coding-agent", approved_id, approved_title)
    raise TimeoutError("simulated lost reply")
except TimeoutError:
    result = create_issue("coding-agent", approved_id, approved_title)

assert db.execute("SELECT COUNT(*) FROM issues").fetchone()[0] == 1

try:
    create_issue("coding-agent", approved_id, "Delete old issues")
except ValueError:
    print("Changed request rejected")
else:
    raise AssertionError("Changed request should have failed")

create_issue("coding-agent", str(uuid.uuid4()), approved_title)
print("First issue:", result)
print("Total issues:", db.execute("SELECT COUNT(*) FROM issues").fetchone()[0])
```

The first retry gets the original issue back. The attempt to reuse its ID for a different request is rejected. The final call has a new ID, representing a separate approval, so the database ends with two issues.

The important part is that the issue and the operation record are written in one transaction. `BEGIN IMMEDIATE` takes the write lock before checking for an existing operation, which keeps another database connection from inserting between the check and the write. AWS describes the same atomic requirement: recording the identifier and making the change should succeed or fail together.

This is a teaching example. The database lives in memory, the caller name is supplied directly, and there is no input validation. A real service needs durable storage, authenticated callers and a retention policy.

If the actual write happens in an external service, a local record alone can't make both changes atomic. The wrapper could record the operation and crash before sending it, or send it and crash before recording the result. Pass the operation ID to the external service when it supports one. Otherwise, keep the record as pending and reconcile it with that service.

## Choose the next step after a timeout

- **Read-only call:** retry a limited number of times, waiting longer between attempts.
- **Write with documented idempotency support:** resend the saved request with the saved ID, as long as the key is still valid.
- **Existing ID with changed parameters:** stop and require a separate approval.
- **Write without idempotency support:** stop automatic writes and inspect the destination service.
- **Retries exhausted:** return an unknown result with the original operation ID, and hand it to the person responsible for that tool.

When checking the destination, look for something tied to the original operation, such as a stored request identifier, a returned resource ID or an audit log entry. Searching for a similar issue title can be misleading. If the search service lags behind writes, an empty result may not prove that nothing happened. Keep the operation unresolved until you have a reliable answer, and check whether the original request could still be running.

For shell commands that don't expose idempotency keys, give the agent a narrow instruction in your project rules, and enforce the same behavior in the wrapper wherever you can:

```text
If a command that creates, sends, publishes, deletes or signs something
times out, do not run it again automatically. Report the outcome as
unknown and check the destination's records first.
```

A written instruction is only a reminder. Put consequential commands behind approval prompts, as described in the [AI coding agent permissions audit](/articles/ai-coding-agent-permissions-audit.html). If the agent runs without prompts, the wrapper matters even more; see [what still applies when permission checks are skipped](/articles/dangerously-skip-permissions-safe.html).

## Limit retries and respect key expiry

Set a maximum number of attempts and an overall time limit. Use increasing delays with some randomness, called jitter, so many clients don't retry at the same moment. AWS recommends backoff, jitter and limited retries because repeated calls add load to a service that may already be struggling. Pick one layer to handle retries, or count the attempts made by the agent, your wrapper and the client library together.

Also check how long the provider retains keys. Stripe says API v1 automatically removes keys once they are at least 24 hours old, and a key reused after removal is treated as a new request. A coding agent that resumes a task the next day can therefore turn an old retry into a duplicate. Keep your own operation history and require reconciliation once the safe retry window has passed.

Don't retry every error the same way. A permission denial, an invalid parameter or a conflict caused by changed input needs a person or a corrected request. If the corrected request changes what was approved, give it a new ID after that approval.

## Run a lost-reply test

Before enabling automatic retries, test the tool in a disposable environment:

1. Make the test service save the write, then discard its response.
2. Let the agent wrapper handle the timeout. Confirm the destination contains only the intended change.
3. Send the same operation twice at the same time. It should still produce one change.
4. Restart the wrapper while an operation is pending and confirm it reloads the original ID.
5. Reuse that ID with different parameters and confirm the request is rejected.
6. Disable idempotency support in the test and confirm the wrapper reports unknown without sending another write.

For an AI-assisted review of redacted logs or tool documentation, the [AI Prompt Pack for IT and Security Tasks](https://paxtechservices.gumroad.com/l/ai-prompt-pack-it-security?utm_source=site&utm_medium=article&utm_campaign=prompt-pack) ($19) includes prompts for triage, config checks and write-ups.

## Keep permissions separate from retry controls

Preventing duplicates doesn't make an action authorized. [OWASP LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/) recommends minimizing the extensions and functions available to an agent, requiring user approval for high-impact actions, and enforcing authorization in downstream systems. Apply those checks to every attempt, including retries.

Use the free [Agent Blast Radius Checklist](https://paxtechservices.gumroad.com/l/agent-blast-radius?utm_source=site&utm_medium=article&utm_campaign=blast-radius-1) to record which agents can write to each system and which credentials they use. If an agent can also move funds or sign transactions, don't sign a replacement just because the first result is unclear. Check the original transaction first. [Agent Security When Agents Hold Keys](https://paxtechservices.gumroad.com/l/agent-security-keys-signing?utm_source=site&utm_medium=article&utm_campaign=agent-keys) ($12) explains how to keep signing limits outside the model.

Give every unresolved write an owner. A short list of unknown operations that someone actually reviews is better than an agent quietly guessing.

## Frequently asked questions

### Does an AI agent timeout mean the tool call failed?

No. The service may have completed the action before the response was lost. Treat the result as unknown until the service confirms what happened.

### Should every retry use a new idempotency key?

No. Reuse the key saved for the original approved action. Create a new key only for a separate action or a changed request that has been approved again.

### Can I rely on an MCP tool's idempotentHint?

Only as a hint from a server you trust. Confirm the behavior in the service documentation and set your own retry policy for that tool.

### What if the tool has no idempotency support?

Don't automatically repeat the write. Return an unknown result, check the destination service for evidence of the original action, and ask a person to resolve anything that remains unclear.

## Official sources

Checked January 1, 2027.

- [RFC 9110: HTTP Semantics, idempotent methods](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2)
- [AWS Builders' Library: Making retries safe with idempotent APIs](https://builder.aws.com/content/3Ev0BENTyBr0XxzRk5FDZzgNYos/making-retries-safe-with-idempotent-apis)
- [AWS Builders' Library: Timeouts, retries and backoff with jitter](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter)
- [Stripe API: Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
- [MCP specification: Tool annotations](https://modelcontextprotocol.io/specification/2026-07-28/schema)
- [OWASP: LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)

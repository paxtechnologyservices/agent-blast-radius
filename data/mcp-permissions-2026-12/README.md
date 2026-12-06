# MCP server permissions scan, December 2026

Dataset behind [What MCP servers can do: a static scan of 457 packages](https://agents.paxtechnologyservices.com/research/mcp-server-permissions-2026/?utm_source=github&utm_medium=readme&utm_campaign=mcp-research). Registry snapshot: December 5, 2026.

| File | Contents |
| --- | --- |
| `summary.json` | Every number in the report, as `{"n": count, "d": denominator}`, overall and per sample (popular, random, reference) |
| `servers.csv`, `servers.json` | One row per package: sample, registry name, version, archive SHA-256, tool count, category flags, credential env var names, README install pinning |
| `tools.csv` | One row per extracted tool: name, category flags, annotation hints, description (cut at 2,000 characters) |
| `sample-frame.json` | The 457 sampled packages and how they were drawn |
| `precision-review.json` | Hand-check of flagged tools per category |

Metric definitions and the scanner: [`tools/research/`](../../tools/research/). All flags are pattern matches, not security verdicts.

License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite as: PTS (December 2026). What MCP servers can do: a static scan of 457 packages. https://agents.paxtechnologyservices.com/research/mcp-server-permissions-2026/

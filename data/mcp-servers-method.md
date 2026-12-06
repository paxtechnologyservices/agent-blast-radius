# MCP server pages: method

Data file: `data/mcp-servers.json` (54 servers, as of 2026-12-05). Pages are built from it by `site/mcp_pages.py`.

## Selection

- Open-source MCP servers an agent installs to use. Frameworks, SDKs, clients, proxies, inspectors and link lists are left out.
- At least 3,000 GitHub stars on 2026-12-05. The smallest included has 3,009.
- The seven MCP project reference servers are included. They share one repository, so they share one star count.
- Archived repositories are left out.
- Candidates came from GitHub topic pages and a hand-made list, then were filtered by the rules above. Stars are a popularity signal, not a quality signal.
- Candidates above the cut that were not reviewed in this first batch are listed under `not_included` in the JSON.

## Sources (public only)

- README and tool reference docs in each repo.
- Tool definitions in the source (names, annotations, `__toolsnaps__` snapshots where a repo ships them).
- GitHub release feeds, the npm registry and downloads API, PyPI, pypistats.
- GitHub repository security advisory pages and the OSV API (npm, PyPI, Go).
- No third-party server code was run.

## Capability flags

R reads, W writes, D deletes, X runs code, N reaches the open web or a third-party service beyond the account you connect it to, S sends or posts for you. A flag means at least one listed tool can do it. Tool lists on each page are a subset when the page says so, because many servers define dozens of tools.

## Limits

- Tool lists change between versions. The data is a snapshot of the default branch.
- "No advisory listed" is not proof of safety.
- Advisory tables show up to 12 rows per page, highest severity first. The JSON keeps all of them.
- Advisory counts come from GitHub and OSV and can change after the date above.

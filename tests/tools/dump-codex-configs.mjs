// Prints every Codex generator combination as JSON, for the Python TOML test.
import { loadTool } from "./load.mjs";
const X = loadTool("codex-config-gen.js", "PTSCodexConfigGen");
const out = { keys: X.KEYS, cases: [] };
for (const sandbox of ["workspace-write", "read-only"])
  for (const approval of ["on-request", "never"])
    for (const network of ["off", "allowlist", "open"])
      for (const web of ["cached", "disabled", "live"])
        for (const envFilter of [true, false])
          for (const rules of [["forbidden", "forbidden", "forbidden"], ["prompt", "none", "forbidden"], ["none", "none", "none"]])
            for (const presets of [[], ["github", "npm", "crates"]]) {
              const o = { sandbox, approval, network, web, envFilter, curl: rules[0], rm: rules[1], push: rules[2], presets, customHosts: presets.length ? "*.internal.example.com\n**.example.org" : "" };
              const r = X.generate(o);
              out.cases.push({ o: JSON.parse(JSON.stringify(o)), toml: r.toml, tomlPlain: r.tomlPlain, rules: r.rules, rulesPlain: r.rulesPlain, errors: r.errors, warnings: r.warnings, commit: r.commit });
            }
console.log(JSON.stringify(out));

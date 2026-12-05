// Loads a browser tool script into a bare context (no document), so only the logic runs.
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));

export function loadTool(file, exportName) {
  const src = readFileSync(join(here, "../../site/static/js/tools", file), "utf8");
  const sandbox = {};
  sandbox.globalThis = sandbox;
  runInNewContext(src, sandbox, { filename: file });
  return sandbox[exportName];
}

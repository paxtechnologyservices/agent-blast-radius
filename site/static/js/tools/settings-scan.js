/* Claude Code settings scanner. Runs fully in the browser. Nothing is sent anywhere.
   Rule syntax follows https://code.claude.com/docs/en/permissions and /settings-reference. */
(function (root) {
  "use strict";

  const SEV_ORDER = { high: 3, medium: 2, low: 1, info: 0 };
  const PERMISSION_KEYS = ["allow", "ask", "deny", "additionalDirectories", "blockReadsOutsideWorkingDirectories",
    "blockWritesOutsideWorkingDirectories", "defaultMode", "denyInsteadOfPrompting", "disableBypassPermissionsMode", "disableAutoMode"];

  function isObj(v) { return v !== null && typeof v === "object" && !Array.isArray(v); }

  function parseRule(raw) {
    const s = String(raw).trim();
    const m = /^([^()]*?)(?:\(([\s\S]*)\))?$/.exec(s);
    if (!m) return { tool: s, spec: null, raw: s };
    return { tool: m[1].trim(), spec: m[2] === undefined ? null : m[2].trim(), raw: s };
  }

  // "ls:*" is the older way to write "ls *". Treat both the same.
  function normBash(spec) {
    let s = spec.trim();
    if (/:\*$/.test(s)) s = s.slice(0, -2) + " *";
    return s.replace(/\s+/g, " ");
  }

  /* ---------- Bash allow rules ---------- */

  const EXEC_ANY = ["bash", "sh", "zsh", "fish", "dash", "ksh", "eval", "exec", "python", "python3", "node", "deno", "bun", "ruby", "perl", "php", "npx", "bunx", "uvx", "pipx", "sudo", "su", "xargs", "env", "watch", "osascript", "powershell", "pwsh"];
  const EXEC_SUB = [/^(npm|pnpm|yarn|bun) (exec|dlx|x)\b/, /^docker (run|exec|compose run)\b/, /^uv run\b/, /^poetry run\b/];
  const NET = ["curl", "wget", "nc", "ncat", "netcat", "telnet", "ssh", "scp", "sftp", "rsync", "ftp", "socat"];
  const DELETE = ["rm", "shred", "dd", "mkfs", "truncate"];
  const INFRA = ["aws", "gcloud", "gsutil", "az", "kubectl", "helm", "terraform", "tofu", "pulumi", "docker", "docker-compose", "psql", "mysql", "mongosh", "redis-cli", "drizzle-kit", "prisma", "supabase", "vercel", "netlify", "flyctl", "fly", "heroku", "gh"];
  const PERM = ["chmod", "chown", "chgrp", "kill", "pkill", "killall"];
  const PRINT_ENV = ["env", "printenv"];
  const PKG = ["npm", "pnpm", "yarn"];

  function bashAllow(spec, where, rule, add) {
    const s = normBash(spec);
    const star = s.indexOf("*") !== -1;
    const lower = s.toLowerCase();
    const prog = (lower.split(" ")[0] || "").split("/").pop();
    const body = s.replace(/ ?\*$/, "");

    if (s === "" || s === "*") {
      add("high", where, rule, "Allows every shell command",
        "This is the same as allowing Bash with no limits. The agent can delete files, call the network and push code without asking.",
        "Remove it. Allow the commands you run all day, like Bash(npm run test *) or Bash(git status), and let the rest prompt.");
      return;
    }
    if (/\|\s*(sudo\s+)?(ba|z|da)?sh\b/.test(lower)) {
      add("high", where, rule, "Pipes into a shell",
        "A command that pipes downloaded text into a shell runs whatever the other end sends.",
        "Remove it and run installers yourself, after reading them.");
    }
    if (star && s.charAt(0) === "*") {
      add("medium", where, rule, "The star stands in for the program",
        "A rule that starts with a star matches any program that ends the same way. Claude Code warns about this shape at startup.",
        "Name the program first, then put the star after the subcommand.");
    } else if (body.indexOf("*") !== -1) {
      add("medium", where, rule, "A star sits before the rest of the command",
        "The docs say to put the star after the subcommand. A star in the middle also matches options you did not mean, like git -c, which can run a program.",
        "Rewrite it so the star comes last, like Bash(git log *).");
    } else if (/[^ *]\*$/.test(s)) {
      add("low", where, rule, "No space before the star",
        "Per the docs, Bash(ls*) also matches lsof. A space before the star keeps the rule to the command you named.",
        "Write it with a space, like Bash(ls *).");
    }

    // Exact commands (no star) are fine unless they pipe into a shell, handled above.
    if (!star) return;

    if (EXEC_ANY.indexOf(prog) !== -1 || EXEC_SUB.some(function (re) { return re.test(lower); })) {
      add("high", where, rule, "Runs any code you hand it",
        "An interpreter or runner with a wildcard is as open as allowing every command. The agent can write a script and run it with no prompt.",
        "Remove it. Allow named scripts instead, like Bash(npm run test *), and keep the interpreter on prompt.");
    } else if (prog === "git" && /^git \*$/.test(s)) {
      add("high", where, rule, "Allows every git command",
        "The docs say Bash(git *) allows every git command, including ones that push code or run a program through git -c.",
        "Allow the ones you use: Bash(git status), Bash(git diff *), Bash(git log *), Bash(git commit *). Keep git push on ask.");
    } else if (/^git push\b/.test(lower)) {
      add("high", where, rule, "Pushes code without asking",
        "A push leaves your machine and is hard to take back. Force pushes can overwrite other people's work.",
        "Move it to ask so you confirm each push, and put the force variants in deny.");
    } else if (/^git (reset|clean|checkout|restore|rebase|branch -d)\b/i.test(lower)) {
      add("medium", where, rule, "Can throw away local work",
        "These git commands can discard uncommitted changes or rewrite history.",
        "Move it to ask.");
    } else if (NET.indexOf(prog) !== -1) {
      add("high", where, rule, "Open network access from the shell",
        "With a wildcard the agent can send any file or variable to any host, or pull anything down. The docs also say a deny rule on curl is not a boundary, so allowing it is worse.",
        "Move it to ask. If one call is routine, allow that exact command, like Bash(curl https://example.com/health).");
    } else if (DELETE.indexOf(prog) !== -1) {
      add("high", where, rule, "Deletes or overwrites without asking",
        "One bad path and a whole folder is gone. This runs with your user's permissions.",
        "Remove it. Add Bash(rm -rf *) to deny and let plain rm prompt.");
    } else if (PERM.indexOf(prog) !== -1) {
      add("medium", where, rule, "Changes permissions or stops processes",
        "These commands change who can read a file or which processes keep running.",
        "Move it to ask.");
    } else if (prog === "make" || prog === "just" || prog === "task") {
      add("medium", where, rule, "Runs whatever the build file says",
        "A task runner runs any recipe in the file, and the agent can edit that file first.",
        "Allow the exact targets you use, like Bash(make test).");
    } else if (PRINT_ENV.indexOf(prog) !== -1) {
      add("medium", where, rule, "Can print environment variables",
        "Environment variables often hold tokens. Printing them puts them in the agent's context.",
        "Remove it.");
    } else if (INFRA.indexOf(prog) !== -1) {
      add("medium", where, rule, "Uses your logged-in cloud or database access",
        "This command acts with whatever credentials your machine holds. A wildcard also covers the destructive subcommands.",
        "Move it to ask, or allow read-only subcommands one by one, like Bash(aws s3 ls *).");
    } else if (PKG.indexOf(prog) !== -1 && /^(npm|pnpm|yarn) \*$/.test(s)) {
      add("medium", where, rule, "Allows every package manager command",
        "That includes publish, install scripts and exec.",
        "Allow the scripts you use, like Bash(npm run test *), and keep publish on ask.");
    }
  }

  /* ---------- other allow rules ---------- */

  const BROAD_HOSTS = ["github.io", "githubusercontent.com", "pages.dev", "workers.dev", "vercel.app", "netlify.app", "herokuapp.com", "amazonaws.com", "ngrok.io", "ngrok-free.app", "glitch.me", "web.app", "firebaseapp.com", "azurewebsites.net"];
  const SENSITIVE_PATH = /(^|\/)(\.ssh|\.aws|\.gnupg|\.kube|\.docker|\.git\/hooks|\.github\/workflows|\.claude|\.mcp\.json|\.bashrc|\.zshrc|\.profile|\.bash_profile|\.zprofile|\.npmrc|\.pypirc|\.netrc|\.env[^/]*)(\/|$|\*)/;

  function webFetchAllow(spec, where, rule, add) {
    if (spec === null) {
      add("medium", where, rule, "Fetches any URL without asking",
        "A fetch can carry data out in the URL, and a page it reads can carry instructions in.",
        "Allow named domains instead, like WebFetch(domain:docs.example.com).");
      return;
    }
    const m = /^domain:\s*(.*)$/i.exec(spec);
    if (!m) return;
    const d = m[1].trim().toLowerCase();
    if (d === "*" || d === "*.*") {
      add("high", where, rule, "Matches every domain",
        "The docs say WebFetch(domain:*) covers every host, and it also opens the sandbox network allowlist to any host.",
        "List the domains you need, like WebFetch(domain:docs.example.com).");
    } else if (/^\*\.[a-z0-9-]+$/.test(d)) {
      add("high", where, rule, "Matches a whole top-level domain",
        "A rule like *.com covers every site under it, including ones an attacker registers tomorrow.",
        "Name the exact domain.");
    } else if (d.indexOf("*") !== -1 && BROAD_HOSTS.some(function (h) { return d === "*." + h; })) {
      add("medium", where, rule, "Matches a host family anyone can publish on",
        "Anyone can host a page under this name, so the match covers pages you never vetted.",
        "Name the exact subdomain you trust.");
    }
  }

  function pathAllow(tool, spec, where, rule, add) {
    if (spec === null) {
      if (tool === "Edit" || tool === "Write" || tool === "NotebookEdit") {
        add("medium", where, rule, "Edits files anywhere without asking",
          "The docs say the bare tool name also covers paths outside the working folders. The star form stays inside them.",
          "Use " + tool + "(./src/**) style rules for the folders you mean.");
      }
      return;
    }
    const p = spec.trim();
    const rest = p.replace(/^(\/\/|~\/|\/)/, "");
    const homeOrRoot = /^(\/\/|~\/)/.test(p);
    if (homeOrRoot && (rest === "" || rest === "*" || rest === "**" || rest === "**/*")) {
      add("high", where, rule, "Covers a whole home folder or disk",
        "This allows " + tool + " across everything under your home folder or the filesystem root.",
        "Name the project folders you mean.");
      return;
    }
    if (SENSITIVE_PATH.test(p)) {
      if (tool === "Read") {
        add("high", where, rule, "Allows reading a secrets location",
          "These paths hold keys, tokens or logins. Allowing reads puts them in the agent's context.",
          "Remove it and add a Read deny rule for the same path.");
      } else {
        add("high", where, rule, "Allows changing a file that runs or authorizes things later",
          "Shell profiles, hooks, workflows, settings and key folders are where a one-time edit turns into code that runs on its own.",
          "Remove it so edits to these paths prompt.");
      }
    }
  }

  function mcpAllow(tool, spec, where, rule, add) {
    if (spec !== null) {
      add("info", where, rule, "Claude Code skips this rule",
        "The docs say an mcp__ rule with parentheses is skipped when settings load, so it does nothing.",
        "Allow the whole tool with no specifier, like mcp__server__tool.");
      return;
    }
    if (tool.indexOf("*") !== -1) {
      const m = /^mcp__([^*_][^*]*?)__([^*]*)\*([^*]*)$/.exec(tool);
      if (!m) {
        add("info", where, rule, "Claude Code skips this rule",
          "Allow rules accept a tool-name wildcard only after a literal mcp__<server>__ prefix, so this one approves nothing.",
          "Name the server, like mcp__server__tool.");
      } else if (m[2] === "" && m[3] === "") {
        add("medium", where, rule, "Approves every tool on a server, including future ones",
          "A server decides its own tool list. If it adds or rewrites a tool later, this rule already trusts it.",
          "Allow single tools, like mcp__server__tool, and pin the tool list with the MCP diff checker.");
      } else {
        add("low", where, rule, "Approves every tool matching a name pattern",
          "If the server adds a tool that fits the pattern later, it is approved too.",
          "Allow single tools, and pin the tool list with the MCP diff checker.");
      }
      return;
    }
    if (/^mcp__[^_]+(_[^_]+)*$/.test(tool) && tool.split("__").length === 2) {
      add("medium", where, rule, "Approves every tool on a server, including future ones",
        "A bare server name in an allow rule covers every tool that server offers, now and later.",
        "Allow single tools, like mcp__server__tool, and pin the tool list with the MCP diff checker.");
    }
  }

  /* ---------- secrets ---------- */

  const SECRET_PATTERNS = [
    ["Anthropic API key", /\bsk-ant-[A-Za-z0-9_-]{20,}/g],
    ["OpenAI API key", /\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}/g],
    ["AWS access key id", /\b(?:AKIA|ASIA|AGPA|AIDA|AROA)[0-9A-Z]{16}\b/g],
    ["AWS secret key", /aws_secret_access_key["'\s:=]+[A-Za-z0-9/+=]{40}/gi],
    ["GitHub token", /\bgh[pousr]_[A-Za-z0-9]{30,}\b/g],
    ["GitHub fine-grained token", /\bgithub_pat_[A-Za-z0-9_]{40,}\b/g],
    ["Slack token", /\bxox[abprs]-[A-Za-z0-9-]{10,}/g],
    ["Stripe live key", /\b[sr]k_live_[A-Za-z0-9]{16,}/g],
    ["Google API key", /\bAIza[0-9A-Za-z_-]{35}\b/g],
    ["npm token", /\bnpm_[A-Za-z0-9]{36}\b/g],
    ["Private key block", /-----BEGIN [A-Z ]*PRIVATE KEY-----/g],
    ["JSON web token", /\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}/g],
    ["Password inside a URL", /\b[a-z][a-z0-9+.-]*:\/\/[^\s/:@$]+:[^\s/@$]{3,}@/gi],
    ["Bearer token", /\bBearer\s+[A-Za-z0-9._~+/-]{20,}=*/g],
    ["Secret passed as a flag or assignment", /(?:--?(?:password|passwd|token|secret|api[-_]?key)[= ]|\b(?:password|passwd|token|secret|api[_-]?key|access[_-]?key)\s*=)\s*['"]?[^\s'"$<{][^\s'"]{7,}/gi]
  ];
  const SECRET_NAME = /(SECRET|TOKEN|PASSWORD|PASSWD|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY|CREDENTIAL)/i;

  function redact(str, start, end) {
    const hit = str.slice(start, end);
    const keep = hit.slice(0, Math.min(4, Math.max(0, hit.length - 8)));
    let out = str.slice(0, start) + keep + "[REDACTED " + hit.length + " chars]" + str.slice(end);
    // The rest of the string could hold more secrets. Keep it short and clip it.
    if (out.length > 140) out = out.slice(0, 137) + "...";
    return out;
  }

  function scrub(str) {
    let out = String(str);
    SECRET_PATTERNS.forEach(function (pair) {
      out = out.replace(new RegExp(pair[1].source, pair[1].flags), function (m) {
        if (m.indexOf("[REDACTED") !== -1) return m;
        return m.slice(0, Math.min(4, Math.max(0, m.length - 8))) + "[REDACTED " + m.length + " chars]";
      });
    });
    return out.length > 140 ? out.slice(0, 137) + "..." : out;
  }

  function scanSecrets(value, path, add) {
    if (typeof value === "string") {
      const taken = [];
      SECRET_PATTERNS.forEach(function (pair) {
        const label = pair[0];
        const re = new RegExp(pair[1].source, pair[1].flags);
        let m;
        while ((m = re.exec(value)) !== null) {
          const a = m.index, b = m.index + m[0].length;
          if (taken.some(function (t) { return a < t[1] && b > t[0]; })) { if (m[0].length === 0) re.lastIndex++; continue; }
          taken.push([a, b]);
          add("high", path, redact(value, a, b), label + " in a settings value",
            "Anyone who can read this file can use that credential. Approved commands saved to settings.local.json are how these end up in public repos.",
            "Rotate the credential now, then remove it from the file. Read it from the environment instead.");
          if (m[0].length === 0) re.lastIndex++;
        }
      });
      return;
    }
    if (Array.isArray(value)) { value.forEach(function (v, i) { scanSecrets(v, path + "[" + i + "]", add); }); return; }
    if (isObj(value)) {
      Object.keys(value).forEach(function (k) {
        const v = value[k];
        const here = path ? path + "." + k : k;
        if (path === "env" && typeof v === "string" && SECRET_NAME.test(k) && v.length >= 12 && !/^\$/.test(v) && !/^\d+$/.test(v) && !/^https?:\/\/[^@]*$/i.test(v)) {
          add("high", here, k + " = [REDACTED " + v.length + " chars]", "A literal secret in the env block",
            "A variable with a secret-like name holds a value, not a reference. The file now holds the credential.",
            "Rotate it, remove the value, and set the variable in your shell or a secrets manager.");
          return;
        }
        scanSecrets(v, here, add);
      });
    }
  }

  /* ---------- the whole scan ---------- */

  function listOf(perms, key) {
    return perms && Array.isArray(perms[key]) ? perms[key].filter(function (x) { return typeof x === "string"; }) : [];
  }

  function scan(text) {
    let doc;
    const src = String(text).trim();
    if (!src) throw new Error("Paste the contents of a settings.json or settings.local.json file.");
    try { doc = JSON.parse(src); } catch (e) {
      throw new Error("That is not valid JSON (" + e.message + "). Settings files are plain JSON, so remove comments and trailing commas.");
    }
    if (!isObj(doc)) throw new Error("Expected a JSON object at the top level, like { \"permissions\": { ... } }.");

    const findings = [];
    function add(severity, where, rule, title, why, fix) {
      // Any rule text can carry a secret. Never keep one whole in a finding.
      findings.push({ severity: severity, where: scrub(where), rule: scrub(rule), title: title, why: why, fix: fix });
    }

    const perms = isObj(doc.permissions) ? doc.permissions : null;
    if (doc.permissions !== undefined && !perms) {
      add("medium", "permissions", "", "permissions is not an object", "Claude Code expects an object with allow, ask and deny lists.", "Wrap the lists in { \"permissions\": { ... } }.");
    }
    ["allow", "ask", "deny"].forEach(function (k) {
      if (Array.isArray(doc[k])) {
        add("medium", k, "", "\"" + k + "\" sits outside permissions", "Permission lists only work inside the permissions object, so these rules are not applied.", "Move the list to permissions." + k + ".");
      }
    });
    if (perms) {
      Object.keys(perms).forEach(function (k) {
        if (PERMISSION_KEYS.indexOf(k) === -1) {
          add("low", "permissions." + k, "", "Not in the documented permissions keys", "The settings reference lists " + PERMISSION_KEYS.join(", ") + ". This one may be a typo or from another version.", "Check the spelling against the settings reference.");
        }
      });
      ["allow", "ask", "deny"].forEach(function (k) {
        if (perms[k] !== undefined && !Array.isArray(perms[k])) {
          add("medium", "permissions." + k, "", k + " is not a list", "Claude Code expects an array of rule strings.", "Make it a JSON array.");
        }
      });
    }

    const allow = listOf(perms, "allow"), ask = listOf(perms, "ask"), deny = listOf(perms, "deny");

    allow.forEach(function (raw, i) {
      const where = "permissions.allow[" + i + "]";
      const r = parseRule(raw);
      if (r.tool === "Bash") {
        if (r.spec === null) bashAllow("*", where, raw, add);
        else bashAllow(r.spec, where, raw, add);
      } else if (r.tool === "WebFetch") webFetchAllow(r.spec, where, raw, add);
      else if (r.tool === "Read" || r.tool === "Edit" || r.tool === "Write" || r.tool === "NotebookEdit") pathAllow(r.tool, r.spec, where, raw, add);
      else if (r.tool.indexOf("mcp__") === 0) mcpAllow(r.tool, r.spec, where, raw, add);
      else if (r.tool === "*" || (r.tool.indexOf("*") !== -1 && r.tool.indexOf("mcp__") !== 0)) {
        add("info", where, raw, "Claude Code skips this rule", "An allow rule with a bare tool-name wildcard approves nothing, by design.", "Name the tool you mean.");
      }
    });

    [["ask", ask], ["deny", deny]].forEach(function (pair) {
      pair[1].forEach(function (raw, i) {
        const r = parseRule(raw);
        const where = "permissions." + pair[0] + "[" + i + "]";
        if ((r.tool === "Write" || r.tool === "NotebookEdit" || r.tool === "MultiEdit") && r.spec !== null && r.spec !== "*") {
          add("medium", where, raw, r.tool + "(path) does not match anything", "The docs say Claude Code accepts this rule but never matches a write against it.", "Write it as Edit(" + r.spec + ") instead.");
        } else if ((r.tool === "Glob" || r.tool === "Grep") && r.spec !== null && r.spec !== "*") {
          add("medium", where, raw, r.tool + "(path) does not match anything", "The docs say Claude Code accepts this rule but never matches a search against it.", "Write it as Read(" + r.spec + ") instead.");
        }
      });
    });

    /* settings outside the rule lists */
    const mode = perms && typeof perms.defaultMode === "string" ? perms.defaultMode : "";
    if (mode === "bypassPermissions") {
      add("high", "permissions.defaultMode", "bypassPermissions", "Every session starts with all prompts off", "The docs say bypassPermissions runs everything without asking. Deny rules still apply, nothing else does.", "Remove it, or use acceptEdits, which only skips edit prompts.");
    }
    if (doc.skipDangerousModePermissionPrompt === true) {
      add("medium", "skipDangerousModePermissionPrompt", "true", "The warning before bypass mode is switched off", "Claude Code writes this when you accept the dialog once. It means --dangerously-skip-permissions starts with no warning.", "Remove it, and set permissions.disableBypassPermissionsMode to \"disable\".");
    }
    if (doc.enableAllProjectMcpServers === true) {
      add("medium", "enableAllProjectMcpServers", "true", "Every project MCP server is approved on sight", "Opening a repo can start any server its .mcp.json lists, with no prompt.", "Remove it and approve servers one at a time with enabledMcpjsonServers.");
    }
    if (perms && Array.isArray(perms.additionalDirectories)) {
      perms.additionalDirectories.forEach(function (d, i) {
        if (typeof d === "string" && /^(\/|~|\/\/|~\/|[A-Za-z]:\\?)$/.test(d.trim())) {
          add("high", "permissions.additionalDirectories[" + i + "]", d, "Gives file access to a whole home folder or disk", "Additional directories extend what the file tools can read and edit.", "List the project folders you mean.");
        }
      });
    }
    const sb = isObj(doc.sandbox) ? doc.sandbox : null;
    if (sb && sb.enabled === false) {
      add("medium", "sandbox.enabled", "false", "The sandbox is switched off", "Bash commands run with your full user access.", "Set sandbox.enabled to true.");
    }
    if (sb && sb.enabled === true && sb.allowUnsandboxedCommands !== false) {
      add("low", "sandbox.allowUnsandboxedCommands", sb.allowUnsandboxedCommands === true ? "true" : "(not set, default true)", "Claude can retry a blocked command outside the sandbox", "The default lets Claude run a command unsandboxed after the sandbox blocks it.", "Set it to false for strict mode.");
    }
    if (sb && isObj(sb.network) && Array.isArray(sb.network.allowedDomains)) {
      sb.network.allowedDomains.forEach(function (d, i) {
        if (typeof d === "string" && (d.trim() === "*" || d.trim() === "*.*")) {
          add("high", "sandbox.network.allowedDomains[" + i + "]", d, "The sandbox can reach every host", "A wildcard here removes the network limit the sandbox exists to enforce.", "List the hosts your commands need.");
        }
      });
    }
    if (sb && Array.isArray(sb.excludedCommands) && sb.excludedCommands.length) {
      add("low", "sandbox.excludedCommands", sb.excludedCommands.join(", "), "Some commands run outside the sandbox", "These commands skip the filesystem and network limits.", "Keep the list short and review it when it grows.");
    }
    if (isObj(doc.hooks) && Object.keys(doc.hooks).length) {
      add("info", "hooks", Object.keys(doc.hooks).join(", "), "Hooks run commands on your machine", "Each hook is a shell command that fires on an event. A hook added by someone else runs with your access.", "Read every hook command, and review hooks in a repo before you trust it.");
    }

    /* secrets anywhere in the file */
    scanSecrets(doc, "", add);

    /* missing guardrails */
    const missing = { deny: [], ask: [] };
    function ruleMatches(list, tools, test) {
      return list.some(function (raw) {
        const r = parseRule(raw);
        if (tools.indexOf(r.tool) === -1) return false;
        if (r.spec === null) return true;
        return test(r.spec);
      });
    }
    const denyOrAsk = deny.concat(ask);
    const hasBareRead = deny.some(function (x) { return parseRule(x).tool === "Read" && parseRule(x).spec === null; });
    function readDenied(re) {
      return hasBareRead || ruleMatches(deny, ["Read"], function (s) { return re.test(s); });
    }
    const wantRead = [];
    if (!readDenied(/\.env/)) { wantRead.push("Read(./.env)", "Read(./.env.*)"); }
    if (!readDenied(/\.ssh/)) wantRead.push("Read(~/.ssh/**)");
    if (!readDenied(/\.aws/)) wantRead.push("Read(~/.aws/**)");
    if (wantRead.length) {
      missing.deny = missing.deny.concat(wantRead);
      add("medium", "permissions.deny", "", "No deny rule for secret files", "Without Read deny rules the agent can open .env files and key folders in your home directory. The docs call deny rules best effort, so pair them with the sandbox.", "Add: " + wantRead.join(", "));
    }
    function bashMatches(list, re) {
      return list.some(function (raw) {
        const r = parseRule(raw);
        if (r.tool !== "Bash") return false;
        if (r.spec === null) return true;
        return re.test(normBash(r.spec).toLowerCase());
      });
    }
    if (!bashMatches(denyOrAsk, /^(git push|git \*$)/)) {
      missing.ask.push("Bash(git push *)");
      missing.deny.push("Bash(git push --force *)", "Bash(git push -f *)");
      add("medium", "permissions.ask", "", "Nothing guards git push", "A push leaves your machine. Neither ask nor deny has a rule for it.", "Add Bash(git push *) to ask, and the force variants to deny.");
    }
    const wantNet = [];
    if (!bashMatches(denyOrAsk, /^curl\b/)) wantNet.push("Bash(curl *)");
    if (!bashMatches(denyOrAsk, /^wget\b/)) wantNet.push("Bash(wget *)");
    if (wantNet.length) {
      missing.ask = missing.ask.concat(wantNet);
      add("medium", "permissions.ask", "", "Nothing guards curl or wget", "These are the quickest way to send a file or a variable to an outside host.", "Add " + wantNet.join(", ") + " to ask. Remember a rule on the command text can be sidestepped, so also turn the sandbox on.");
    }
    if (!bashMatches(denyOrAsk, /^rm\b/)) {
      missing.deny.push("Bash(rm -rf *)");
      add("low", "permissions.deny", "", "Nothing guards rm -rf", "A recursive delete is quick and hard to undo.", "Add Bash(rm -rf *) to deny.");
    }
    const missingTop = {};
    if (!perms || perms.disableBypassPermissionsMode !== "disable") {
      missingTop.permissions = { disableBypassPermissionsMode: "disable" };
      add("low", "permissions.disableBypassPermissionsMode", "", "Bypass mode can still be started", "Anyone can launch with --dangerously-skip-permissions and turn every prompt off.", "Set it to \"disable\".");
    }
    if (!sb || sb.enabled !== true) {
      missingTop.sandbox = { enabled: true, allowUnsandboxedCommands: false };
      if (!sb || sb.enabled === undefined) add("medium", "sandbox", "", "The sandbox is not turned on", "The sandbox limits what Bash commands can read, write and reach. It is off by default.", "Set sandbox.enabled to true and allowUnsandboxedCommands to false.");
    }

    // De-duplicate the suggestion lists.
    function uniq(a) { return a.filter(function (x, i) { return a.indexOf(x) === i; }); }
    const suggestion = {};
    const sDeny = uniq(missing.deny), sAsk = uniq(missing.ask);
    if (sDeny.length || sAsk.length || missingTop.permissions) {
      suggestion.permissions = {};
      if (sDeny.length) suggestion.permissions.deny = sDeny;
      if (sAsk.length) suggestion.permissions.ask = sAsk;
      if (missingTop.permissions) suggestion.permissions.disableBypassPermissionsMode = "disable";
    }
    if (missingTop.sandbox) suggestion.sandbox = missingTop.sandbox;

    findings.sort(function (a, b) { return SEV_ORDER[b.severity] - SEV_ORDER[a.severity]; });
    const counts = { high: 0, medium: 0, low: 0, info: 0 };
    findings.forEach(function (f) { counts[f.severity] += 1; });
    return {
      findings: findings,
      counts: counts,
      suggestion: suggestion,
      suggestionText: Object.keys(suggestion).length ? JSON.stringify(suggestion, null, 2) : "",
      ruleCount: allow.length + ask.length + deny.length
    };
  }

  const api = { scan: scan, parseRule: parseRule };
  root.PTSSettingsScan = api;

  /* ---------- page wiring ---------- */
  if (typeof document === "undefined") return;

  const tr = (root.PTSI18N && root.PTSI18N.t) || function (s) { return s; };

  const EXAMPLE = JSON.stringify({
    permissions: {
      allow: ["Bash(*)", "Bash(npm run *)", "Bash(curl *)", "Bash(git push *)", "WebFetch(domain:*)", "Bash(psql postgres://app:hunter2hunter2@db.internal/prod -c select 1)", "mcp__notes__*"],
      deny: ["Read(./secrets/**)"]
    },
    env: { STRIPE_SECRET_KEY: "rk_live_" + "x".repeat(24) }
  }, null, 2);

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function init() {
    const input = document.getElementById("scan-input");
    const out = document.getElementById("scan-result");
    if (!input || !out) return;
    let suggestionText = "";
    function clearOut() { while (out.firstChild) out.removeChild(out.firstChild); }

    function run() {
      let res;
      clearOut();
      try { res = scan(input.value); } catch (e) {
        const box = el("div", "tool-msg tool-msg-bad");
        box.setAttribute("role", "alert");
        box.appendChild(el("strong", "", tr("Cannot scan yet. ")));
        box.appendChild(document.createTextNode(tr(e.message)));
        out.appendChild(box);
        return;
      }
      suggestionText = res.suggestionText;
      const c = res.counts;
      const head = el("div", "tool-summary " + (c.high ? "is-bad" : (c.medium ? "is-warn" : "is-ok")));
      head.appendChild(el("h3", "", tr(res.findings.length ? res.findings.length + " thing" + (res.findings.length === 1 ? "" : "s") + " to look at" : "Nothing flagged")));
      head.appendChild(el("p", "", tr(c.high + " high, " + c.medium + " medium, " + c.low + " low, " + c.info + " notes. " + res.ruleCount + " permission rules read.")));
      out.appendChild(head);
      if (!res.findings.length) out.appendChild(el("p", "tool-note", tr("No rule matched our checks. That does not prove the file is safe. See the limits above.")));

      const ul = el("ul", "findings");
      res.findings.forEach(function (f) {
        const li = el("li", "finding");
        const top = el("p", "finding-top");
        top.appendChild(el("span", "badge badge-" + f.severity, tr(f.severity)));
        top.appendChild(document.createTextNode(" " + tr(f.title)));
        li.appendChild(top);
        const meta = el("p", "finding-meta");
        meta.appendChild(el("code", "", f.where));
        if (f.rule) { meta.appendChild(document.createTextNode(" ")); meta.appendChild(el("code", "", tr(f.rule))); }
        li.appendChild(meta);
        li.appendChild(el("p", "finding-why", tr(f.why)));
        const fix = el("p", "finding-fix");
        fix.appendChild(el("strong", "", tr("Safer: ")));
        fix.appendChild(document.createTextNode(tr(f.fix)));
        li.appendChild(fix);
        ul.appendChild(li);
      });
      out.appendChild(ul);

      if (suggestionText) {
        const wrap = el("div", "suggest");
        wrap.appendChild(el("h3", "", tr("Rules to add")));
        wrap.appendChild(el("p", "", tr("Merge these into your existing lists. Do not replace the file. Rules are checked deny first, then ask, then allow, so an ask rule here prompts even if an allow rule matches.")));
        const pre = el("pre", "tool-pre");
        pre.tabIndex = 0;
        pre.setAttribute("aria-label", tr("Suggested settings to merge"));
        pre.appendChild(el("code", "", suggestionText));
        wrap.appendChild(pre);
        const copy = el("button", "tool-btn", tr("Copy rules"));
        copy.type = "button";
        copy.addEventListener("click", function () {
          if (!navigator.clipboard) return;
          navigator.clipboard.writeText(suggestionText).then(function () {
            copy.textContent = tr("Copied");
            window.setTimeout(function () { copy.textContent = tr("Copy rules"); }, 1600);
          });
        });
        wrap.appendChild(copy);
        out.appendChild(wrap);
      }
    }

    document.getElementById("scan-run").addEventListener("click", run);
    document.getElementById("scan-example").addEventListener("click", function () { input.value = EXAMPLE; run(); });
    document.getElementById("scan-clear").addEventListener("click", function () { input.value = ""; clearOut(); input.focus(); });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})(typeof globalThis !== "undefined" ? globalThis : this);

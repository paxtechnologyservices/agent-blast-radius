"""TOML and rules-file validity for the Codex generator. Run from the repo root:
python3 -m unittest discover -s tests/tools -p "test_*.py"
"""
import ast
import json
import re
import shutil
import subprocess
import tomllib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

SANDBOX = {"read-only", "workspace-write"}
APPROVAL = {"on-request", "never"}
WEB = {"cached", "disabled", "live"}
LEAF_MAPS = {"features.network_proxy.domains", "shell_environment_policy.filters"}


def flatten(d, prefix=""):
    for k, v in d.items():
        p = f"{prefix}.{k}" if prefix else k
        if isinstance(v, dict) and p not in LEAF_MAPS:
            yield from flatten(v, p)
        else:
            yield p, v


@unittest.skipUnless(shutil.which("node"), "node is needed to run the generator")
class CodexGeneratorOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = subprocess.run(["node", str(HERE / "dump-codex-configs.mjs")], check=True, capture_output=True, text=True).stdout
        cls.data = json.loads(raw)
        cls.keys = set(cls.data["keys"])

    def valid_cases(self):
        return [c for c in self.data["cases"] if not c["errors"]]

    def test_enough_cases(self):
        self.assertGreater(len(self.data["cases"]), 400)
        self.assertGreater(len(self.valid_cases()), 300)

    def test_toml_parses_with_and_without_header(self):
        for c in self.valid_cases():
            with self.subTest(c["o"]):
                full = tomllib.loads(c["toml"])
                plain = tomllib.loads(c["tomlPlain"])
                self.assertEqual(full, plain, "the header is only comments")

    def test_only_verified_keys_and_allowed_values(self):
        for c in self.valid_cases():
            with self.subTest(c["o"]):
                doc = tomllib.loads(c["tomlPlain"])
                flat = dict(flatten(doc))
                for k in flat:
                    self.assertIn(k, self.keys, f"unverified key {k}")
                self.assertIn(doc["sandbox_mode"], SANDBOX)
                self.assertIn(doc["approval_policy"], APPROVAL)
                self.assertNotEqual(doc["approval_policy"], "untrusted")
                self.assertIn(doc["web_search"], WEB)

    def test_network_settings_are_consistent(self):
        for c in self.valid_cases():
            with self.subTest(c["o"]):
                doc = tomllib.loads(c["tomlPlain"])
                ww = doc["sandbox_mode"] == "workspace-write"
                net = doc.get("sandbox_workspace_write", {}).get("network_access")
                proxy = doc.get("features", {}).get("network_proxy")
                if not ww:
                    self.assertNotIn("sandbox_workspace_write", doc)
                    self.assertIsNone(proxy)
                    continue
                self.assertEqual(net, c["o"]["network"] != "off")
                if c["o"]["network"] == "allowlist":
                    self.assertTrue(proxy["enabled"])
                    self.assertTrue(proxy["domains"])
                    self.assertTrue(all(v == "allow" for v in proxy["domains"].values()))
                    self.assertNotIn("*", proxy["domains"])
                else:
                    self.assertIsNone(proxy)

    def test_allowlist_without_hosts_is_an_error(self):
        bad = [c for c in self.data["cases"] if c["o"]["network"] == "allowlist" and c["o"]["sandbox"] == "workspace-write" and not c["o"]["presets"]]
        self.assertTrue(bad)
        for c in bad:
            self.assertTrue(any("at least one host" in e for e in c["errors"]))

    def test_env_filter(self):
        for c in self.valid_cases():
            doc = tomllib.loads(c["tomlPlain"])
            pol = doc.get("shell_environment_policy")
            if c["o"]["envFilter"]:
                self.assertEqual(pol["inherit"], "core")
                self.assertIs(pol["ignore_default_excludes"], False)
                self.assertTrue(all(v == "exclude" for v in pol["filters"].values()))
            else:
                self.assertIsNone(pol)

    def test_header_carries_the_link_back(self):
        for c in self.valid_cases():
            self.assertRegex(c["toml"], r"^# Codex config\.toml\n# Generated with PTS agent config generator: https://agents\.paxtechnologyservices\.com/tools/codex-config-generator/\?utm_source=generated&utm_medium=toml-header&utm_campaign=codex-config-generator\n")
            self.assertNotIn("Generated with", c["tomlPlain"])
            if c["rules"]:
                self.assertIn("utm_medium=rules-header", c["rules"])
            self.assertIn("utm_medium=commit", c["commit"])

    def test_rules_file_is_valid_starlark_shaped_python(self):
        seen = 0
        for c in self.valid_cases():
            if not c["rules"]:
                self.assertEqual(c["o"]["curl"] + c["o"]["rm"] + c["o"]["push"], "nonenonenone")
                continue
            with self.subTest(c["o"]):
                tree = ast.parse(c["rules"])
                calls = [n.value for n in tree.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)]
                self.assertTrue(calls)
                for call in calls:
                    self.assertEqual(call.func.id, "prefix_rule")
                    kw = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
                    self.assertTrue(set(kw) <= {"pattern", "decision", "justification", "match", "not_match"})
                    self.assertIn(kw["decision"], {"forbidden", "prompt"})
                    self.assertTrue(kw["justification"].strip())
                    self.assertTrue(kw["pattern"])
                    # every "match" example must start with the pattern's first word
                    for m in kw["match"]:
                        self.assertTrue(m.split()[0] == kw["pattern"][0])
                    seen += 1
        self.assertGreater(seen, 100)

    def test_rules_follow_choices(self):
        for c in self.valid_cases():
            o = c["o"]
            decisions = re.findall(r'pattern = (\[.*\]),\n    decision = "(\w+)"', c["rules"])
            got = {p: d for p, d in decisions}
            if o["curl"] != "none":
                self.assertEqual(got['["curl"]'], o["curl"])
                self.assertEqual(got['["wget"]'], o["curl"])
            else:
                self.assertNotIn('["curl"]', got)
            if o["push"] != "none":
                self.assertEqual(got['["git", "push"]'], o["push"])
            if o["rm"] != "none":
                self.assertEqual(got['["rm", ["-rf", "-fr"]]'], o["rm"])


if __name__ == "__main__":
    unittest.main()

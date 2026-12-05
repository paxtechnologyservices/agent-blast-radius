#!/usr/bin/env python3
"""Tests for btc_script_type.py, including the verified article vectors."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

from btc_script_type import (  # noqa: E402
    EXIT_ERROR,
    EXIT_OK,
    classify,
    run,
)

# Verified vectors from the 2026-12-05 article and Bitcoin / BIP sources.
VERIFIED = {
    # genesis block coinbase output (real, from the chain)
    "4104678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5fac": (
        "p2pk (uncompressed)",
        True,
    ),
    # hash160 of the genesis address 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa
    "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac": ("p2pkh", False),
    # BIP173 vector BC1QW508D6QEJXTDG4Y5R3ZARVARY0C5XW7KV8F3T4
    "0014751e76e8199196d454941c45d1b3a323f1433bd6": ("p2wpkh", False),
    # BIP350 vector bc1p0xlxvlhemja6c4dqv22uapctqupfhlxm9h8z3k2e72q4k9hcz7vqzk5jj0
    "512079be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798": (
        "p2tr (output key is on-chain)",
        True,
    ),
    # BIP173 P2WSH vector
    "00201863143c14c5166804bd19203356da136c985678cd4d27a1b8c6329604903262": (
        "p2wsh",
        False,
    ),
    "a914" + "11" * 20 + "87": ("p2sh", False),
    "5220" + "00" * 32: ("witness v2 (proposed P2MR in BIP-360; not active)", False),
}


class VectorTest(unittest.TestCase):
    def test_verified_vectors(self):
        for hex_script, expected in VERIFIED.items():
            with self.subTest(hex_script=hex_script):
                self.assertEqual(classify(bytes.fromhex(hex_script)), expected)

    def test_compressed_p2pk(self):
        # 33-byte compressed key starting with 0x02, then OP_CHECKSIG.
        spk = bytes.fromhex("21" + "02" + "ab" * 32 + "ac")
        self.assertEqual(classify(spk), ("p2pk (compressed)", True))

    def test_op_return_and_unknown(self):
        self.assertEqual(classify(bytes.fromhex("6a0b68656c6c6f20776f726c64")), ("op_return (data, unspendable)", False))
        self.assertEqual(classify(b"\x00"), ("nonstandard/unknown", None))


class CliTest(unittest.TestCase):
    def test_json_one_and_many(self):
        p2pkh = "76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac"
        stdout = StringIO()
        with patch("sys.stdout", stdout):
            code = run(["--json", p2pkh])
        self.assertEqual(code, EXIT_OK)
        data = json.loads(stdout.getvalue())
        self.assertEqual(data["type"], "p2pkh")
        self.assertIs(data["pubkey_onchain"], False)

        stdout = StringIO()
        with patch("sys.stdout", stdout):
            code = run(["--json", p2pkh, "0014751e76e8199196d454941c45d1b3a323f1433bd6"])
        self.assertEqual(code, EXIT_OK)
        data = json.loads(stdout.getvalue())
        self.assertEqual(len(data), 2)
        self.assertEqual(data[1]["type"], "p2wpkh")

    def test_file_and_bad_hex(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scripts.txt"
            path.write_text(
                "# comment\n\n76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac\n",
                encoding="utf-8",
            )
            stdout = StringIO()
            with patch("sys.stdout", stdout):
                code = run(["--json", "--file", str(path)])
            self.assertEqual(code, EXIT_OK)
            self.assertEqual(json.loads(stdout.getvalue())["type"], "p2pkh")
        stderr = StringIO()
        with patch("sys.stderr", stderr):
            code = run(["zzzz"])
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("error:", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3
"""Classify a Bitcoin scriptPubKey (hex) and say whether a public key is on-chain.

The shapes follow Solver() in Bitcoin Core's src/script/solver.cpp, plus a
note for witness v2 (proposed P2MR in BIP-360, not an active output type).

Educational only. This is not a wallet, not financial advice, and not a
full script interpreter. Python 3, standard library only.

Examples:
  python3 btc_script_type.py 76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac
  python3 btc_script_type.py --json 0014751e76e8199196d454941c45d1b3a323f1433bd6
  python3 btc_script_type.py --file scripts.txt

Exit codes:
  0  every input was classified
  2  usage error
  3  an input was not valid hex, or a file could not be read
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Iterable

VERSION = "0.2.0"
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_ERROR = 3

OP_DUP, OP_HASH160, OP_EQUAL, OP_EQUALVERIFY, OP_CHECKSIG = 0x76, 0xA9, 0x87, 0x88, 0xAC
OP_RETURN, OP_CHECKMULTISIG = 0x6A, 0xAE

# Human notes keyed by the pubkey-visible flag classify() returns.
VISIBILITY = {
    True: "PUBKEY VISIBLE",
    False: "key hidden until spent",
    None: "unknown",
}


def classify(spk: bytes) -> tuple[str, bool | None]:
    """Return (type_label, pubkey_visible) for a scriptPubKey.

    pubkey_visible is True when a public key (or Taproot output key) is
    already on-chain, False when the key stays hashed until spent, and
    None when the script is not a recognized standard type.
    """
    n = len(spk)
    # P2PK: <33 or 65 byte pubkey> OP_CHECKSIG
    if n == 35 and spk[0] == 33 and spk[-1] == OP_CHECKSIG and spk[1] in (2, 3):
        return "p2pk (compressed)", True
    if n == 67 and spk[0] == 65 and spk[-1] == OP_CHECKSIG and spk[1] == 4:
        return "p2pk (uncompressed)", True
    # P2PKH: OP_DUP OP_HASH160 <20> OP_EQUALVERIFY OP_CHECKSIG
    if n == 25 and spk[:3] == bytes([OP_DUP, OP_HASH160, 20]) and spk[23:] == bytes(
        [OP_EQUALVERIFY, OP_CHECKSIG]
    ):
        return "p2pkh", False
    # P2SH: OP_HASH160 <20> OP_EQUAL
    if n == 23 and spk[:2] == bytes([OP_HASH160, 20]) and spk[-1] == OP_EQUAL:
        return "p2sh", False
    # Segwit: <version opcode> <push 2..40 bytes>
    if 4 <= n <= 42 and spk[0] in [0] + list(range(0x51, 0x61)) and spk[1] == n - 2:
        ver = 0 if spk[0] == 0 else spk[0] - 0x50
        prog = n - 2
        if ver == 0 and prog == 20:
            return "p2wpkh", False
        if ver == 0 and prog == 32:
            return "p2wsh", False
        if ver == 1 and prog == 32:
            return "p2tr (output key is on-chain)", True
        if ver == 2 and prog == 32:
            return "witness v2 (proposed P2MR in BIP-360; not active)", False
        return f"unknown witness v{ver}", None
    # Bare multisig: OP_m <pubkeys...> OP_n OP_CHECKMULTISIG
    if n > 3 and spk[-1] == OP_CHECKMULTISIG and 0x51 <= spk[0] <= 0x60:
        return "bare multisig", True
    if n >= 1 and spk[0] == OP_RETURN:
        return "op_return (data, unspendable)", False
    return "nonstandard/unknown", None


def result_for(spk_hex: str) -> dict:
    kind, exposed = classify(bytes.fromhex(spk_hex))
    return {
        "hex": spk_hex.lower(),
        "type": kind,
        "pubkey_onchain": exposed,
        "note": VISIBILITY[exposed],
    }


def parse_hex(raw: str) -> str:
    text = raw.strip().lower()
    if text.startswith("0x"):
        text = text[2:]
    if not text:
        raise ValueError("empty scriptPubKey")
    if len(text) % 2:
        raise ValueError(f"odd-length hex: {raw.strip()!r}")
    bytes.fromhex(text)  # validate
    return text


def iter_hex_from_file(path: str) -> list[str]:
    if path == "-":
        lines = sys.stdin.read().splitlines()
    else:
        try:
            with open(path, encoding="utf-8") as handle:
                lines = handle.read().splitlines()
        except OSError as exc:
            raise ValueError(f"could not read {path}: {exc}") from exc
    values: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        values.append(parse_hex(stripped))
    if not values:
        raise ValueError(f"no scriptPubKey hex found in {path}")
    return values


def collect_inputs(hex_values: list[str], file_path: str | None) -> list[str]:
    collected: list[str] = []
    if file_path:
        collected.extend(iter_hex_from_file(file_path))
    for raw in hex_values:
        collected.append(parse_hex(raw))
    if not collected:
        # Bare stdin when no args were given and stdin is not a TTY.
        if not sys.stdin.isatty():
            collected.extend(iter_hex_from_file("-"))
    if not collected:
        raise ValueError("pass a scriptPubKey hex, --file, or pipe hex on stdin")
    return collected


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="btc_script_type.py",
        description=(
            "Classify a Bitcoin scriptPubKey and say whether a public key "
            "is already on-chain. Educational only."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python3 btc_script_type.py 76a91462e907b15cbf27d5425399ebf6f0fb50ebb88f1888ac\n"
            "  python3 btc_script_type.py --json --file scripts.txt\n"
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="print JSON (an object for one input, an array for several)",
    )
    parser.add_argument(
        "--file",
        "-f",
        metavar="PATH",
        help="read hex values, one per line (# comments and blank lines skipped). Use - for stdin",
    )
    parser.add_argument(
        "hex",
        nargs="*",
        help="scriptPubKey hex (optional 0x prefix)",
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        code = exc.code
        return EXIT_USAGE if code not in (0, None) else EXIT_OK
    try:
        values = collect_inputs(args.hex, args.file)
        results = [result_for(item) for item in values]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_ERROR
    if args.as_json:
        payload: object = results[0] if len(results) == 1 else results
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        width = max(len(item["type"]) for item in results)
        for item in results:
            print(f"{item['type']:<{width}}  {item['note']}")
    return EXIT_OK


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()

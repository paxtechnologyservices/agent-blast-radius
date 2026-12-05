#!/usr/bin/env python3
"""Classify a Bitcoin scriptPubKey (hex) and say whether it shows a public key on-chain.

Mirrors the shapes matched by Solver() in Bitcoin Core's src/script/solver.cpp.
Educational only. No dependencies.
"""
import sys

OP_DUP, OP_HASH160, OP_EQUAL, OP_EQUALVERIFY, OP_CHECKSIG = 0x76, 0xA9, 0x87, 0x88, 0xAC
OP_RETURN, OP_CHECKMULTISIG = 0x6A, 0xAE


def classify(spk: bytes):
    n = len(spk)
    # P2PK: <33 or 65 byte pubkey> OP_CHECKSIG
    if n == 35 and spk[0] == 33 and spk[-1] == OP_CHECKSIG and spk[1] in (2, 3):
        return "p2pk (compressed)", True
    if n == 67 and spk[0] == 65 and spk[-1] == OP_CHECKSIG and spk[1] == 4:
        return "p2pk (uncompressed)", True
    # P2PKH: OP_DUP OP_HASH160 <20> OP_EQUALVERIFY OP_CHECKSIG
    if n == 25 and spk[:3] == bytes([OP_DUP, OP_HASH160, 20]) and spk[23:] == bytes([OP_EQUALVERIFY, OP_CHECKSIG]):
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


if __name__ == "__main__":
    for h in sys.argv[1:]:
        kind, exposed = classify(bytes.fromhex(h))
        flag = {True: "PUBKEY VISIBLE", False: "key hidden until spent", None: "unknown"}[exposed]
        print(f"{kind:48} {flag}")

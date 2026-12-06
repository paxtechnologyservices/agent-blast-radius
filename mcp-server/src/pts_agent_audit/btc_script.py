"""Classify a Bitcoin scriptPubKey or address. Pure functions, no network.

The shapes follow Solver() in Bitcoin Core (src/script/solver.cpp). The
classifier is the same one as tools/btc_script_type.py. This module also
decodes addresses locally (base58check and bech32/bech32m) and refuses
anything that looks like a private key or a seed phrase.

Educational only. It cannot see the chain, so it cannot tell whether an
address has already spent. Not financial advice.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

OP_DUP, OP_HASH160, OP_EQUAL, OP_EQUALVERIFY, OP_CHECKSIG = 0x76, 0xA9, 0x87, 0x88, 0xAC
OP_RETURN, OP_CHECKMULTISIG = 0x6A, 0xAE

MAX_INPUT_CHARS = 4096

VISIBILITY = {True: "PUBKEY VISIBLE", False: "key hidden until spent", None: "unknown"}

NOTES = {
    'p2pk (compressed)': 'The public key sits inside the output script itself, so it is visible from the moment coins arrive. This is the oldest style. Early mining rewards used it.',
    'p2pk (uncompressed)': 'The public key sits inside the output script itself, so it is visible from the moment coins arrive. This is the oldest style. Early mining rewards used it.',
    'p2pkh': 'The output holds a hash of the public key, not the key. The key becomes public the first time coins are spent from this address, because the spending input carries it. If this address has ever spent, the key is already public.',
    'p2sh': 'The output holds a hash of a script. What gets revealed depends on that script. A multisig script reveals its keys when it is spent. The script is unknown until then.',
    'p2wpkh': 'The output holds a hash of the public key. The key becomes public the first time coins are spent from this address, because the witness carries it. If this address has ever spent, the key is already public.',
    'p2wsh': 'The output holds a hash of a script. What gets revealed depends on that script and shows up when the coins are spent.',
    'p2tr (output key is on-chain)': 'The output holds a 32-byte output key (an x-only public key, tweaked). That key is on-chain from the start, so it is the kind of exposure the quantum discussions are about.',
    'witness v2 (proposed P2MR in BIP-360; not active)': 'Witness version 2 is not active on Bitcoin today. BIP-360 is a proposal that uses it for a script-tree-only output type, which would not put a key in the output. Today, coins locked this way are open to anyone, so real funds should not be here.',
    'bare multisig': 'The public keys are listed inside the output script, so they are all visible from the start. This form is rare today.',
    'op_return (data, unspendable)': 'This output carries data and cannot be spent, so no key is involved.',
    'nonstandard/unknown': 'This does not match any of the common templates, so this tool cannot say whether a key is exposed.',
}


def classify(spk: bytes) -> tuple[str, bool | None]:
    """Return (type_label, pubkey_visible) for a scriptPubKey."""
    n = len(spk)
    if n == 35 and spk[0] == 33 and spk[-1] == OP_CHECKSIG and spk[1] in (2, 3):
        return "p2pk (compressed)", True
    if n == 67 and spk[0] == 65 and spk[-1] == OP_CHECKSIG and spk[1] == 4:
        return "p2pk (uncompressed)", True
    if n == 25 and spk[:3] == bytes([OP_DUP, OP_HASH160, 20]) and spk[23:] == bytes([OP_EQUALVERIFY, OP_CHECKSIG]):
        return "p2pkh", False
    if n == 23 and spk[:2] == bytes([OP_HASH160, 20]) and spk[-1] == OP_EQUAL:
        return "p2sh", False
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
    if n > 3 and spk[-1] == OP_CHECKMULTISIG and 0x51 <= spk[0] <= 0x60:
        return "bare multisig", True
    if n >= 1 and spk[0] == OP_RETURN:
        return "op_return (data, unspendable)", False
    return "nonstandard/unknown", None


def describe_kind(kind: str) -> str:
    if kind in NOTES:
        return NOTES[kind]
    if kind.startswith("unknown witness"):
        return (
            "A witness version that this tool does not know. Software that does not know it "
            "treats it as spendable by anyone, so check the source before trusting it."
        )
    return ""


# ---------- address decoding ----------

B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
GEN = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]


def _polymod(values: list[int]) -> int:
    chk = 1
    for value in values:
        top = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ value
        for i in range(5):
            if (top >> i) & 1:
                chk ^= GEN[i]
    return chk


def _hrp_expand(hrp: str) -> list[int]:
    return [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]


def _convert_bits(data: list[int], frm: int, to: int) -> list[int] | None:
    acc, bits, out, maxv = 0, 0, [], (1 << to) - 1
    for value in data:
        acc = (acc << frm) | value
        bits += frm
        while bits >= to:
            bits -= to
            out.append((acc >> bits) & maxv)
        acc &= (1 << bits) - 1
    if bits >= frm or (acc << (to - bits)) & maxv:
        return None
    return out


def _decode_segwit(addr: str) -> dict[str, Any]:
    if len(addr) < 14 or len(addr) > 90:
        raise ValueError("A segwit address is between 14 and 90 characters long.")
    if addr != addr.lower() and addr != addr.upper():
        raise ValueError("The address mixes upper and lower case, which bech32 does not allow.")
    s = addr.lower()
    pos = s.rfind("1")
    if pos < 1 or pos + 7 > len(s):
        raise ValueError("The address has no valid separator or its checksum part is too short.")
    hrp = s[:pos]
    data = []
    for ch in s[pos + 1 :]:
        if ch not in CHARSET:
            raise ValueError(f"The address has a character that is not in the bech32 alphabet: {ch}")
        data.append(CHARSET.index(ch))
    pm = _polymod(_hrp_expand(hrp) + data)
    if pm == 1:
        enc = "bech32"
    elif pm == 0x2BC830A3:
        enc = "bech32m"
    else:
        raise ValueError("The checksum does not match. One or more characters were mistyped.")
    net = {"bc": "mainnet", "tb": "testnet", "bcrt": "regtest"}.get(hrp)
    if not net:
        raise ValueError(f'Unknown address prefix "{hrp}". Expected bc, tb or bcrt.')
    payload = data[:-6]
    if not payload:
        raise ValueError("The address has no witness version.")
    ver = payload[0]
    if ver > 16:
        raise ValueError(f"Witness version {ver} is out of range.")
    prog = _convert_bits(payload[1:], 5, 8)
    if prog is None or len(prog) < 2 or len(prog) > 40:
        raise ValueError("The witness program has an invalid length or padding.")
    if ver == 0 and len(prog) not in (20, 32):
        raise ValueError("A version 0 witness program must be 20 or 32 bytes.")
    if ver == 0 and enc != "bech32":
        raise ValueError("Version 0 addresses use bech32, but the checksum is bech32m.")
    if ver != 0 and enc != "bech32m":
        raise ValueError(f"Version {ver} addresses use bech32m, but the checksum is plain bech32.")
    spk = bytes([0 if ver == 0 else 0x50 + ver, len(prog)] + prog)
    return {"spk": spk, "network": net, "encoding": enc}


def _b58_decode(text: str) -> bytes | None:
    num = 0
    for ch in text:
        if ch not in B58:
            return None
        num = num * 58 + B58.index(ch)
    body = num.to_bytes((num.bit_length() + 7) // 8, "big") if num else b""
    zeros = len(text) - len(text.lstrip("1"))
    return b"\x00" * zeros + body


class _SecretInput(ValueError):
    pass


def _decode_base58_address(addr: str) -> dict[str, Any] | None:
    raw = _b58_decode(addr)
    if raw is None:
        return None
    if len(raw) < 5:
        raise ValueError("That is too short to be a base58 address.")
    body, check = raw[:-4], raw[-4:]
    if hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4] != check:
        raise ValueError("The checksum does not match. One or more characters were mistyped.")
    ver = body[0]
    if ver in (0x80, 0xEF) and len(body) in (33, 34):
        raise _SecretInput
    if len(body) != 21:
        raise ValueError(f"A base58 address carries a 20-byte hash. This one carries {len(body) - 1} bytes.")
    table = {0x00: ("p2pkh", "mainnet"), 0x05: ("p2sh", "mainnet"), 0x6F: ("p2pkh", "testnet"), 0xC4: ("p2sh", "testnet")}
    if ver not in table:
        raise ValueError(f"Unknown version byte 0x{ver:02x}. Expected 00, 05, 6f or c4.")
    kind, net = table[ver]
    h = body[1:]
    spk = bytes([OP_DUP, OP_HASH160, 20]) + h + bytes([OP_EQUALVERIFY, OP_CHECKSIG]) if kind == "p2pkh" else bytes([OP_HASH160, 20]) + h + bytes([OP_EQUAL])
    return {"spk": spk, "network": net, "encoding": "base58check"}


SECRET_MESSAGE = (
    "That looks like a private key or a seed phrase. Nothing was stored or sent, and the value is not "
    "repeated here. Never paste keys or seed words into any tool. If it is real and holds funds, "
    "treat it as exposed and move the funds."
)


def _looks_secret(raw: str) -> bool:
    if re.match(r"^(xprv|yprv|zprv|tprv|vprv|uprv)", raw):
        return True
    if re.fullmatch(r"(5[HJK]|[KL][1-9A-HJ-NP-Za-km-z])[1-9A-HJ-NP-Za-km-z]{49,51}", raw):
        return True
    words = raw.split()
    if len(words) >= 12 and all(re.fullmatch(r"[a-z]{3,8}", w) for w in words):
        return True
    cleaned = raw.lower().removeprefix("0x")
    if re.fullmatch(r"[0-9a-f]{64}", cleaned):
        return True  # 32 bytes of hex is a private key shape, not a script
    return False


def _build(spk: bytes, source: str, network: str | None, encoding: str | None) -> dict[str, Any]:
    kind, exposed = classify(spk)
    return {
        "ok": True,
        "source": source,
        "network": network,
        "encoding": encoding,
        "script_hex": spk.hex(),
        "type": kind,
        "pubkey_onchain": exposed,
        "status": VISIBILITY[exposed],
        "note": describe_kind(kind),
        "limits": (
            "Local analysis only. This cannot see the blockchain, so it cannot tell whether "
            "an address has already spent coins and revealed its key."
        ),
    }


def classify_input(value: str) -> dict[str, Any]:
    """Classify a scriptPubKey (hex) or a Bitcoin address.

    Raises ValueError with a safe message (never echoing secret-like input).
    """
    raw = str(value).strip()
    if not raw:
        raise ValueError("Pass a scriptPubKey in hex, or a Bitcoin address.")
    if len(raw) > MAX_INPUT_CHARS:
        raise ValueError(f"Input is longer than {MAX_INPUT_CHARS} characters.")
    if _looks_secret(raw):
        raise ValueError(SECRET_MESSAGE)
    if re.match(r"^(bc1|tb1|bcrt1)", raw, re.I):
        r = _decode_segwit(raw)
        return _build(r["spk"], "address", r["network"], r["encoding"])
    hexed = re.sub(r"[\s:]", "", re.sub(r"^0x", "", raw, flags=re.I))
    if re.fullmatch(r"[0-9a-fA-F]+", hexed) and len(hexed) % 2 == 0 and len(hexed) >= 2:
        data = bytes.fromhex(hexed)
        if (len(data) == 33 and data[0] in (2, 3)) or (len(data) == 65 and data[0] == 4):
            raise ValueError(
                "That is a bare public key, not a script. A public key is public by definition. "
                "Pass the scriptPubKey of the output, or the address, instead."
            )
        return _build(data, "hex", None, None)
    if re.fullmatch(r"[0-9a-fA-F\s:]+", re.sub(r"^0x", "", raw, flags=re.I)) and len(hexed) % 2 == 1:
        raise ValueError("That hex has an odd number of digits. Check for a missing or extra character.")
    if re.fullmatch(r"[123mn][1-9A-HJ-NP-Za-km-z]{24,34}", raw):
        try:
            r = _decode_base58_address(raw)
        except _SecretInput:
            raise ValueError(SECRET_MESSAGE) from None
        if r:
            return _build(r["spk"], "address", r["network"], r["encoding"])
    raise ValueError(
        "That is not hex and not a Bitcoin address this tool reads. It takes a scriptPubKey in hex, "
        "a base58 address (starts with 1 or 3) or a segwit address (starts with bc1)."
    )

#!/usr/bin/env python3
"""Compatibility wrapper around btc_script_type.classify.

Prefer `python3 tools/btc_script_type.py`. This file keeps the original
import path and the simple hex-argument CLI working.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from btc_script_type import VISIBILITY, classify, run  # noqa: E402


if __name__ == "__main__":
    # Old callers passed only hex arguments, with no subcommands or flags.
    if len(sys.argv) > 1 and not any(a.startswith("-") for a in sys.argv[1:]):
        for raw in sys.argv[1:]:
            kind, exposed = classify(bytes.fromhex(raw))
            print(f"{kind:48} {VISIBILITY[exposed]}")
        sys.exit(0)
    sys.exit(run())

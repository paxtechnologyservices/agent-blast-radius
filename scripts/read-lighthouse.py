#!/usr/bin/env python3
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
data = json.loads(p.read_text())
# lighthouse --output-path may wrap or be raw
if "categories" not in data and isinstance(data, list):
    data = data[0]
cats = data.get("categories") or {}
failed = False
for k in ("performance", "accessibility", "best-practices", "seo"):
    if k not in cats:
        continue
    score = int(round((cats[k]["score"] or 0) * 100))
    print(f"{k}: {score}")
    if score < 90:
        failed = True
if data.get("audits", {}).get("color-contrast"):
    print("contrast:", data["audits"]["color-contrast"].get("score"))
if data.get("audits", {}).get("cumulative-layout-shift"):
    print("CLS:", data["audits"]["cumulative-layout-shift"].get("displayValue"))
if failed:
    sys.exit(1)

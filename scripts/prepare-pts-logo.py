#!/usr/bin/env python3
"""Build site logo derivatives from the user's uploaded PTS wordmark.

Sources (do not redraw; only knock out the background, crop, and resize):

- Loose attachment (800x800 avatar):
  attachments/b5a3ed6b410dfc535758688b84bb996fab83caace786efee7cb113bd36146077.png
  copied to site/static/logo-src/pts-logo-avatar-800.png

- Horizontal wordmark from the same kit zip:
  00-store-profile/wordmark-on-navy.png
  copied to site/static/logo-src/pts-logo-wordmark-on-navy.png

The company-website / X gold gear mark is not used.
"""
from __future__ import annotations

import argparse
import base64
import io
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

NAVY = (11, 61, 145)
GOLD = (240, 180, 0, 255)
NAVY_OG = (11, 61, 145, 255)
SG = "/usr/share/fonts/truetype/sand-box/google/Space Grotesk/SpaceGrotesk-VariableFont_wght.ttf"
IT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"


def dist(c, target):
    return math.sqrt(sum((int(c[i]) - target[i]) ** 2 for i in range(3)))


def knockout(im: Image.Image, bg, hard=22, soft=42) -> Image.Image:
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            d = dist((r, g, b), bg)
            if d <= hard:
                px[x, y] = (r, g, b, 0)
            elif d < soft:
                px[x, y] = (r, g, b, int(round((d - hard) / (soft - hard) * 255)))
    return im


def crop_content(im: Image.Image, pad: int = 12) -> Image.Image:
    bbox = im.getbbox()
    l, t, r, b = bbox
    l = max(0, l - pad)
    t = max(0, t - pad)
    r = min(im.size[0], r + pad)
    b = min(im.size[1], b + pad)
    return im.crop((l, t, r, b))


def vf(path: str, size: int, weight: int, opsz: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size=size)
    try:
        f.set_variation_by_axes([opsz, weight] if opsz is not None else [weight])
    except Exception:
        pass
    return f


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    ap = argparse.ArgumentParser()
    ap.add_argument("--wordmark", type=Path, default=root / "site/static/logo-src/pts-logo-wordmark-on-navy.png")
    ap.add_argument("--avatar", type=Path, default=root / "site/static/logo-src/pts-logo-avatar-800.png")
    ap.add_argument("--out", type=Path, default=root / "site/static/img")
    args = ap.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    wm = crop_content(knockout(Image.open(args.wordmark), NAVY))
    # 3x so large watermarks stay sharp
    wm = wm.resize((wm.size[0] * 3, wm.size[1] * 3), Image.Resampling.LANCZOS)
    wm.save(out / "pts-logo.png", "PNG", optimize=True)
    wm.save(out / "pts-logo.webp", "WEBP", quality=95, method=6)
    print("pts-logo", wm.size)

    avatar = Image.open(args.avatar).convert("RGBA")
    # tighter square crop for small favicons only
    px = avatar.load()
    xs, ys = [], []
    for y in range(avatar.size[1]):
        for x in range(avatar.size[0]):
            r, g, b, a = px[x, y]
            if dist((r, g, b), NAVY) > 30:
                xs.append(x)
                ys.append(y)
    l, t, r, b = min(xs), min(ys), max(xs), max(ys)
    cx, cy = (l + r) // 2, (t + b) // 2
    side = max(r - l, b - t) + 160
    l2, t2 = max(0, cx - side // 2), max(0, cy - side // 2)
    tight = avatar.crop((l2, t2, min(avatar.size[0], l2 + side), min(avatar.size[1], t2 + side)))
    sq = Image.new("RGBA", (max(tight.size), max(tight.size)), NAVY + (255,))
    sq.paste(tight, ((sq.size[0] - tight.size[0]) // 2, (sq.size[1] - tight.size[1]) // 2))

    for size, name, use_tight in (
        (16, "favicon-16.png", True),
        (32, "favicon-32.png", True),
        (180, "apple-touch-icon.png", False),
        (192, "icon-192.png", False),
        (512, "icon-512.png", False),
    ):
        src = sq if use_tight else avatar
        img = src.resize((size, size), Image.Resampling.LANCZOS)
        base = Image.new("RGBA", (size, size), NAVY + (255,))
        base.paste(img, (0, 0), img)
        base.save(out / name, "PNG", optimize=True)

    icos = []
    for size in (16, 32, 48):
        src = sq.resize((size, size), Image.Resampling.LANCZOS)
        base = Image.new("RGBA", (size, size), NAVY + (255,))
        base.paste(src, (0, 0), src)
        icos.append(base)
    icos[1].save(out / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icos[0], icos[2]])

    s64 = sq.resize((64, 64), Image.Resampling.LANCZOS)
    base = Image.new("RGBA", (64, 64), NAVY + (255,))
    base.paste(s64, (0, 0), s64)
    buf = io.BytesIO()
    base.save(buf, "PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    (out / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n'
        f'  <image href="data:image/png;base64,{b64}" width="64" height="64"/>\n'
        "</svg>\n",
        encoding="utf-8",
    )

    # OG
    W, H = 1200, 630
    og = Image.new("RGBA", (W, H), NAVY_OG)
    og.paste(Image.new("RGBA", (W, 28), GOLD), (0, H - 28))
    lh = 100
    lw = int(round(wm.size[0] * lh / wm.size[1]))
    og.alpha_composite(wm.resize((lw, lh), Image.Resampling.LANCZOS), (72, 54))
    draw = ImageDraw.Draw(og)
    f_title = vf(SG, 64, 700)
    f_sub = vf(IT, 26, 500, opsz=18)
    x, y = 72, 180
    for text, color in (
        ("See what your", (255, 255, 255, 255)),
        ("coding agent", (255, 255, 255, 255)),
        ("can reach", GOLD),
    ):
        draw.text((x, y), text, font=f_title, fill=color)
        y = draw.textbbox((x, y), text, font=f_title)[3] + 4
    y += 18
    draw.text((x, y), "Free 9-page checklist and starter files", font=f_sub, fill=(238, 243, 251, 255))
    y = draw.textbbox((x, y), "Free 9-page checklist and starter files", font=f_sub)[3] + 8
    draw.text((x, y), "@paxtechservices", font=f_sub, fill=(168, 180, 204, 255))
    mock_path = out / "checklist-mockup.png"
    if mock_path.exists():
        mock = Image.open(mock_path).convert("RGBA")
        mh = 430
        mww = int(round(mock.size[0] * mh / mock.size[1]))
        mock_r = mock.resize((mww, mh), Image.Resampling.LANCZOS)
        pad = 40
        sh = Image.new("RGBA", (mww + pad * 2, mh + pad * 2), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 160), (pad, pad + 8), mock_r.split()[-1])
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        sx, sy = W - mww - 70, 70
        og.alpha_composite(sh, (sx - pad, sy - pad))
        og.alpha_composite(mock_r, (sx, sy))
    rgb = og.convert("RGB")
    rgb.save(out / "og.png", "PNG", optimize=True)
    rgb.save(out / "og.webp", "WEBP", quality=86, method=6)
    print("wrote icons and og ->", out)


if __name__ == "__main__":
    main()

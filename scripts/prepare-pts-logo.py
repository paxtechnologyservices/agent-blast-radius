#!/usr/bin/env python3
"""Build site logo derivatives from the real PTS gold gear logo.

Source (do not redraw): site/static/logo-src/pts-logo-gear-1024.png, the 1024px gold
gear logo from paxtechnologyservices.com. Only the black field is knocked out,
then crop, resize, and placement on navy for icons.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

NAVY_ICON = (8, 43, 102, 255)  # #082B66
NAVY_OG = (11, 61, 145, 255)  # #0B3D91
GOLD = (240, 180, 0, 255)
SOFT0, SOFT1 = 8, 24
SG = "/usr/share/fonts/truetype/sand-box/google/Space Grotesk/SpaceGrotesk-VariableFont_wght.ttf"
IT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"


def knockout_black(im: Image.Image) -> Image.Image:
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b, a = px[x, y]
            m = max(r, g, b)
            if m <= SOFT0:
                px[x, y] = (r, g, b, 0)
            elif m < SOFT1:
                px[x, y] = (r, g, b, int(round((m - SOFT0) * 255 / (SOFT1 - SOFT0))))
    return im


def crop_content(im: Image.Image, pad: int = 24) -> Image.Image:
    l, t, r, b = im.getbbox()
    return im.crop((max(0, l - pad), max(0, t - pad), min(im.size[0], r + pad), min(im.size[1], b + pad)))


def contain_on_square(src: Image.Image, size: int, pad_ratio: float, radius: int | None) -> Image.Image:
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius or 0, fill=255)
    canvas.paste(Image.new("RGBA", (size, size), NAVY_ICON), (0, 0), mask)
    inner = int(size * (1 - 2 * pad_ratio))
    scale = min(inner / src.size[0], inner / src.size[1])
    nw, nh = max(1, round(src.size[0] * scale)), max(1, round(src.size[1] * scale))
    rs = src.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(rs, ((size - nw) // 2, (size - nh) // 2), rs)
    return canvas


def opaque(im: Image.Image) -> Image.Image:
    base = Image.new("RGBA", im.size, NAVY_ICON)
    base.alpha_composite(im)
    return base


def vf(path: str, size: int, weight: int, opsz: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size=size)
    try:
        f.set_variation_by_axes([opsz, weight] if opsz is not None else [weight])
    except Exception:
        pass
    return f


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    src = root / "site/static/logo-src/pts-logo-gear-1024.png"
    out = root / "site/static/img"
    out.mkdir(parents=True, exist_ok=True)

    logo = crop_content(knockout_black(Image.open(src)))
    logo.save(out / "pts-logo.png", "PNG", optimize=True)
    logo.save(out / "pts-logo.webp", "WEBP", quality=90, method=6)
    print("pts-logo", logo.size)

    for size, name, pad, radius in (
        (16, "favicon-16.png", 0.04, None),
        (32, "favicon-32.png", 0.05, 6),
        (180, "apple-touch-icon.png", 0.1, None),
        (192, "icon-192.png", 0.1, 38),
        (512, "icon-512.png", 0.1, 96),
    ):
        img = contain_on_square(logo, size, pad, radius)
        if name in ("apple-touch-icon.png", "favicon-16.png"):
            img = opaque(img)
        img.save(out / name, "PNG", optimize=True)

    icos = [opaque(contain_on_square(logo, s, 0.05, None)) for s in (16, 32, 48)]
    icos[1].save(out / "favicon.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48)], append_images=[icos[0], icos[2]])

    buf = io.BytesIO()
    contain_on_square(logo, 64, 0.05, 12).save(buf, "PNG", optimize=True)
    (out / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">\n'
        f'  <image href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}" width="64" height="64"/>\n'
        "</svg>\n",
        encoding="utf-8",
    )

    W, H = 1200, 630
    og = Image.new("RGBA", (W, H), NAVY_OG)
    og.paste(Image.new("RGBA", (W, 28), GOLD), (0, H - 28))
    lh = 110
    lw = round(logo.size[0] * lh / logo.size[1])
    og.alpha_composite(logo.resize((lw, lh), Image.Resampling.LANCZOS), (66, 40))
    draw = ImageDraw.Draw(og)
    f_title, f_sub = vf(SG, 64, 700), vf(IT, 26, 500, opsz=18)
    x, y = 72, 180
    for text, color in (("See what your", (255, 255, 255, 255)), ("coding agent", (255, 255, 255, 255)), ("can reach", GOLD)):
        draw.text((x, y), text, font=f_title, fill=color)
        y = draw.textbbox((x, y), text, font=f_title)[3] + 4
    y += 18
    line = "Free 9-page checklist and starter files"
    draw.text((x, y), line, font=f_sub, fill=(238, 243, 251, 255))
    y = draw.textbbox((x, y), line, font=f_sub)[3] + 8
    draw.text((x, y), "@paxtechservices", font=f_sub, fill=(168, 180, 204, 255))
    mock_path = out / "checklist-mockup.png"
    if mock_path.exists():
        mock = Image.open(mock_path).convert("RGBA")
        mh = 430
        mw = round(mock.size[0] * mh / mock.size[1])
        mr = mock.resize((mw, mh), Image.Resampling.LANCZOS)
        pad = 40
        sh = Image.new("RGBA", (mw + pad * 2, mh + pad * 2), (0, 0, 0, 0))
        sh.paste((0, 0, 0, 160), (pad, pad + 8), mr.split()[-1])
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        sx, sy = W - mw - 70, 70
        og.alpha_composite(sh, (sx - pad, sy - pad))
        og.alpha_composite(mr, (sx, sy))
    rgb = og.convert("RGB")
    rgb.save(out / "og.png", "PNG", optimize=True)
    rgb.save(out / "og.webp", "WEBP", quality=86, method=6)
    print("wrote icons and og")


if __name__ == "__main__":
    main()

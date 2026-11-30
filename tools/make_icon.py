"""
AryaHub Offline Reader
Copyright © 2026 Arya Azizi | AryaHub
Website: https://aryahub.ir
All Rights Reserved.

Generates the application icon (PNG set + multi-size ICO) and the SVG master.
Theme: AI + voice — a rounded blue→purple tile, an "A" and audio-wave bars.
Usage: python tools/make_icon.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "assets" / "icons"
S = 1024  # master size


def master() -> Image.Image:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    grad = Image.new("RGBA", (S, S))
    px = grad.load()
    c1, c2 = (29, 78, 216), (139, 92, 246)   # #1d4ed8 → #8b5cf6 (AryaHub accents)
    for y in range(S):
        for x in range(S):
            t = (x + y) / (2 * S)
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((32, 32, S - 32, S - 32), radius=230, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    # audio-wave bars (right side) + letter A (left side)
    bars = [(640, 420, 660), (730, 330, 750), (820, 400, 680), (910, 470, 610)]
    for x, top, bottom in bars:
        d.rounded_rectangle((x - 28, top, x + 28, bottom), radius=28, fill=(255, 255, 255, 235))
    font = None
    for name in ("arialbd.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"):
        try:
            font = ImageFont.truetype(name, 560); break
        except OSError:
            continue
    d.text((300, 520), "A", font=font or ImageFont.load_default(), fill="white", anchor="mm")
    return img


SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">
<!-- AryaHub Offline Reader icon — Copyright © 2026 Arya Azizi | AryaHub — https://aryahub.ir — All Rights Reserved. -->
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d4ed8"/><stop offset="1" stop-color="#8b5cf6"/></linearGradient></defs>
<rect x="32" y="32" width="960" height="960" rx="230" fill="url(#g)"/>
<text x="300" y="700" font-family="Arial, Helvetica, sans-serif" font-weight="700" font-size="560" fill="#fff" text-anchor="middle">A</text>
<g fill="#fff" fill-opacity=".92"><rect x="612" y="420" width="56" height="240" rx="28"/><rect x="702" y="330" width="56" height="420" rx="28"/><rect x="792" y="400" width="56" height="280" rx="28"/><rect x="882" y="470" width="56" height="140" rx="28"/></g>
</svg>
"""


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m = master()
    sizes = [16, 24, 32, 48, 64, 128, 256]
    for s in (32, 64, 256):
        m.resize((s, s), Image.LANCZOS).save(OUT / f"app_{s}.png")
    m.resize((256, 256), Image.LANCZOS).save(OUT / "app.ico", sizes=[(s, s) for s in sizes])
    (OUT / "app.svg").write_text(SVG, encoding="utf-8")
    ck = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ImageDraw.Draw(ck).line([(14, 34), (27, 47), (50, 18)], fill="white", width=8, joint="curve")
    ck.save(OUT / "check.png")
    print("icons written to", OUT)


if __name__ == "__main__":
    main()

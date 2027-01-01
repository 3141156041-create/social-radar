# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-dd5ea238-3e58e3d0
"""Generate assets/icon.svg + icon.png (512) + icon.ico (multi-size).

Unified premium style: soft diagonal gradient, top micro-highlight,
bottom micro-vignette, white line symbol (radar rings + sweep + blip).
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#0A84FF"/><stop offset="1" stop-color="#5E5CE6"/>
</linearGradient><clipPath id="c"><rect width="1024" height="1024" rx="232"/>
</clipPath></defs><g clip-path="url(#c)">
<rect width="1024" height="1024" fill="url(#g)"/>
<ellipse cx="512" cy="-145" rx="772" ry="475" fill="#fff" opacity="0.16"/>
<ellipse cx="512" cy="1210" rx="772" ry="450" fill="#000" opacity="0.10"/>
<rect x="14" y="14" width="996" height="996" rx="220" fill="none"
stroke="#fff" stroke-opacity="0.22" stroke-width="3"/></g>
<g stroke="#fff" stroke-width="42" stroke-linecap="round" fill="none">
<circle cx="512" cy="512" r="300" opacity="0.45"/>
<circle cx="512" cy="512" r="190" opacity="0.7"/>
<circle cx="512" cy="512" r="82"/>
<path d="M512 512 L760 300"/></g>
<circle cx="760" cy="300" r="46" fill="#fff"/>
<circle cx="512" cy="512" r="30" fill="#fff"/></svg>
"""


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_png(size=512):
    from PIL import Image, ImageDraw
    scale = 4
    img = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    top, bottom = (10, 132, 255), (94, 92, 230)
    for y in range(size * scale):
        t = y / (size * scale)
        # diagonal blend approximation
        draw.line([(0, y), (size * scale, y)],
                  fill=_lerp(top, bottom, t) + (255,))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, img.size[0] - 1, img.size[1] - 1],
        radius=int(232 / 1024 * img.size[0]), fill=255)
    img.putalpha(mask)
    draw = ImageDraw.Draw(img)
    s = img.size[0] / 1024
    w = int(42 * s)
    for r, alpha in ((300, 115), (190, 178), (82, 255)):
        draw.ellipse([(512 - r) * s, (512 - r) * s,
                      (512 + r) * s, (512 + r) * s],
                     outline=(255, 255, 255, alpha), width=w)
    draw.line([(512 * s, 512 * s), (760 * s, 300 * s)],
              fill=(255, 255, 255, 255), width=w)
    for cx, cy, r in ((760, 300, 46), (512, 512, 30)):
        draw.ellipse([(cx - r) * s, (cy - r) * s,
                      (cx + r) * s, (cy + r) * s],
                     fill=(255, 255, 255, 255))
    return img.resize((size, size), Image.LANCZOS)


def main():
    assets = os.path.join(ROOT, "assets")
    os.makedirs(assets, exist_ok=True)
    with open(os.path.join(assets, "icon.svg"), "w", encoding="utf-8") as f:
        f.write(SVG)
    png = make_png(512)
    png.save(os.path.join(assets, "icon.png"))
    png.save(os.path.join(assets, "icon.ico"),
             sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                    (64, 64), (128, 128), (256, 256)])
    print("assets written to", assets)


if __name__ == "__main__":
    main()

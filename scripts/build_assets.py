#!/usr/bin/env python3
"""Bangun semua aset SVG animasi ke folder ../assets.

    python scripts/build_assets.py

Butuh: pip install fonttools   (font & ikon sudah ikut di scripts/)
"""
from __future__ import annotations

import random
import sys
import xml.dom.minidom as minidom
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import a_cards  # noqa: E402
import a_core  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets"

TITLES = [("whoami", "WHOAMI"), ("vision", "THE VISION"), ("arsenal", "TECH ARSENAL"), ("featured", "FEATURED"),
          ("stats", "STATISTICS"), ("snake", "CONTRIBUTION SNAKE"), ("connect", "LET'S CONNECT")]
NAVS = [("whoami", "WHOAMI"), ("vision", "VISION"), ("arsenal", "ARSENAL"), ("featured", "FEATURED"),
        ("stats", "STATS"), ("connect", "CONNECT")]


def jobs():
    yield "hero.svg", a_core.hero()
    yield "badges.svg", a_core.badges()
    yield "divider.svg", a_core.divider()
    yield "quote.svg", a_core.quote()
    yield "footer.svg", a_core.footer()
    yield "nav-top.svg", a_core.nav_top()
    for i, (k, t) in enumerate(TITLES):
        yield f"title-{k}.svg", a_core.title(t, i)
    for i, (k, t) in enumerate(NAVS):
        yield f"nav-{k}.svg", a_core.nav(t, i)
    for i, k in enumerate(a_core.LINKS):
        yield f"connect-{k}.svg", a_core.connect(k, i)
    for i, k in enumerate(a_cards.STATUS):
        yield f"status-{k}.svg", a_cards.status(k, i)
    yield "terminal.svg", a_cards.terminal()
    yield "arsenal.svg", a_cards.arsenal()


def placeholder_header():
    """GIF placeholder tipis supaya README tidak patah sebelum kamu bikin header Mikasa."""
    from PIL import Image, ImageDraw
    W, H, N = 900, 300, 8
    rnd = random.Random(4)
    stars = [(rnd.randrange(W), rnd.randrange(H), rnd.choice((1, 1, 2)), rnd.random() * 6.28) for _ in range(90)]
    import math
    frames = []
    for f in range(N):
        im = Image.new("RGB", (W, H))
        px = ImageDraw.Draw(im)
        for x in range(0, W, 3):
            k = x / W
            c = (int(5 + 26 * k ** 2.2), int(5 + 20 * k ** 2.2), int(4 + 4 * k))
            px.rectangle([x, 0, x + 2, H], fill=c)
        for (x, y, r, ph) in stars:
            a = .5 + .5 * math.sin(ph + f / N * 6.28)
            col = (int(212 * a), int(175 * a), int(55 * a))
            px.ellipse([x - r, y - r, x + r, y + r], fill=col)
        px.rectangle([0, H - 2, W, H], fill=(138, 109, 31))
        frames.append(im.quantize(48, dither=Image.Dither.NONE))
    frames[0].save(OUT / "header.gif", save_all=True, append_images=frames[1:], duration=160, loop=0, optimize=True)


def main():
    OUT.mkdir(exist_ok=True)
    total = 0
    for name, svg in jobs():
        minidom.parseString(svg)  # pastikan XML valid
        (OUT / name).write_text(svg, encoding="utf-8")
        total += len(svg)
        print(f"  {name:<24}{len(svg) / 1024:7.1f} KB")
    if not (OUT / "header.gif").exists() or "--force-header" in sys.argv:
        placeholder_header()
        print("  header.gif (placeholder)")
    print(f"selesai: {total / 1024:.0f} KB SVG -> {OUT}")


if __name__ == "__main__":
    main()

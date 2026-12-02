"""a_stats — kartu GitHub buatan sendiri (stats, bahasa, pin repo). Data diisi update_cards.py."""
from __future__ import annotations

from svgkit import (CZB, GOLD, GOLD_D, GOLD_L, GOLD_P, MONO, MONOB, Doc, baseline, corners, fit, hline, panel,
                    rrect, shimmer_grad, spark, stars)

LABEL = "#B9A25A"
LANG_FALLBACK = "#D4AF37"


def clean(face, s: str) -> str:
    return "".join(c for c in (s or "") if ord(c) in face.cmap)


def num(v) -> str:
    return "-" if v is None else f"{int(v):,}"


def wrap(d: Doc, face, s: str, size: float, maxw: float, lines: int):
    out, cur = [], ""
    for w in clean(face, s).split():
        t = f"{cur} {w}".strip()
        if d.width(face, t, size) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    out = [x for x in out if x]
    if len(out) > lines:
        out = out[:lines]
        out[-1] += "..."
    while out and d.width(face, out[-1], size) > maxw and len(out[-1]) > 4:
        out[-1] = out[-1][:-4].rstrip() + "..."
    return out


def _head(d: Doc, W: int, H: int, title: str, seed: int, begin: float = 0):
    d.d(shimmer_grad("shim", band=300, dur=6, begin=begin))
    d.add(panel(W, H, 16, dur=12, begin=begin * 2))
    d.add(stars(16, 10, 10, W - 10, H - 10, seed=seed, sparkles=2))
    d.add(corners(W, H, 9, 12, .5, 1))
    d.add(spark(28, 30, 6, GOLD_L, dur=4))
    d.add(d.text(CZB, title, 44, baseline(CZB, 13, 30), 13, "url(#shim)", 4))
    d.add(hline(24, W - 24, 46, "lout", 1, .7))


def stats_card(s: dict, updated: str) -> str:
    W, H = 420, 268
    d = Doc(W, H, "GitHub stats: " + ", ".join(f"{k} {v}" for k, v in s.items()))
    _head(d, W, H, "GITHUB STATS", 61)
    cells = [("STARS", s.get("stars")), ("REPOS", s.get("repos")), ("FOLLOWERS", s.get("followers")),
             ("PULL REQUESTS", s.get("prs")), ("MERGED PRS", s.get("merged")), ("ISSUES", s.get("issues")),
             ("CONTRIBUTIONS", s.get("contributions")), ("STREAK NOW", s.get("streak")), ("LONGEST STREAK", s.get("longest"))]
    for i, (lab, val) in enumerate(cells):
        x, y = 24 + (i % 3) * 132, 96 + (i // 3) * 62
        d.add(d.text(CZB, num(val), x, y, 26, "url(#shim)", .5))
        d.add(d.text(MONO, lab, x, y + 20, 10, LABEL, 1.2))
    d.add(d.text(MONO, f"updated {updated}", W - 24, H - 12, 9, GOLD_D, .6, anchor="end"))
    return d.render()


def langs_card(langs: list, updated: str) -> str:
    W, H = 420, 268
    d = Doc(W, H, "Top languages: " + ", ".join(f"{n} {p:.0f}%" for n, p, _ in langs))
    _head(d, W, H, "TOP LANGUAGES", 62, 1)
    if not langs:
        d.add(d.text(MONO, "waiting for the first update", W / 2, 120, 11, LABEL, .8, anchor="middle"))
    for i, (name, pct, _) in enumerate(langs[:8]):
        y = 72 + i * 21
        d.add(d.text(MONO, clean(MONO, name)[:12], 24, y + 4, 11, "#E6D9A8", .3))
        d.add(f'<rect x="132" y="{y - 4}" width="220" height="7" rx="3.5" fill="#1b160a"/>')
        w = max(4, 220 * pct / 100)
        d.add(f'<rect x="132" y="{y - 4}" width="{w:.1f}" height="7" rx="3.5" fill="url(#gold)"><animate attributeName="width" '
              f'from="0" to="{w:.1f}" dur="1.1s" begin="{i * .12:.2f}s" fill="freeze"/></rect>')
        d.add(d.text(MONO, f"{pct:.1f}%", W - 24, y + 4, 10.5, GOLD_L, .2, anchor="end"))
    d.add(d.text(MONO, f"updated {updated}", W - 24, H - 12, 9, GOLD_D, .6, anchor="end"))
    return d.render()


def pin_card(r: dict, idx: int = 0) -> str:
    W, H = 420, 126
    d = Doc(W, H, f"{r['name']} — {r.get('description') or ''}")
    d.d(shimmer_grad("shim", band=300, dur=6, begin=idx))
    d.add(panel(W, H, 16, dur=12, begin=idx * 3))
    d.add(stars(10, 10, 10, W - 10, H - 10, seed=70 + idx, sparkles=1))
    d.add(corners(W, H, 9, 12, .5, 1))
    name = clean(CZB, r["name"])
    d.add(spark(30, 30, 6, GOLD_L, dur=4))
    d.add(d.text(CZB, name, 46, baseline(CZB, 17, 30), fit(d, CZB, name, W - 70, 17, 11, .6), "url(#shim)", .6))
    for i, ln in enumerate(wrap(d, MONO, r.get("description") or "No description yet.", 11, W - 48, 2)):
        d.add(d.text(MONO, ln, 24, 62 + i * 17, 11, "#D8D0B4", .1))
    y, x = H - 20, 24
    if r.get("language"):
        d.add(f'<circle cx="{x + 4}" cy="{y - 4}" r="4" fill="{GOLD}"/>')
        d.add(d.text(MONO, clean(MONO, r["language"]), x + 14, y, 10.5, "#E6D9A8"))
        x += 24 + d.width(MONO, clean(MONO, r["language"]), 10.5)
    d.add(spark(x + 5, y - 4, 5.5, GOLD_L, breathe=False))
    d.add(d.text(MONO, num(r.get("stars")), x + 16, y, 10.5, "#E6D9A8"))
    x += 30 + d.width(MONO, num(r.get("stars")), 10.5)
    d.add(f'<g transform="translate({x} {y - 11})" fill="none" stroke="{GOLD_L}" stroke-width="1.2" stroke-linecap="round">'
          '<circle cx="1.5" cy="1.5" r="1.5"/><circle cx="8.5" cy="1.5" r="1.5"/><circle cx="5" cy="11" r="1.5"/>'
          '<path d="M1.5 3V5Q1.5 7 5 7.5Q8.5 7 8.5 5V3M5 7.5V9.5"/></g>')
    d.add(d.text(MONO, num(r.get("forks")), x + 16, y, 10.5, "#E6D9A8"))
    return d.render()

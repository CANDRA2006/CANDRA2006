"""a_core — hero, badges, navigasi, judul section, divider, quote, footer, tombol connect."""
from __future__ import annotations

import random

from svgkit import (CZ, CZB, GOLD, GOLD_D, GOLD_L, GOLD_P, MONO, MONOB, MUTED, TXT, Doc, anim_d, baseline,
                    corners, diamond, fade_window, fit, hline, icon, panel, pulse, rrect, shimmer_grad,
                    spark, stars, typed)

# ═════════════════════════════════════════════════════════════════ HERO
ROLES = ["Informatics Student", "Science & Technology Researcher",
         "Building AI from Indonesia for the World", "Per Aspera Ad Astra"]


def hero() -> str:
    W, H = 900, 214
    d = Doc(W, H + 8, "CANDRA — Informatics Student, Science & Technology Researcher, Building AI from Indonesia for the World")
    d.d(shimmer_grad("shim", band=640, dur=7.5))
    d.d('<radialGradient id="hg" cx=".5" cy="0" r=".8"><stop offset="0" stop-color="#D4AF37" stop-opacity=".30"/>'
        '<stop offset="1" stop-color="#D4AF37" stop-opacity="0"/></radialGradient>')
    d.add(panel(W, H, 18, dur=12))
    d.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="url(#hg)"/>')
    d.add(stars(70, 16, 16, W - 16, H - 16, seed=11))
    d.add(corners(W, H))

    word, sz, tr = "CANDRA", 84, 16
    ww = d.width(CZB, word, sz, tr)
    sp_r, gap = 17, 34
    x0 = (W - (ww + gap + sp_r * 2)) / 2
    base = 100
    d.add(d.text(CZB, word, x0, base, sz, "url(#shim)", tr))
    d.add(spark(x0 + ww + gap + sp_r, base - sz * .35, sp_r, GOLD_L, rot=360, dur=5))

    cx = W / 2
    d.add(hline(cx - 200, cx - 14, 124, "lin"), hline(cx + 14, cx + 200, 124, "lout"), diamond(cx, 124, 4.2))

    # typing roles (loop)
    size, tr2, y = 22, 1.2, 168
    plan, t = [], 0.4
    for s in ROLES:
        n = len(s)
        t_hold = t + n * .06 + 1.8
        t_end = t_hold + n * .022
        plan.append((s, t, t_hold, t_end))
        t = t_end + .4
    T = round(t + .2, 2)
    caret_x, caret_vis = [], [(0, 0)]
    for k, (s, t0, t_hold, t_end) in enumerate(plan):
        left = (W - d.width(MONO, s, size, tr2)) / 2
        g, ev, (a, b) = typed(d, MONO, s, left, y, size, GOLD_L, T, t0, .06, t_hold, .022, tr2)
        d.add(g)
        if not caret_x:
            caret_x.append((0, ev[0][1]))
        caret_x += ev
        caret_vis += [(a - .05, 1), (b + .12, 0)]
    d.add(f'<rect y="{y - 20}" width="2.6" height="26" rx="1" fill="{GOLD_P}" opacity="0">'
          f'{anim_d("x", caret_x, T)}{anim_d("opacity", caret_vis, T)}</rect>')
    return d.render()


# ═════════════════════════════════════════════════════════════════ BADGES
BADGES = [("tensorflow", "AI ENTHUSIAST"), ("laravel", "BACK-END"),
          ("opensourceinitiative", "OPEN SOURCE"), ("kalilinux", "CYBER SECURITY")]


def badges() -> str:
    W, H = 900, 62
    d = Doc(W, H, "AI Enthusiast · Back-End · Open Source · Cyber Security (Indonesia)")
    d.d(shimmer_grad("shim", band=170, dur=5))
    size, tr, ph, pad, ic, gap = 12, 2.4, 36, 18, 16, 14
    ws = [pad + ic + 10 + d.width(CZB, t, size, tr) + pad for _, t in BADGES]
    ws[-1] += 32
    x = (W - sum(ws) - gap * (len(ws) - 1)) / 2
    y = (H - ph) / 2
    for i, ((ico, t), w) in enumerate(zip(BADGES, ws)):
        p = rrect(x + .5, y + .5, w - 1, ph - 1, ph / 2 - .5)
        d.add(f'<path d="{p}" fill="#0b0905"/>'
              f'<path d="{p}" fill="none" stroke="url(#gold)" stroke-width="1.1" stroke-opacity=".5">{pulse("stroke-opacity", .3, 1, 4.5, i * 1.1)}</path>')
        d.add(icon(ico, x + pad, y + (ph - ic) / 2, ic))
        tx = x + pad + ic + 10
        d.add(d.text(CZB, t, tx, baseline(CZB, size, y + ph / 2), size, "url(#shim)", tr))
        if i == len(BADGES) - 1:  # bendera Indonesia (digambar, emoji tidak bisa di-outline)
            fx, fy = tx + d.width(CZB, t, size, tr) + 10, y + ph / 2 - 7
            d.add(f'<clipPath id="fl"><rect x="{fx:.1f}" y="{fy:.1f}" width="22" height="14" rx="2.5"/></clipPath>'
                  f'<g clip-path="url(#fl)"><rect x="{fx:.1f}" y="{fy:.1f}" width="22" height="7" fill="#E70011"/>'
                  f'<rect x="{fx:.1f}" y="{fy + 7:.1f}" width="22" height="7" fill="#F4F4F4"/></g>'
                  f'<rect x="{fx:.1f}" y="{fy:.1f}" width="22" height="14" rx="2.5" fill="none" stroke="{GOLD}" stroke-opacity=".5"/>')
        x += w + gap
    return d.render()


# ═════════════════════════════════════════════════════════════════ NAV
def nav(label: str, idx: int = 0, w: int = 142, h: int = 38) -> str:
    d = Doc(w, h, f"Jump to {label.title()}")
    d.d(shimmer_grad("shim", band=150, dur=4.5, begin=idx * .7))
    d.add(panel(w, h, h / 2, dur=7, begin=idx * 1.2))
    d.add(diamond(14, h / 2, 2.2, GOLD_D), diamond(w - 14, h / 2, 2.2, GOLD_D))
    d.add(d.text(CZB, label, w / 2, baseline(CZB, 12, h / 2), 12, "url(#shim)", 3, anchor="middle"))
    return d.render()


def nav_top() -> str:
    w, h = 104, 36
    d = Doc(w, h, "Back to top")
    d.d(shimmer_grad("shim", band=150, dur=4.5))
    d.add(panel(w, h, h / 2, dur=7))
    d.add(f'<path d="M24,22L29,15L34,22" fill="none" stroke="{GOLD_L}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
          f'<animateTransform attributeName="transform" type="translate" values="0 1.5;0 -1.5;0 1.5" dur="1.8s" repeatCount="indefinite"/></path>')
    d.add(d.text(CZB, "TOP", 46, baseline(CZB, 12, h / 2), 12, "url(#shim)", 3))
    return d.render()


# ═════════════════════════════════════════════════════════════════ SECTION TITLE
def title(text: str, idx: int = 0) -> str:
    W, H = 900, 64
    d = Doc(W, H + 10, text.title())
    d.d(shimmer_grad("shim", band=560, dur=8, begin=idx))
    d.add(panel(W, H, 14, border_op=.4, light=False))
    shown = text.replace(" ", "  ")
    size, tr = 22, 11
    tw = d.width(CZB, shown, size, tr)
    L, R = W / 2 - tw / 2, W / 2 + tw / 2
    cy = H / 2
    d.add(d.text(CZB, shown, W / 2, baseline(CZB, size, cy), size, "url(#shim)", tr, anchor="middle"))
    d.add(hline(34, L - 56, cy, "lin"), hline(R + 56, W - 34, cy, "lout"))
    d.add(diamond(L - 56, cy, 3.2, GOLD), diamond(R + 56, cy, 3.2, GOLD))
    d.add(spark(L - 30, cy, 6.5, GOLD_L, dur=3.6, begin=idx), spark(R + 30, cy, 6.5, GOLD_L, dur=3.6, begin=idx + 1.2))
    for x0, x1, k in ((34, L - 56, 0), (R + 56, W - 34, 1)):  # percikan yang berjalan di garis
        a, b = (x0, x1) if k == 0 else (x1, x0)
        d.add(f'<circle cy="{cy}" r="1.7" fill="{GOLD_P}"><animate attributeName="cx" from="{a:.1f}" to="{b:.1f}" dur="3.6s" '
              f'begin="-{idx * .9 + k * 1.8:.1f}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;1;0" dur="3.6s" begin="-{idx * .9 + k * 1.8:.1f}s" repeatCount="indefinite"/></circle>')
    return d.render()


# ═════════════════════════════════════════════════════════════════ DIVIDER
def divider() -> str:
    W, H = 900, 24
    d = Doc(W, H, "divider")
    cx, cy = W / 2, H / 2
    d.add(hline(70, cx - 20, cy, "lin"), hline(cx + 20, W - 70, cy, "lout"))
    d.add(diamond(cx, cy, 5), diamond(cx - 16, cy, 2, GOLD_D), diamond(cx + 16, cy, 2, GOLD_D))
    d.add(spark(70, cy, 4, GOLD_D, breathe=False), spark(W - 70, cy, 4, GOLD_D, breathe=False))
    d.add(f'<circle cy="{cy}" r="2" fill="{GOLD_P}"><animate attributeName="cx" values="70;{cx - 24:g};{cx + 24:g};{W - 70}" '
          f'keyTimes="0;.42;.58;1" dur="7s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="0;1;.2;1;0" dur="7s" repeatCount="indefinite"/></circle>')
    return d.render()


# ═════════════════════════════════════════════════════════════════ QUOTE
QUOTES = ["Through hardships to the stars.",
          "Curiosity is the engine, code is the vehicle.",
          "Research deeply, build boldly, share openly."]


def quote() -> str:
    W, H = 900, 92
    d = Doc(W, H + 10, "Vision — " + " ".join(QUOTES))
    d.d(shimmer_grad("shim", band=520, dur=9))
    d.add(panel(W, H, 16, dur=15))
    d.add(stars(26, 20, 12, W - 20, H - 12, seed=3, sparkles=2))
    slot = 4.6
    T = slot * len(QUOTES)
    for i, q in enumerate(QUOTES):
        sz = fit(d, CZ, q, 700, 23)
        g = d.text(CZ, q, W / 2, baseline(CZ, sz, H / 2), sz, "url(#shim)", 1.2, anchor="middle")
        d.add(f'<g opacity="0">{fade_window(T, i * slot, (i + 1) * slot, .7)}{g}</g>')
    d.add(spark(46, H / 2, 7, GOLD_L, dur=4), spark(W - 46, H / 2, 7, GOLD_L, dur=4, begin=2))
    d.add(hline(70, 150, H / 2, "lin"), hline(W - 150, W - 70, H / 2, "lout"))
    return d.render()


# ═════════════════════════════════════════════════════════════════ FOOTER
def _ridge(seed: int, base: float, amp: float, W: int, rough: float = .55, iters: int = 5, n0: int = 7):
    """Siluet pegunungan lewat midpoint displacement (lebih natural daripada gigi gergaji)."""
    rnd = random.Random(seed)
    pts = [(-20 + i * (W + 40) / (n0 - 1), rnd.uniform(.3, 1) * amp) for i in range(n0)]
    disp = amp * .5
    for _ in range(iters):
        new = []
        for (x0, h0), (x1, h1) in zip(pts, pts[1:]):
            new += [(x0, h0), ((x0 + x1) / 2, (h0 + h1) / 2 + rnd.uniform(-1, 1) * disp)]
        pts = new + [pts[-1]]
        disp *= rough
    return [(x, base - max(0.0, min(h, amp * 1.15))) for x, h in pts]


def footer() -> str:
    W, H = 900, 252
    d = Doc(W, H + 10, "PER ASPERA AD ASTRA — through hardships to the stars")
    d.d(shimmer_grad("shim", band=700, dur=8))
    d.d('<linearGradient id="tail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF1C1" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#FFF1C1" stop-opacity="1"/></linearGradient>')
    pth = rrect(.5, .5, W - 1, H - 1, 18)
    d.d(f'<clipPath id="pc"><path d="{pth}"/></clipPath>')
    d.add(f'<path d="{pth}" fill="url(#panelbg)"/>')
    d.add(f'<g clip-path="url(#pc)">')
    d.d('<radialGradient id="fg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#D4AF37" stop-opacity=".16"/>'
        '<stop offset="1" stop-color="#D4AF37" stop-opacity="0"/></radialGradient>')
    d.add(f'<ellipse cx="{W / 2}" cy="118" rx="400" ry="110" fill="url(#fg)"/>')
    d.add(stars(90, 14, 14, W - 14, 160, seed=21, sparkles=6))
    d.add('<g opacity="0"><g transform="translate(-60 -10)">'
          '<animateTransform attributeName="transform" type="translate" values="120 10;560 120;560 120" keyTimes="0;.13;1" dur="9s" repeatCount="indefinite"/>'
          '<g transform="rotate(24)"><rect x="-80" y="-.7" width="80" height="1.4" fill="url(#tail)"/>'
          f'<circle r="2" fill="{GOLD_P}"/></g></g>'
          '<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.02;.13;1" dur="9s" repeatCount="indefinite"/></g>')
    for seed, base, amp, fill, op in ((5, 204, 50, "#0d0a05", .3), (9, 222, 44, "#090704", .5), (14, 244, 34, "#040403", .85)):
        pts = _ridge(seed, base, amp, W)
        poly = "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f"L{W + 20},{H}L-20,{H}Z"
        d.add(f'<path d="{poly}" fill="{fill}"/>'
              f'<path d="M{"L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="none" stroke="url(#gold)" stroke-opacity="{op}" stroke-linejoin="round"/>')
    d.add("</g>")
    d.add(f'<path d="{pth}" fill="none" stroke="url(#gold)" stroke-opacity=".55"/>', corners(W, H, bottom=False))
    d.add(d.text(CZB, "PER ASPERA AD ASTRA", W / 2, 104, 30, "url(#shim)", 12, anchor="middle"))
    d.add(hline(W / 2 - 150, W / 2 - 12, 122, "lin"), hline(W / 2 + 12, W / 2 + 150, 122, "lout"), diamond(W / 2, 122, 3.6))
    d.add(d.text(MONO, "through hardships to the stars", W / 2, 146, 11.5, GOLD_D, 3.4, anchor="middle"))
    return d.render()


# ═════════════════════════════════════════════════════════════════ CONNECT BUTTONS
LINKS = {"github": ("github", "GITHUB"), "email": ("gmail", "EMAIL"),
         "linkedin": ("linkedin", "LINKEDIN"), "instagram": ("instagram", "INSTAGRAM")}


def connect(kind: str, idx: int = 0) -> str:
    ico, label = LINKS[kind]
    W, H = 216, 54
    d = Doc(W, H, f"Connect — {label.title()}")
    d.d(shimmer_grad("shim", band=190, dur=5, begin=idx * 1.1))
    d.add(panel(W, H, H / 2, dur=8, begin=idx * 2))
    tw = d.width(CZB, label, 13, 3.2)
    x0 = (W - (22 + 14 + tw)) / 2
    d.add(icon(ico, x0, H / 2 - 11, 22))
    d.add(d.text(CZB, label, x0 + 36, baseline(CZB, 13, H / 2), 13, "url(#shim)", 3.2))
    return d.render()

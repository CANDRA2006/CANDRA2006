"""a_cards — kartu status holo, terminal, dan tech arsenal."""
from __future__ import annotations

from svgkit import (CZB, GOLD, GOLD_D, GOLD_L, GOLD_P, MONO, MONOB, MUTED, TXT, Doc, anim_d, baseline, corners,
                    diamond, hline, icon, panel, rrect, shimmer_grad, spark, stars, typed, _n)

# ═════════════════════════════════════════════════════════════════ STATUS (holo cards)
STATUS = {
    "explore": ("CURRENTLY EXPLORING", ["Science & Technology", "Research"]),
    "master": ("CURRENTLY MASTERING", ["Penetration", "Testing"]),
    "collab": ("OPEN TO COLLABORATE", ["Open Source", "Projects"]),
}
SW, SH = 296, 128


def _ic_explore() -> str:
    return (f'<circle r="25" fill="none" stroke="{GOLD}" stroke-opacity=".55"/>'
            f'<circle r="16" fill="none" stroke="{GOLD_D}" stroke-width="1.2" stroke-dasharray="2 5">'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="18s" repeatCount="indefinite"/></circle>'
            + spark(0, 0, 10.5, GOLD_L, rot=360, dur=4)
            + f'<circle r="2.9" fill="{GOLD_P}"><animateMotion dur="7s" repeatCount="indefinite" '
              f'path="M-25,0A25,25 0 1,1 25,0A25,25 0 1,1 -25,0"/></circle>')


def _ic_master() -> str:
    return (f'<circle r="25" fill="none" stroke="{GOLD}" stroke-opacity=".55"/>'
            f'<circle r="14" fill="none" stroke="{GOLD}" stroke-opacity=".3"/>'
            f'<path d="M0,-25V-19M0,25V19M-25,0H-19M25,0H19" stroke="{GOLD_L}" stroke-width="1.4"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="3.6s" repeatCount="indefinite"/>'
            f'<path d="M0,0L25,0A25,25 0 0,0 21.65,-12.5Z" fill="{GOLD}" fill-opacity=".38"/>'
            f'<path d="M0,0H25" stroke="{GOLD_P}" stroke-width="1.3"/></g>'
            f'<circle r="2.3" fill="{GOLD_P}"/>'
            f'<circle cx="11" cy="-9" r="2" fill="{GOLD_L}"><animate attributeName="opacity" values="1;.1;1" dur="3.6s" repeatCount="indefinite"/></circle>'
            f'<circle cx="-13" cy="8" r="2" fill="{GOLD_L}"><animate attributeName="opacity" values="1;.1;1" dur="3.6s" begin="-1.8s" repeatCount="indefinite"/></circle>')


def _ic_collab() -> str:
    nodes = [(-7, -20), (-7, 4), (-7, 21), (13, -8)]
    out = (f'<circle r="25" fill="none" stroke="{GOLD}" stroke-opacity=".55"/>'
           f'<path d="M-7,-20V21M-7,4C-7,-4 13,0 13,-8V-12C13,-18 -7,-14 -7,-20" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/>')
    for i, (x, y) in enumerate(nodes):
        out += (f'<circle cx="{x}" cy="{y}" r="3.8" fill="#0a0a0a" stroke="{GOLD_L}" stroke-width="1.6"/>'
                f'<circle cx="{x}" cy="{y}" r="1.7" fill="{GOLD_P}"><animate attributeName="opacity" values="1;.15;1" dur="3.2s" begin="-{i * .8}s" repeatCount="indefinite"/></circle>')
    return out


ICONS_STATUS = {"explore": _ic_explore, "master": _ic_master, "collab": _ic_collab}


def status(kind: str, idx: int = 0) -> str:
    label, lines = STATUS[kind]
    d = Doc(SW, SH, f"{label.title()}: {' '.join(lines)}")
    d.d(shimmer_grad("shim", band=260, dur=6, begin=idx * 2))
    d.d('<linearGradient id="holo" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="420" y2="0" gradientTransform="rotate(24)" spreadMethod="repeat">'
        '<stop offset="0" stop-color="#FFF1C1" stop-opacity="0"/><stop offset=".38" stop-color="#FFF1C1" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#F5D06F" stop-opacity=".20"/><stop offset=".58" stop-color="#9FE6E0" stop-opacity=".10"/>'
        '<stop offset=".66" stop-color="#D9B8FF" stop-opacity=".09"/><stop offset=".78" stop-color="#FFF1C1" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#FFF1C1" stop-opacity="0"/>'
        f'<animate attributeName="x1" from="0" to="420" dur="7s" begin="-{idx * 2.3}s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" from="420" to="840" dur="7s" begin="-{idx * 2.3}s" repeatCount="indefinite"/></linearGradient>')
    d.add(panel(SW, SH, 16, dur=10, begin=idx * 3.3))
    d.add(f'<path d="{rrect(.5, .5, SW - 1, SH - 1, 16)}" fill="url(#holo)"/>')
    d.add(stars(14, 10, 10, SW - 10, SH - 10, seed=40 + idx, sparkles=2))
    d.add(corners(SW, SH, 9, 12, .5, 1))
    d.add(f'<g transform="translate(48 64)">{ICONS_STATUS[kind]()}</g>')
    d.add(d.text(MONOB, label, 92, 45, 10, GOLD, 1.7))
    d.add(hline(92, 92 + 52, 54, "lout", 1, .8))
    size = min(_fit_size(d, s) for _, ls in STATUS.values() for s in ls)
    for i, s in enumerate(lines):
        d.add(d.text(CZB, s, 92, 78 + i * 23, size, "url(#shim)", .6))
    return d.render()


def _fit_size(d: Doc, s: str) -> float:
    size = 17.0
    while d.width(CZB, s, size, .6) > SW - 92 - 16 and size > 11:
        size -= .5
    return size


# ═════════════════════════════════════════════════════════════════ TERMINAL
def terminal() -> str:
    W, H = 900, 314
    d = Doc(W, H, "Terminal — whoami: candra, informatics student, AI builder, security learner. "
                  "Mission: Building AI from Indonesia for the World.")
    d.d(shimmer_grad("shim", band=420, dur=6))
    d.add(panel(W, H, 14, dur=16))
    d.add(f'<path d="M1,36H{W - 1}" stroke="{GOLD}" stroke-opacity=".22"/>')
    d.add('<rect x="1" y="1" width="898" height="34" rx="13" fill="#17130a" opacity=".9"/>')
    for i, c in enumerate((GOLD, GOLD_D, "#55503f")):
        d.add(f'<circle cx="{26 + i * 20}" cy="18" r="5.5" fill="{c}"/>')
    d.add(d.text(MONO, "candra@nusantara — zsh", W / 2, 22, 11.5, MUTED, .8, anchor="middle"))

    size, lh, left, y0 = 15, 23, 30, 68
    adv = MONO.adv("a", size)
    script = [("cmd", "whoami"),
              ("out", "candra :: informatics student · AI builder · security learner"),
              ("cmd", "cat mission.txt"),
              ("out", "Building AI from Indonesia for the World."),
              ("cmd", "./status --now"),
              ("st", ("[+]", "exploring", "science & technology research")),
              ("st", ("[~]", "mastering", "penetration testing")),
              ("st", ("[+]", "open to", "open source collaboration")),
              ("cmd", "echo $MOTTO"),
              ("out", "Per aspera ad astra"),
              ("prompt", "")]
    # ── jadwal
    t, row, plan = .6, 0, []
    for kind, val in script:
        if kind in ("cmd", "prompt"):
            plan.append([kind, val, row, t, t + .14])
            if kind == "cmd":
                t = t + .14 + len(val) * .06 + .45
            else:
                t += .3
        else:
            plan.append([kind, val, row, t, t])
            t += .22
        row += 1
    T_end_hold = t + 4.8
    T = round(T_end_hold + .4, 2)
    vanish = T - .4
    cx, cy, cv = [(0, left + 2 * adv)], [(0, y0)], [(0, 0)]
    for kind, val, r, ta, tb in plan:
        y = y0 + r * lh
        if kind in ("cmd", "prompt"):
            d.add(f'<g opacity="0">{anim_d("opacity", [(0, 0), (ta, 1), (vanish, 0)], T)}'
                  f'{d.text(MONOB, "$", left, y, size, GOLD)}</g>')
            cy.append((ta, y))
            cx.append((ta, left + 2 * adv))
            if kind == "cmd":
                g, ev, (a, b) = typed(d, MONO, val, left + 2 * adv, y, size, TXT, T, tb, .06, vanish)
                d.add(g)
                cx += ev
                cv += [(ta, 1), (tb + len(val) * .06 + .25, 0)]
            else:
                cv += [(ta, 1), (vanish, 0)]
            continue
        if kind == "out":
            body = d.text(MONO, val, left, y, size, GOLD_P)
        else:
            mk, lab, rest = val
            body = (d.text(MONOB, mk, left, y, size, GOLD_L) + d.text(MONO, lab, left + 4 * adv, y, size, GOLD)
                    + d.text(MONO, rest, left + 14 * adv, y, size, TXT))
        d.add(f'<g opacity="0">{anim_d("opacity", [(0, 0), (ta, 1), (vanish, 0)], T)}{body}</g>')
    d.add(f'<rect width="{_n(adv * .9)}" height="{size + 3}" fill="{GOLD_L}" opacity="0">'
          f'{anim_d("x", cx, T)}{anim_d("y", [(t_, y_ - size + 1) for t_, y_ in cy], T)}{anim_d("opacity", cv, T)}'
          f'<animate attributeName="fill-opacity" values="1;1;.1;.1" keyTimes="0;.5;.5;1" calcMode="discrete" dur=".9s" repeatCount="indefinite"/></rect>')
    return d.render()


# ═════════════════════════════════════════════════════════════════ TECH ARSENAL
ROWS = [
    ("LANGUAGES", [("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), ("c", "C"),
                   ("cplusplus", "C++"), ("openjdk", "Java"), ("php", "PHP"), ("html5", "HTML"), ("css3", "CSS")]),
    ("FRAMEWORKS & AI", [("react", "React"), ("nextdotjs", "Next.js"), ("nodedotjs", "Node.js"), ("laravel", "Laravel"),
                         ("tailwindcss", "Tailwind"), ("flask", "Flask"), ("tensorflow", "TensorFlow"), ("pytorch", "PyTorch")]),
    ("TOOLS & PLATFORMS", [("git", "Git"), ("github", "GitHub"), ("linux", "Linux"), ("docker", "Docker"),
                           ("postgresql", "PostgreSQL"), ("mysql", "MySQL"), ("visualstudiocode", "VS Code"),
                           ("unrealengine", "Unreal"), ("figma", "Figma"), ("blender", "Blender"), ("vercel", "Vercel")]),
]


def arsenal() -> str:
    tile, pitch, row_h = 62, 74, 134
    W, H = 900, 22 + len(ROWS) * row_h
    d = Doc(W, H, "Tech arsenal: " + "; ".join(f"{r}: " + ", ".join(n for _, n in items) for r, items in ROWS))
    d.d(shimmer_grad("shim", band=420, dur=7))
    d.add(panel(W, H, 18, dur=20))
    d.add(stars(60, 16, 16, W - 16, H - 16, seed=77, sparkles=5))
    d.add(corners(W, H))
    for r, (name, items) in enumerate(ROWS):
        y = 20 + r * row_h
        tw = d.width(CZB, name, 12.5, 7)
        d.add(d.text(CZB, name, W / 2, baseline(CZB, 12.5, y + 14), 12.5, "url(#shim)", 7, anchor="middle"))
        d.add(hline(60, W / 2 - tw / 2 - 26, y + 14, "lin"), hline(W / 2 + tw / 2 + 26, W - 60, y + 14, "lout"))
        d.add(diamond(W / 2 - tw / 2 - 26, y + 14, 3), diamond(W / 2 + tw / 2 + 26, y + 14, 3))
        x0 = (W - (len(items) * pitch - (pitch - tile))) / 2
        for c, (slug, label) in enumerate(items):
            x, ty = x0 + c * pitch, y + 36
            b = f"{c * .22 + r * .7:.2f}s"
            kt = 'keyTimes="0;.06;.22;1" dur="6s" repeatCount="indefinite"'
            p = rrect(x + .5, ty + .5, tile - 1, tile - 1, 15)
            d.add(f'<path d="{p}" fill="#0e0b06"/>'
                  f'<path d="{p}" fill="{GOLD}" opacity="0"><animate attributeName="opacity" values="0;.14;0;0" {kt} begin="{b}"/></path>'
                  f'<path d="{p}" fill="none" stroke="url(#gold)" stroke-width="1.1" stroke-opacity=".3">'
                  f'<animate attributeName="stroke-opacity" values=".3;1;.3;.3" {kt} begin="{b}"/></path>')
            d.add(icon(slug, x + (tile - 30) / 2, ty + (tile - 30) / 2, 30, extra='fill-opacity=".85"')
                  .replace("/>", f'><animate attributeName="fill-opacity" values=".85;1;.85;.85" {kt} begin="{b}"/></path>'))
            d.add(d.text(MONO, label, x + tile / 2, ty + tile + 17, 10, "#B9A25A", .3, anchor="middle"))
    return d.render()

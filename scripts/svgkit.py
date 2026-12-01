"""svgkit — mini toolkit untuk SVG animasi buatan tangan.

Semua teks di-outline jadi path (font Cinzel + JetBrains Mono ikut di scripts/fonts),
jadi tampilannya identik di semua perangkat. GitHub memblokir font & gambar eksternal
di dalam SVG, makanya teksnya tidak boleh bergantung pada font sistem.
"""
from __future__ import annotations

import html
import json
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE / "fonts"

# ── palette: black & gold ────────────────────────────────────────────────────
GOLD, GOLD_L, GOLD_P, GOLD_D = "#D4AF37", "#F5D06F", "#FFF1C1", "#8A6D1F"
INK, TXT, MUTED = "#050505", "#EDEDED", "#8A8A8A"

esc = lambda s: html.escape(s, quote=True)  # noqa: E731


def _n(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


# ── fonts ───────────────────────────────────────────────────────────────────
class Face:
    def __init__(self, fname: str, prefix: str):
        self.tt = TTFont(str(FONT_DIR / fname))
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.hmtx = self.tt["hmtx"]
        self.upm = self.tt["head"].unitsPerEm
        self.prefix = prefix
        self.cap = self.tt["OS/2"].sCapHeight / self.upm

    def adv(self, ch: str, size: float) -> float:
        g = self.cmap.get(ord(ch))
        return (self.hmtx[g][0] if g else self.upm * 0.5) * size / self.upm

    def outline(self, ch: str, size: float) -> str:
        g = self.cmap.get(ord(ch))
        if not g:
            return ""
        sc = size / self.upm
        pen = SVGPathPen(self.gs, ntos=_n)
        self.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, 0, 0)))
        return pen.getCommands()


CZ = Face("cinzel-latin-400-normal.woff", "cz")        # Cinzel regular
CZB = Face("cinzel-latin-700-normal.woff", "cb")       # Cinzel bold
MONO = Face("jetbrains-mono-latin-400-normal.woff", "mo")
MONOB = Face("jetbrains-mono-latin-700-normal.woff", "mb")

ICONS = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))  # simple-icons (CC0)


def icon(name: str, x: float, y: float, size: float, fill: str = "url(#goldv)", extra: str = "") -> str:
    return (f'<path transform="translate({_n(x)} {_n(y)}) scale({size / 24:.4f})" '
            f'd="{ICONS[name]}" fill="{fill}" {extra}/>')


def baseline(face: Face, size: float, cy: float) -> float:
    """y baseline supaya huruf kapital berpusat vertikal di cy."""
    return cy + face.cap * size / 2


# ── animation helpers ────────────────────────────────────────────────────────
def anim_d(attr: str, events, T: float, begin: str = "0s") -> str:
    """Animasi diskrit. events = [(detik, nilai), ...]; event pertama harus di t=0."""
    ev, last = [], -1.0
    for i, (t, v) in enumerate(events):
        t = 0.0 if i == 0 else max(t, last + 1e-3)
        if t >= T:
            raise ValueError(f"event {attr}@{t:.3f}s melewati siklus {T}s")
        ev.append((t, v))
        last = t
    f = lambda v: _n(v) if isinstance(v, (int, float)) else str(v)  # noqa: E731
    vals = ";".join(f(v) for _, v in ev) + ";" + f(ev[-1][1])
    kts = ";".join(f"{t / T:.5f}" for t, _ in ev) + ";1"
    return (f'<animate attributeName="{attr}" values="{vals}" keyTimes="{kts}" calcMode="discrete" '
            f'dur="{_n(T)}s" begin="{begin}" repeatCount="indefinite"/>')


def pulse(attr: str, lo, hi, dur: float, begin: float = 0.0) -> str:
    return (f'<animate attributeName="{attr}" values="{lo};{hi};{lo}" dur="{dur}s" '
            f'begin="-{begin:.2f}s" repeatCount="indefinite"/>')


# ── document ────────────────────────────────────────────────────────────────
class Doc:
    def __init__(self, w: int, h: int, title: str, desc: str = ""):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.defs, self.body, self._g, self._n = [], [], {}, 0

    def uid(self, p: str = "u") -> str:
        self._n += 1
        return f"{p}{self._n}"

    def d(self, s: str):
        self.defs.append(s)

    def add(self, *s: str):
        self.body.extend(s)

    def layout(self, face: Face, s: str, size: float, tracking: float = 0.0):
        xs, x = [], 0.0
        for ch in s:
            xs.append(x)
            x += face.adv(ch, size) + tracking
        return xs, max(0.0, x - tracking)

    def width(self, face: Face, s: str, size: float, tracking: float = 0.0) -> float:
        return self.layout(face, s, size, tracking)[1]

    def _glyph(self, face: Face, ch: str, size: float):
        key = (face.prefix, ch, size)
        if key not in self._g:
            d = face.outline(ch, size)
            self._g[key] = (f"{face.prefix}{int(size * 10)}_{ord(ch):x}", d) if d else (None, "")
        return self._g[key][0]

    def text(self, face: Face, s: str, x: float, y: float, size: float, fill: str,
             tracking: float = 0.0, anchor: str = "start", attrs: str = "", per_char=None) -> str:
        xs, wd = self.layout(face, s, size, tracking)
        x0 = x - wd / 2 if anchor == "middle" else (x - wd if anchor == "end" else x)
        uses = []
        for i, (ch, dx) in enumerate(zip(s, xs)):
            if ch == " ":
                continue
            gid = self._glyph(face, ch, size)
            if not gid:
                continue
            kids = per_char(i, ch) if per_char else ""
            tag = f'<use href="#{gid}" x="{x0 + dx:.2f}" y="{y:.2f}"'
            uses.append(f"{tag}>{kids}</use>" if kids else f"{tag}/>")
        return f'<g fill="{fill}"{" " + attrs if attrs else ""}>{"".join(uses)}</g>'

    def render(self) -> str:
        glyphs = "".join(f'<path id="{gid}" d="{d}"/>' for gid, d in sorted(set(self._g.values()),
                         key=lambda t: str(t[0])) if gid)
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.title)}">'
                f'<title>{esc(self.title)}</title>'
                + (f"<desc>{esc(self.desc)}</desc>" if self.desc else ""))
        return (head + "<defs>" + STD_DEFS + "".join(self.defs) + glyphs + "</defs>"
                + "".join(self.body) + "</svg>\n")


# ── shared defs ─────────────────────────────────────────────────────────────
def _stops(*pairs) -> str:
    return "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>"
                   for o, c, a in pairs)


STD_DEFS = (
    f'<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">{_stops((0, GOLD_D, None), (.3, GOLD, None), (.5, GOLD_L, None), (.7, GOLD, None), (1, GOLD_D, None))}</linearGradient>'
    f'<linearGradient id="goldv" x1="0" y1="0" x2="0" y2="1">{_stops((0, GOLD_P, None), (.45, GOLD_L, None), (1, GOLD, None))}</linearGradient>'
    f'<linearGradient id="panelbg" x1="0" y1="0" x2="0" y2="1">{_stops((0, "#15110a", None), (1, "#050504", None))}</linearGradient>'
    f'<linearGradient id="lin" x1="0" y1="0" x2="1" y2="0">{_stops((0, GOLD, 0), (1, GOLD_L, 1))}</linearGradient>'
    f'<linearGradient id="lout" x1="0" y1="0" x2="1" y2="0">{_stops((0, GOLD_L, 1), (1, GOLD, 0))}</linearGradient>'
    '<path id="spk" d="M0-1C.07-.2.2-.07 1 0C.2.07.07.2 0 1C-.07.2-.2.07-1 0C-.2-.07-.07-.2 0-1Z"/>'
)


GOLD_M = "#B08A28"  # tepi gradien shimmer: cukup terang supaya teks tetap terbaca di fase "redup"


def shimmer_grad(gid: str, band: float = 520, dur: float = 7.0, tilt: float = 20, begin: float = 0.0,
                 colors=(GOLD_M, GOLD, GOLD_P, GOLD, GOLD_M)) -> str:
    """Gradien emas yang menyapu terus-menerus (seamless loop). Pakai sebagai fill teks."""
    st = _stops((0, colors[0], None), (.32, colors[1], None), (.5, colors[2], None),
                (.68, colors[3], None), (1, colors[4], None))
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{band:g}" y2="0" '
            f'gradientTransform="rotate({tilt})" spreadMethod="repeat">{st}'
            f'<animate attributeName="x1" from="0" to="{band:g}" dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/>'
            f'<animate attributeName="x2" from="{band:g}" to="{band * 2:g}" dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/>'
            f"</linearGradient>")


def rrect(x, y, w, h, r) -> str:
    g = _n
    return (f"M{g(x + r)},{g(y)}H{g(x + w - r)}A{g(r)},{g(r)} 0 0 1 {g(x + w)},{g(y + r)}V{g(y + h - r)}"
            f"A{g(r)},{g(r)} 0 0 1 {g(x + w - r)},{g(y + h)}H{g(x + r)}A{g(r)},{g(r)} 0 0 1 {g(x)},{g(y + h - r)}"
            f"V{g(y + r)}A{g(r)},{g(r)} 0 0 1 {g(x + r)},{g(y)}Z")


def panel(w: float, h: float, r: float = 18, dur: float = 9.0, begin: float = 0.0,
          fill: str = "url(#panelbg)", border_op: float = .55, light: bool = True) -> str:
    """Kartu gelap berbingkai emas + sinar cahaya yang berkeliling di tepinya."""
    p = rrect(.5, .5, w - 1, h - 1, r)
    out = (f'<path d="{p}" fill="{fill}"/>'
           f'<path d="{p}" fill="none" stroke="url(#gold)" stroke-opacity="{border_op}"/>')
    if light:
        for sw, op in ((5, .14), (1.6, .95)):
            out += (f'<path d="{p}" fill="none" stroke="{GOLD_P}" stroke-opacity="{op}" stroke-width="{sw}" '
                    f'stroke-linecap="round" pathLength="1000" stroke-dasharray="100 900">'
                    f'<animate attributeName="stroke-dashoffset" from="1000" to="0" dur="{dur}s" '
                    f'begin="-{begin}s" repeatCount="indefinite"/></path>')
    return out


def corners(w: float, h: float, m: float = 12, L: float = 20, op: float = .75, sw: float = 1.2,
            bottom: bool = True) -> str:
    p = f"M{m},{m + L}V{m}H{m + L}M{w - m - L},{m}H{w - m}V{m + L}"
    if bottom:
        p += f"M{w - m},{h - m - L}V{h - m}H{w - m - L}M{m + L},{h - m}H{m}V{h - m - L}"
    return f'<path d="{p}" fill="none" stroke="{GOLD}" stroke-opacity="{op}" stroke-width="{sw}"/>'


def stars(n: int, x0: float, y0: float, x1: float, y1: float, seed: int, twinkle: float = .5,
          sparkles: int = 4, palette=(GOLD_L, GOLD, GOLD_P, "#FFFFFF")) -> str:
    rnd, out = random.Random(seed), []
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        r, c, op = rnd.choice((.55, .7, .9, 1.1, 1.4)), rnd.choice(palette), rnd.uniform(.35, .85)
        if rnd.random() < twinkle:
            dur = rnd.uniform(2.4, 6.0)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity="{op:.2f}">'
                       f'<animate attributeName="opacity" values="{op * .15:.2f};{op:.2f};{op * .15:.2f}" '
                       f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></circle>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity="{op * .6:.2f}"/>')
    for _ in range(sparkles):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        s, dur = rnd.uniform(3.5, 7), rnd.uniform(3.5, 6.5)
        out.append(f'<g transform="translate({x:.1f} {y:.1f})" fill="{GOLD_L}"><use href="#spk" opacity="0">'
                   f'<animate attributeName="opacity" values="0;.95;0" dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/>'
                   f'<animateTransform attributeName="transform" type="scale" values="{s * .35:.1f};{s:.1f};{s * .35:.1f}" '
                   f'dur="{dur:.1f}s" begin="-{rnd.uniform(0, dur):.1f}s" repeatCount="indefinite"/></use></g>')
    return "".join(out)


def spark(x: float, y: float, r: float, fill: str = GOLD_L, rot: float = 0, dur: float = 4.0,
          begin: float = 0.0, breathe: bool = True) -> str:
    """Bintang 4 sudut ✦ yang berputar pelan & berdenyut."""
    inner = (f'<use href="#spk" transform="scale({r:g})">'
             + (f'<animateTransform attributeName="transform" type="scale" values="{r * .75:.2f};{r * 1.1:.2f};{r * .75:.2f}" '
                f'dur="{dur}s" begin="-{begin}s" repeatCount="indefinite"/>' if breathe else "") + "</use>")
    if rot:
        inner = (f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="{rot}" '
                 f'dur="{dur * 3}s" repeatCount="indefinite"/>{inner}</g>')
    return f'<g transform="translate({_n(x)} {_n(y)})" fill="{fill}">{inner}</g>'


def hline(x0: float, x1: float, y: float, grad: str, h: float = 1.0, op: float = 1.0) -> str:
    return f'<rect x="{_n(x0)}" y="{_n(y - h / 2)}" width="{_n(x1 - x0)}" height="{_n(h)}" fill="url(#{grad})" opacity="{op}"/>'


def diamond(x: float, y: float, r: float, fill: str = GOLD_L, op: float = 1.0) -> str:
    return f'<path d="M{_n(x)},{_n(y - r)}L{_n(x + r)},{_n(y)}L{_n(x)},{_n(y + r)}L{_n(x - r)},{_n(y)}Z" fill="{fill}" opacity="{op}"/>'


def fit(d: Doc, face: Face, s: str, max_w: float, size: float, min_size: float = 10, tracking: float = 0.0) -> float:
    while size > min_size and d.width(face, s, size, tracking) > max_w:
        size -= .5
    return size


def typed(d: Doc, face: Face, s: str, left: float, y: float, size: float, fill: str, T: float,
          t0: float, dt: float, t_hold: float, erase_dt: float | None = None, tracking: float = 0.0):
    """Teks yang diketik huruf demi huruf (opacity per karakter — paling kompatibel di semua browser).
    Return (svg, event_posisi_caret, (detik_mulai, detik_selesai))."""
    xs, total = d.layout(face, s, size, tracking)
    n = len(s)

    def pc(i, ch):
        t_out = t_hold + (n - i) * erase_dt if erase_dt else t_hold
        return anim_d("opacity", [(0, 0), (t0 + (i + 1) * dt, 1), (t_out, 0)], T)

    g = d.text(face, s, left, y, size, fill, tracking, per_char=pc)
    pos = [left + (xs[k] if k < n else total) for k in range(n + 1)]
    ev = [(t0, pos[0])] + [(t0 + k * dt, pos[k]) for k in range(1, n + 1)]
    if erase_dt:
        ev += [(t_hold + j * erase_dt, pos[n - j]) for j in range(1, n + 1)]
    return g, ev, (t0, (t_hold + n * erase_dt) if erase_dt else t_hold)


def fade_window(T: float, t0: float, t1: float, fade: float = .7, peak: float = 1.0) -> str:
    """Opacity 0 → peak → 0 pada jendela [t0, t1] dalam siklus T (interpolasi linear)."""
    pts = [(0, 0)]
    if t0 > 0:
        pts.append((t0, 0))
    pts += [(t0 + fade, peak), (t1 - fade, peak), (t1, 0)]
    if t1 < T:
        pts.append((T, 0))
    return (f'<animate attributeName="opacity" values="{";".join(_n(v) for _, v in pts)}" '
            f'keyTimes="{";".join(f"{t / T:.5f}" for t, _ in pts)}" dur="{_n(T)}s" repeatCount="indefinite"/>')

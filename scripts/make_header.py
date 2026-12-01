#!/usr/bin/env python3
"""make_header.py — ubah GIF besar (mis. Mikasa.gif) jadi header README berbentuk persegi panjang yang ringan.

Cara pakai (cukup butuh Python + Pillow):

    pip install pillow
    python scripts/make_header.py                  # otomatis pakai Mikasa.gif di folder utama -> assets/header.gif
    python scripts/make_header.py --preview        # intip dulu area crop-nya (header_preview.png)
    python scripts/make_header.py --focus-y 0.3    # geser crop ke atas (0 = atas, 1 = bawah)
    python scripts/make_header.py --ratio 4:1      # lebih tipis (default 3:1)
    python scripts/make_header.py --max-mb 8       # boleh lebih besar = lebih tajam
    python scripts/make_header.py path/lain.gif    # kalau nama/lokasinya beda

Windows: klik dua kali make-header.bat  (Mac/Linux: ./make-header.sh) — sama saja, tanpa ngetik apa-apa.

Yang dilakukan script ini:
  1. crop GIF ke rasio persegi panjang lebar (default 3:1) di sekitar titik fokus yang kamu pilih,
  2. kecilkan ke lebar yang pas untuk README (GitHub menampilkan sekitar 890 px),
  3. pakai satu palet warna global untuk seluruh frame (hemat ukuran, tidak berkedip),
  4. otomatis turunkan skala / jumlah frame / warna sampai ukuran file <= --max-mb.
"""
from __future__ import annotations

import argparse
import io
import math
import sys
import time
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("Pillow belum terpasang. Jalankan:  pip install pillow")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEFAULT_OUT = ROOT / "assets" / "header.gif"
MIN_MS = 20  # browser menganggap delay < 20 ms sebagai 100 ms, jadi jangan lebih cepat dari ini

# (skala lebar, ambil tiap-N frame, jumlah warna) — dicoba berurutan dari yang paling tajam
LADDER = [
    (1.00, 1, 256), (1.00, 1, 160), (1.00, 1, 96),
    (0.90, 1, 128), (0.90, 2, 128), (0.80, 2, 96), (0.70, 2, 96),
    (0.70, 3, 64), (0.60, 3, 64), (0.50, 3, 48), (0.40, 4, 32),
]


def find_source(arg):
    """Tanpa argumen: cari Mikasa.gif di folder utama (sejajar README.md) atau folder kerja."""
    if arg is not None:
        return arg
    for base in (ROOT, Path.cwd()):
        for name in ("Mikasa.gif", "mikasa.gif", "MIKASA.gif"):
            if (base / name).exists():
                return base / name
    gifs = [p for p in ROOT.iterdir() if p.is_file() and p.suffix.lower() == ".gif"]
    if len(gifs) == 1:
        print(f"(memakai {gifs[0].name} — satu-satunya GIF di folder utama)")
        return gifs[0]
    sys.exit("Mikasa.gif tidak ketemu. Taruh di folder utama (sejajar README.md), atau tulis path-nya:\n"
             "    python scripts/make_header.py path/ke/Mikasa.gif")


def parse_ratio(s: str) -> float:
    try:
        a, b = s.replace("x", ":").split(":")
        r = float(a) / float(b)
        assert r > 0
        return r
    except Exception:
        sys.exit(f"--ratio tidak valid: {s!r}. Contoh: 3:1 atau 4:1")


def crop_box(w: int, h: int, ratio: float, fx: float, fy: float, zoom: float):
    """Kotak crop terbesar dengan rasio `ratio` (lebar/tinggi), berpusat di (fx, fy) 0..1."""
    if w / h > ratio:
        bh, bw = h, h * ratio
    else:
        bw, bh = w, w / ratio
    bw, bh = max(8, int(round(bw / zoom))), max(8, int(round(bh / zoom)))
    x0 = int(round(min(max(fx * w - bw / 2, 0), w - bw)))
    y0 = int(round(min(max(fy * h - bh / 2, 0), h - bh)))
    return x0, y0, x0 + bw, y0 + bh


def frame_ms(im: Image.Image) -> int:
    d = int(im.info.get("duration", 100) or 100)
    return 100 if d <= 10 else d  # perilaku browser untuk delay 0/10 ms


def to_rgb(im: Image.Image) -> Image.Image:
    fr = im.convert("RGBA")
    bg = Image.new("RGB", fr.size, (0, 0, 0))  # bagian transparan -> hitam
    bg.paste(fr, mask=fr.getchannel("A"))
    return bg


def read_frames(path: Path, box, size, max_frames: int):
    im = Image.open(path)
    n = getattr(im, "n_frames", 1)
    step = max(1, math.ceil(n / max_frames))
    frames, durs = [], []
    for i in range(n):
        im.seek(i)
        d = frame_ms(im)
        if i % step == 0:
            frames.append(to_rgb(im).crop(box).resize(size, Image.Resampling.LANCZOS))
            durs.append(d)
        else:
            durs[-1] += d  # frame yang dibuang, durasinya digabung ke frame sebelumnya
    return frames, durs, n, step


def decimate(frames, durs, step):
    if step == 1:
        return list(frames), list(durs)
    f2, d2 = [], []
    for i in range(0, len(frames), step):
        f2.append(frames[i])
        d2.append(sum(durs[i:i + step]))
    return f2, d2


def quantize_all(frames, colors: int, dither: bool):
    """Satu palet global untuk semua frame -> tidak berkedip & file lebih kecil."""
    n = len(frames)
    k = min(24, n)
    pick = sorted({round(i * (n - 1) / max(1, k - 1)) for i in range(k)})
    w, h = frames[0].size
    sw = min(w, 360)
    sh = max(1, round(h * sw / w))
    tiles = [frames[i].resize((sw, sh), Image.Resampling.BILINEAR) for i in pick]
    cols = 4
    sheet = Image.new("RGB", (sw * cols, sh * math.ceil(len(tiles) / cols)))
    for j, t in enumerate(tiles):
        sheet.paste(t, ((j % cols) * sw, (j // cols) * sh))
    pal = sheet.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    dm = Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE
    return [f.quantize(palette=pal, dither=dm) for f in frames]


def encode(pframes, durs) -> bytes:
    durs = [max(MIN_MS, int(round(d / 10.0)) * 10) for d in durs]  # GIF menyimpan per 10 ms
    buf = io.BytesIO()
    pframes[0].save(buf, "GIF", save_all=True, append_images=pframes[1:], duration=durs,
                    loop=0, optimize=False, disposal=1)
    return buf.getvalue()


def build(frames, durs, scale, step, colors, dither, sample=None) -> bytes:
    fr, du = decimate(frames, durs, step)
    if sample and len(fr) > sample:  # cukup potongan di tengah untuk memperkirakan ukuran
        s = (len(fr) - sample) // 2
        fr, du = fr[s:s + sample], du[s:s + sample]
    if scale < 1:
        w, h = fr[0].size
        size = (max(16, round(w * scale)), max(16, round(h * scale)))
        fr = [f.resize(size, Image.Resampling.LANCZOS) for f in fr]
    return encode(quantize_all(fr, colors, dither), du)


def search(frames, durs, target: int, dither: bool):
    last = None
    for scale, step, colors in LADDER:
        n_after = math.ceil(len(frames) / step)
        label = f"lebar x{scale:.2f}, tiap {step} frame, {colors} warna"
        est = build(frames, durs, scale, step, colors, dither, sample=36)
        est_total = len(est) * n_after / min(36, n_after)
        print(f"  coba {label:<40} ~{est_total / 1e6:5.1f} MB", end="")
        if est_total > target * 1.02 and (scale, step, colors) != LADDER[-1]:
            print("  (kebesaran)")
            continue
        data = build(frames, durs, scale, step, colors, dither)
        last = (data, label)
        print(f"  -> asli {len(data) / 1e6:.2f} MB", "OK" if len(data) <= target else "masih besar")
        if len(data) <= target:
            return data, label, True
    return (*last, False) if last else (None, "", False)


def make_preview(src: Path, box, out_png: Path):
    im = Image.open(src)
    im.seek(min(getattr(im, "n_frames", 1) - 1, max(0, int(getattr(im, "n_frames", 1) * .35))))
    fr = to_rgb(im)
    full = fr.copy()
    dim = Image.new("RGB", full.size, (0, 0, 0))
    mask = Image.new("L", full.size, 150)
    ImageDraw.Draw(mask).rectangle(box, fill=0)
    full = Image.composite(dim, full, mask)
    ImageDraw.Draw(full).rectangle(box, outline=(212, 175, 55), width=max(2, full.width // 300))
    width = 900
    top = full.resize((width, round(full.height * width / full.width)))
    res = fr.crop(box)
    res = res.resize((width, round(res.height * width / res.width)))
    sheet = Image.new("RGB", (width, top.height + res.height + 14), (13, 17, 23))
    sheet.paste(top, (0, 0))
    sheet.paste(res, (0, top.height + 14))
    sheet.save(out_png)


def main():
    ap = argparse.ArgumentParser(description="GIF besar -> header README persegi panjang yang ringan",
                                 formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument("src", type=Path, nargs="?", default=None, help="GIF sumber (kosong = Mikasa.gif di folder utama)")
    ap.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT, help="file hasil")
    ap.add_argument("--ratio", default="3:1", help="rasio lebar:tinggi header")
    ap.add_argument("--width", type=int, default=0, help="lebar hasil (px). 0 = otomatis, maks 1000")
    ap.add_argument("--focus-x", type=float, default=.5, help="titik fokus horizontal, 0..1")
    ap.add_argument("--focus-y", type=float, default=.5, help="titik fokus vertikal, 0..1")
    ap.add_argument("--zoom", type=float, default=1.0, help=">1 = crop lebih rapat (zoom-in)")
    ap.add_argument("--max-mb", type=float, default=5.0, help="batas ukuran file hasil")
    ap.add_argument("--max-frames", type=int, default=300, help="batas frame yang dibaca (hemat memori)")
    ap.add_argument("--dither", action="store_true", help="aktifkan dithering (lebih halus tapi file lebih besar)")
    ap.add_argument("--preview", action="store_true", help="hanya buat header_preview.png (tampilan crop), tanpa encode")
    a = ap.parse_args()

    a.src = find_source(a.src)
    if not a.src.exists():
        sys.exit(f"File tidak ditemukan: {a.src}")
    ratio = parse_ratio(a.ratio)
    im = Image.open(a.src)
    W, H = im.size
    n = getattr(im, "n_frames", 1)
    print(f"Sumber : {a.src.name}  {W}x{H}, {n} frame, {a.src.stat().st_size / 1e6:.1f} MB")

    box = crop_box(W, H, ratio, a.focus_x, a.focus_y, a.zoom)
    cw, ch = box[2] - box[0], box[3] - box[1]
    out_w = a.width or min(cw, 1000)
    out_h = max(1, round(out_w / ratio))
    print(f"Crop   : x {box[0]}-{box[2]}, y {box[1]}-{box[3]}  ({cw}x{ch})  ->  {out_w}x{out_h}"
          + ("   [peringatan: di-upscale]" if out_w > cw else ""))

    if a.preview:
        png = Path("header_preview.png")
        make_preview(a.src, box, png)
        print(f"Preview: {png.resolve()}  (kotak emas = area yang dipakai; ubah --focus-x/--focus-y/--zoom lalu ulangi)")
        return

    t0 = time.time()
    print("Membaca & memotong frame ...")
    frames, durs, n_src, step0 = read_frames(a.src, box, (out_w, out_h), a.max_frames)
    if step0 > 1:
        print(f"  ({n_src} frame terlalu banyak, diambil tiap {step0} frame supaya hemat memori)")
    print(f"Mengompres ke <= {a.max_mb:g} MB ...")
    data, label, ok = search(frames, durs, int(a.max_mb * 1e6), a.dither)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_bytes(data)
    print(f"\nSelesai dalam {time.time() - t0:.0f} dtk: {a.out}  ({len(data) / 1e6:.2f} MB, {label})")
    if not ok:
        print("Catatan: masih di atas batas. Coba --ratio 4:1, --width 800, atau --zoom 1.3 (lebih sedikit piksel).")
    print("README sudah memakai file itu di baris paling atas. Tinggal commit & push assets/header.gif.")
    print("(Jangan commit Mikasa.gif aslinya yang besar — .gitignore sudah mengabaikannya.)")


if __name__ == "__main__":
    main()

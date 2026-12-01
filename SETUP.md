# ✦ Candra README — Luxe Edition

Isi paket:

```
README.md              ← halaman profil (HTML + markdown, siap pakai)
make-header.bat / .sh  ← klik dua kali: Mikasa.gif → assets/header.gif
preview/preview.html   ← pratinjau lokal dengan animasi (tidak perlu di-commit)
assets/                ← 28 SVG animasi + header.gif (placeholder)
scripts/
  make_header.py       ← Mikasa.gif  →  assets/header.gif  (rasio persegi panjang, otomatis diperkecil)
  build_assets.py      ← bangun ulang semua SVG (kalau mau ganti teks/warna)
  a_core.py, a_cards.py, svgkit.py, icons.json, fonts/
```

## 1. Pasang ke repo profil

Salin **README.md** dan folder **assets/** (plus **scripts/** kalau mau bisa regenerate) ke root repo
`CANDRA2006/CANDRA2006`, lalu commit & push. Gambar di README memakai path relatif (`assets/...`),
jadi tidak perlu ubah apa-apa.

## 2. Header Mikasa (tampil paling atas README)

1. Taruh `Mikasa.gif` di folder utama, sejajar `README.md`.
2. Jalankan salah satu:
   - **Windows:** klik dua kali **`make-header.bat`**
   - **Mac / Linux:** `./make-header.sh`
   - atau di terminal: `pip install pillow` lalu `python scripts/make_header.py`
3. Hasilnya `assets/header.gif` (persegi panjang 3:1, ≤ 5 MB). README sudah memakainya di baris paling atas,
   jadi tinggal commit & push. `Mikasa.gif` asli otomatis diabaikan git (`.gitignore`), jadi aman.

Mau atur posisi crop? Tambahkan opsi di belakang perintah (di Windows lewat terminal, mis. `make-header.bat --focus-y 0.3`):

```bash
python scripts/make_header.py --preview                  # intip area crop → header_preview.png
python scripts/make_header.py --focus-y 0.3              # geser fokus (0 = atas/kiri, 1 = bawah/kanan)
python scripts/make_header.py --focus-x 0.6 --zoom 1.3   # lebih rapat
python scripts/make_header.py --ratio 4:1                # lebih tipis
python scripts/make_header.py --max-mb 8                 # lebih tajam, file lebih besar
```

Script otomatis menurunkan skala/frame/warna secukupnya sampai muat di batas ukuran.
Kalau lebih nyaman tanpa Python: [ezgif.com](https://ezgif.com) → *Crop* (3:1) → *Resize* (lebar ±900) → *Optimize* (lossy),
simpan hasilnya sebagai `assets/header.gif`.

## 3. Ubah teks / warna aset

```bash
pip install fonttools
python scripts/build_assets.py
```

| Mau ubah | Edit |
|---|---|
| teks ketikan di hero | `ROLES` di `scripts/a_core.py` |
| quote yang berganti-ganti | `QUOTES` di `scripts/a_core.py` |
| badge (AI / Back-End / …) | `BADGES` di `scripts/a_core.py` |
| kartu status (exploring / mastering / collab) | `STATUS` di `scripts/a_cards.py` |
| isi terminal | `script = [...]` di fungsi `terminal()` |
| ikon tech stack | `ROWS` di `scripts/a_cards.py` (ikon: `scripts/icons.json`, dari simple-icons) |
| palet emas | konstanta `GOLD*` di `scripts/svgkit.py` |

## Pratinjau lokal

Buka `preview/preview.html` di browser untuk melihat README lengkap **dengan animasinya** sebelum push
(hanya untuk preview — tidak perlu di-commit). Di Windows, kalau `python` tidak dikenali, pakai `py`.

## Kalau gambar tidak muncul di GitHub

Pastikan folder `assets/` ikut ter-commit dan repo berstatus public. Kalau tetap kosong, ubah path relatif jadi URL raw
(Linux / Git Bash):

```bash
sed -i 's#"assets/#"https://raw.githubusercontent.com/candra2006/candra2006/main/assets/#g' README.md
```

## Catatan

- GitHub tidak mengizinkan JavaScript/CSS di README, jadi "interaktif" di sini = animasi SVG (SMIL), pill navigasi
  yang bisa diklik & lompat ke section, toggle `<details>`, dan tooltip. Semua teks SVG sudah di-outline menjadi path,
  jadi tidak butuh font eksternal.
- Kartu statistik, streak, grafik kontribusi, dan snake tetap memakai layanan/URL milikmu yang lama.
- Lisensi: font Cinzel & JetBrains Mono (SIL OFL, file lisensi di `scripts/fonts/`), ikon dari simple-icons (CC0).

# /// script
# requires-python = ">=3.12"
# dependencies = ["opencv-python-headless", "numpy"]
# ///
"""Lembar tambahan untuk teks kecil atau video yang cepat berganti.

    uv run skrip/rapat.py <id>              video: 1 frame/detik; foto: slide ukuran besar
    uv run skrip/rapat.py <id> --fps 4      lebih rapat untuk video pendek dan cepat

Hasil di <media>/<id>/rapat/.
"""
import argparse
import shutil

from ambil_isi import jalankan, lembar, media, stempel
from konfig import MEDIA, program

ap = argparse.ArgumentParser()
ap.add_argument("id")
ap.add_argument("--fps", type=float, default=1)
a = ap.parse_args()
d = MEDIA / a.id
video, foto = media(d)
if not video and not foto:
    raise SystemExit(f"Belum ada media untuk {a.id}. Jalankan ambil_isi.py dulu.")
tujuan = d / "rapat"
shutil.rmtree(tujuan, ignore_errors=True)  # isi folder ini selalu bisa dibuat ulang
tujuan.mkdir()
for v in video:
    f = tujuan / f"_{v.stem}"
    f.mkdir()
    jalankan([program("ffmpeg"), "-y", "-i", v, "-vf", f"setparams=color_primaries=bt709:color_trc=bt709:"
              f"colorspace=bt709,fps={a.fps}:round=up,scale=480:-2", "-q:v", "4", f / "%05d.jpg"])
    gambar = [(f"{stempel(n / a.fps)} ({n / a.fps:.1f}s)", p) for n, p in enumerate(sorted(f.glob("*.jpg")))]
    ls = lembar(gambar, tujuan, v.stem, 12, 4, 480)
    shutil.rmtree(f)
    print(f"{v.name}: {len(gambar)} frame", *ls, sep="\n  ")
if foto:
    print(f"{len(foto)} slide", *lembar([(p.stem, p) for p in foto], tujuan, "slide", 4, 2, 900), sep="\n  ")

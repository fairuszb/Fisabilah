# /// script
# requires-python = ">=3.12"
# ///
"""Tampilkan bahan satu simpanan, lalu daftar gambar yang WAJIB dibuka semuanya.

    uv run skrip/lihat.py          simpanan pertama di antrean yang bahannya sudah siap
    uv run skrip/lihat.py <id>
"""
import sys

from konfig import BEDAH, MEDIA, baca_antrean, baca_peta

antre = baca_antrean()
siap = [i for i in antre if (MEDIA / i / "selesai.json").exists()]
if len(sys.argv) > 1:
    sid = sys.argv[1]
elif siap:
    sid = siap[0]
else:
    sys.exit("Antrean kosong." if not antre else f"{len(antre)} ID di antrean, tetapi belum ada bahannya. "
             "Jalankan ambil_isi.py.")
d, r = MEDIA / sid, baca_peta().get(sid)
if not r:
    sys.exit(f"ID tidak ada di peta_simpanan.csv: {sid}")
if not (d / "selesai.json").exists():
    sys.exit(f"Bahan {sid} belum lengkap. Jalankan: uv run skrip/ambil_isi.py {sid}")
print(f"== {sid} | @{r['akun']} | dugaan kategori: {r['kategori_dugaan']} | antrean {len(antre)}, siap {len(siap)}")
print((d / "bahan.md").read_text(encoding="utf-8"))
print("== CAPTION LENGKAP")
print((d / "caption.txt").read_text(encoding="utf-8").strip() if (d / "caption.txt").exists() else "(tidak ada)")
print("\n== WAJIB DIBUKA SEMUA")
print(*(f"  {p}" for p in sorted(d.glob("kontak*.jpg"))), sep="\n")
print(f"\nTulis hasil bedah ke: {BEDAH / (sid + '.md')}\nLalu: uv run skrip/tuntas.py {sid}")

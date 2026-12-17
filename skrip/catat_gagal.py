# /// script
# requires-python = ">=3.12"
# ///
"""Catat simpanan yang gagal diunduh sebagai BELUM DIVERIFIKASI, tanpa mengarang isinya.

    uv run skrip/catat_gagal.py                semua ID di antrean yang punya error.txt
    uv run skrip/catat_gagal.py <id> "alasan"
"""
import json
import sys

from konfig import BEDAH, MEDIA, baca_antrean, baca_peta, nama_aman
from tuntas import tuntaskan

ISI = """- Alasan: {alasan}

## Ringkasan
**BELUM DIVERIFIKASI.** Media gagal diunduh, jadi isinya tidak dibedah dan tidak dikarang.

## Apa yang dibahas
Tidak diketahui.

## Fungsi / manfaat
Belum bisa dinilai.

## Cara membuat / menerapkan (langkah demi langkah)
Tidak tersedia.

## Alat dan bahan yang dipakai
Tidak tersedia.

## Transkrip singkat (poin penting dari suara)
Tidak ada.

## Catatan visual (apa yang terlihat di layar)
Tidak ada.

## Bukti bahan
- Frame/slide dibaca: 0 (gagal unduh)

## Terkait
- [[{kategori}]]
"""


def catat(sid: str, alasan: str) -> None:
    r = baca_peta().get(sid) or sys.exit(f"ID tidak ada di peta_simpanan.csv: {sid}")
    if (MEDIA / sid / "selesai.json").exists():
        sys.exit(f"{sid} punya bahan lengkap. Bedah seperti biasa, jangan dicatat gagal.")
    meta = {"id": sid, "judul": f"(BELUM DIVERIFIKASI) {r['jenis']} @{r['akun']}", "nilai": 1,
            "kategori": r["kategori_dugaan"], "tag": ["belum-diverifikasi"], "ada_suara": "tidak",
            "status": "BELUM DIVERIFIKASI"}
    isi = ISI.format(alasan=" ".join(alasan.split())[:300], kategori=nama_aman(r["kategori_dugaan"]))
    (BEDAH / f"{sid}.md").write_text(json.dumps(meta, ensure_ascii=False) + "\n" + isi, encoding="utf-8", newline="\n")
    tuntaskan(sid)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        catat(sys.argv[1], sys.argv[2])
    elif len(sys.argv) == 1:
        gagal = [i for i in baca_antrean() if (MEDIA / i / "error.txt").exists()]
        for i in gagal:
            catat(i, (MEDIA / i / "error.txt").read_text(encoding="utf-8"))
        print(f"{len(gagal)} simpanan dicatat gagal.")
    else:
        sys.exit(__doc__)

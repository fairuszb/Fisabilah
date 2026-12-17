# /// script
# requires-python = ">=3.12"
# ///
"""Tulis <media>/PROGRESS.md. Semua angka dihitung dari berkas, bukan dari ingatan.

    uv run skrip/progres.py
"""
import re
import time
from collections import Counter

from konfig import LOG_SELESAI, MEDIA, NOTES, baca_antrean, baca_peta, frontmatter


def tulis_progres() -> str:
    status, belum = Counter(), []
    for p in sorted(NOTES.glob("*.md")):
        fm, isi = frontmatter(p.read_text(encoding="utf-8"))
        status[fm.get("status", "?")] += 1
        if fm.get("status") == "BELUM DIVERIFIKASI":
            m = re.search(r"^- Alasan: (.*)$", isi, re.M)
            belum.append(f"- {fm.get('id')}: {m.group(1) if m else 'lihat Bukti bahan'}")
    antre = baca_antrean()
    log = LOG_SELESAI.read_text(encoding="utf-8").splitlines() if LOG_SELESAI.exists() else []
    (MEDIA / "PROGRESS.md").write_text("\n".join([
        "# PROGRESS", "", f"Diperbarui: {time.strftime('%Y-%m-%d %H:%M')} (dihitung dari berkas)", "",
        "| Ukuran | Jumlah |", "|---|---|", f"| Total simpanan | {len(baca_peta())} |",
        f"| SELESAI | {status['SELESAI']} |", f"| BELUM DIVERIFIKASI | {status['BELUM DIVERIFIKASI']} |",
        f"| Belum dibedah | {status['belum-dibedah']} |", f"| Sisa antrean | {len(antre)} |", "",
        f"- Terakhir selesai: {log[-1].split()[2] if log else '-'}", f"- Berikutnya: {antre[0] if antre else '-'}", "",
        "## BELUM DIVERIFIKASI dan alasannya", *(belum or ["- tidak ada"]), ""]), encoding="utf-8", newline="\n")
    return (f"SELESAI {status['SELESAI']} | BELUM DIVERIFIKASI {status['BELUM DIVERIFIKASI']} | "
            f"belum dibedah {status['belum-dibedah']} | antrean {len(antre)}")


if __name__ == "__main__":
    print(tulis_progres())

# /// script
# requires-python = ">=3.12"
# ///
"""Siapkan vault dan folder kerja, lalu periksa semua alat. Aman dijalankan berulang.

    uv run skrip/siapkan.py          buat folder + catatan awal, lalu periksa alat
    uv run skrip/siapkan.py --cek    hanya periksa alat
"""
import os
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

from konfig import (BEDAH, BROWSER, KATEGORI, KATEGORI_DIR, MEDIA, NOTES, PETA, REPO, TOPIK, VAULT, cari_program,
                    nama_aman, whisper)


def tulis_baru(p: Path, isi: str) -> None:
    if not p.exists():
        p.write_text(isi, encoding="utf-8", newline="\n")
        print("  dibuat:", p)


def buat() -> None:
    for d in (NOTES, KATEGORI_DIR, TOPIK, PETA.parent, BEDAH):
        d.mkdir(parents=True, exist_ok=True)
    tulis_baru(PETA.parent / "Semua Video.base", (REPO / "templat" / "Semua Video.base").read_text(encoding="utf-8"))
    induk = (REPO / "templat" / "Catatan Induk.md").read_text(encoding="utf-8")
    for k in KATEGORI:
        tulis_baru(KATEGORI_DIR / f"{nama_aman(k['nama'])}.md", induk.replace("{{kategori}}", k["nama"]))
    daftar = "\n".join(f"- [[{nama_aman(k['nama'])}]]" for k in sorted(KATEGORI, key=lambda k: k["prioritas"]))
    beranda = (REPO / "templat" / "Beranda.md").read_text(encoding="utf-8")
    tulis_baru(VAULT / "Beranda.md", beranda.replace("{{daftar_kategori}}", daftar))
    print(f"Vault : {VAULT}\nMedia : {MEDIA}\n")


def ada_sesi_instagram() -> bool | None:
    """Hanya memeriksa NAMA cookie di profil Firefox. Nilainya tidak pernah dibaca. None = tidak bisa diperiksa."""
    if BROWSER != "firefox":
        return None
    akar = [Path(os.environ.get("APPDATA", "")) / "Mozilla/Firefox/Profiles", Path.home() / ".mozilla/firefox",
            Path.home() / "Library/Application Support/Firefox/Profiles"]
    basis = [db for a in akar if a.is_absolute() and a.exists() for db in a.glob("*/cookies.sqlite")]
    with tempfile.TemporaryDirectory() as t:
        for n, db in enumerate(basis):
            salinan = Path(t) / f"{n}.sqlite"
            try:
                shutil.copy(db, salinan)
                con = sqlite3.connect(salinan)
                try:
                    if con.execute("select 1 from moz_cookies where host like '%instagram.com' "
                                   "and name = 'sessionid'").fetchone():
                        return True
                finally:
                    con.close()
            except (OSError, sqlite3.Error):
                continue
    return False


def cek() -> bool:
    beres = True
    for nama in ("ffmpeg", "ffprobe", "yt-dlp", "gallery-dl", "scenedetect"):
        p = cari_program(nama)
        beres &= bool(p)
        print(f"  [{'OK' if p else 'BELUM ADA'}] {nama}")
    prog, model = whisper()
    beres &= bool(prog and model)
    print(f"  [{'OK' if prog else 'BELUM ADA'}] whisper-cli")
    print(f"  [{'OK' if model else 'BELUM ADA'}] model whisper" + (f" ({model.name})" if model else ""))
    sesi = ada_sesi_instagram()
    beres &= sesi is not False
    status = {True: "OK", False: "BELUM LOGIN", None: "TIDAK DIPERIKSA"}[sesi]
    print(f"  [{status}] login Instagram di {BROWSER}")
    return beres


if __name__ == "__main__":
    if "--cek" not in sys.argv:
        buat()
    print("Pemeriksaan alat:")
    if not cek():
        sys.exit("\nMasih ada yang kurang. Lihat docs/01-persiapan.md.")
    print("\nSemua siap.")

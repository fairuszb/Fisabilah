"""Konfigurasi dan fungsi bersama. Semua lokasi berasal dari konfigurasi.toml, bukan ditulis di skrip.

Berkas konfigurasi lain bisa dipilih lewat variabel lingkungan FISABILAH_KONFIG.
"""
import csv
import os
import re
import shutil
import sys
import tomllib
from pathlib import Path

for aliran in (sys.stdout, sys.stderr):
    aliran.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parent.parent


def _muat() -> dict:
    dasar = tomllib.loads((REPO / "konfigurasi.contoh.toml").read_text(encoding="utf-8"))
    pilihan = os.environ.get("FISABILAH_KONFIG")
    berkas = Path(pilihan).expanduser() if pilihan else REPO / "konfigurasi.toml"
    if pilihan and not berkas.exists():
        sys.exit(f"FISABILAH_KONFIG menunjuk berkas yang tidak ada: {berkas}")
    if berkas.exists():
        for k, v in tomllib.loads(berkas.read_text(encoding="utf-8-sig")).items():
            dasar[k] = {**dasar[k], **v} if isinstance(v, dict) and isinstance(dasar.get(k), dict) else v
    return dasar


K = _muat()
VAULT = Path(K["lokasi"]["vault"]).expanduser()
MEDIA = Path(K["lokasi"]["media"]).expanduser()
NOTES = VAULT / "01 Video"
KATEGORI_DIR = VAULT / "02 Kategori"
TOPIK = VAULT / "04 Topik"
PETA = VAULT / "00 Peta" / "peta_simpanan.csv"
BEDAH = MEDIA / "_bedah"
CADANGAN = MEDIA / "_cadangan"
ANTREAN = MEDIA / "antrean.txt"
LOG_SELESAI = MEDIA / "selesai.log"
BROWSER = K["unduh"]["browser"]
KATEGORI = K["kategori"]
PENAMPUNG = next((k["nama"] for k in KATEGORI if not k.get("kata_kunci")), "Belum Terklasifikasi")
KOLOM = ["tanggal_disimpan", "id", "akun", "jenis", "koleksi", "kategori_dugaan", "dasar_dugaan", "link"]


def cari_program(nama: str) -> str | None:
    """Cari di PATH, lalu di lokasi pemasangan winget dan uv di Windows."""
    if p := shutil.which(nama):
        return p
    lokal = Path(os.environ.get("LOCALAPPDATA", "~")).expanduser() / "Microsoft" / "WinGet"
    calon = [Path.home() / ".local" / "bin" / f"{nama}.exe", lokal / "Links" / f"{nama}.exe"]
    calon += sorted((lokal / "Packages").glob(f"Gyan.FFmpeg*/*/bin/{nama}.exe"))
    return next((str(c) for c in calon if c.exists()), None)


def program(nama: str) -> str:
    return cari_program(nama) or sys.exit(f"Program '{nama}' tidak ditemukan. Lihat docs/01-persiapan.md.")


def whisper() -> tuple[str | None, Path | None]:
    isi = K["whisper"]["program"]
    prog = str(Path(isi).expanduser()) if isi else cari_program("whisper-cli")
    if prog and not Path(prog).exists():
        prog = None
    model = next((m for m in (Path(x).expanduser() for x in K["whisper"]["model"]) if m.exists()), None)
    return prog, model


def baca_peta() -> dict[str, dict]:
    if not PETA.exists():
        return {}
    with PETA.open(encoding="utf-8-sig", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def baca_antrean() -> list[str]:
    return ANTREAN.read_text(encoding="utf-8").split() if ANTREAN.exists() else []


def tulis_antrean(ids: list[str]) -> None:
    sementara = ANTREAN.with_suffix(".tmp")
    sementara.write_text("".join(f"{i}\n" for i in ids), encoding="utf-8", newline="\n")
    sementara.replace(ANTREAN)  # antrean tidak terpotong walau komputer mati mendadak


def frontmatter(teks: str) -> tuple[dict, str]:
    """Pisahkan properti Obsidian dari isi catatan."""
    m = re.match(r"---\n(.*?)\n---\n?", teks, re.S)
    if not m:
        return {"tag": []}, teks
    d, tag = {}, []
    for baris in m.group(1).splitlines():
        if baris.startswith("  - "):
            tag.append(baris[4:].strip().strip('"'))
        elif ":" in baris:
            k, v = baris.split(":", 1)
            d[k.strip()] = v.strip().strip('"')
    d["tag"] = tag
    return d, teks[m.end():]


def nama_aman(s: str, maks: int = 80) -> str:
    return re.sub(r'[\\/:*?"<>|#^\[\]\n]', "", s)[:maks].strip().rstrip(".")


def kutip(s) -> str:
    return '"' + str(s).replace("\\", "/").replace('"', "'").replace("\n", " ") + '"'

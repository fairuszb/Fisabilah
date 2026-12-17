# /// script
# requires-python = ">=3.12"
# ///
"""Periksa hasil bedah, tulis catatan ke vault, keluarkan dari antrean, perbarui PROGRESS.md.

    uv run skrip/tuntas.py <id>

Sumber: <media>/_bedah/<id>.md. Baris 1 JSON, sisanya isi catatan. Lihat contoh/contoh-bedah.md.
Catatan lama untuk ID yang sama dipindah ke <media>/_cadangan/, tidak dihapus.
"""
import json
import re
import sys
import time

from konfig import (BEDAH, CADANGAN, KATEGORI, LOG_SELESAI, MEDIA, NOTES, baca_antrean, baca_peta, frontmatter, kutip,
                    nama_aman, tulis_antrean)
from progres import tulis_progres

BAGIAN = ["## Ringkasan", "## Apa yang dibahas", "## Fungsi / manfaat", "## Cara membuat / menerapkan",
          "## Alat dan bahan yang dipakai", "## Transkrip singkat", "## Catatan visual", "## Bukti bahan", "## Terkait"]
WAJIB = ["judul", "nilai", "kategori", "tag", "ada_suara", "status"]


def periksa(sid: str, teks: str) -> tuple[dict, str]:
    """Tolak catatan yang tidak memenuhi aturan bukti."""
    salah = []
    baris, _, isi = teks.partition("\n")
    try:
        meta = json.loads(baris)
    except json.JSONDecodeError as e:
        sys.exit(f"{sid}: baris 1 bukan JSON yang sah ({e})")
    if kurang := [k for k in WAJIB if k not in meta]:
        sys.exit(f"{sid}: JSON baris 1 kurang {kurang}")
    if meta.get("id", sid) != sid:
        salah.append(f"id di JSON ({meta['id']}) tidak sama dengan nama berkas")
    if meta["status"] not in ("SELESAI", "BELUM DIVERIFIKASI"):
        salah.append("status harus SELESAI atau BELUM DIVERIFIKASI")
    if meta["nilai"] not in (1, 2, 3, 4, 5):
        salah.append("nilai harus angka 1 sampai 5")
    if meta["ada_suara"] not in ("ya", "tidak"):
        salah.append("ada_suara harus ya atau tidak")
    if meta["kategori"] not in [k["nama"] for k in KATEGORI]:
        salah.append(f"kategori tidak dikenal: {meta['kategori']}")
    if hilang := [b for b in BAGIAN if not re.search(rf"^{re.escape(b)}", isi, re.M)]:
        salah.append(f"bagian wajib hilang: {hilang}")
    if meta["status"] == "SELESAI":
        if not (MEDIA / sid / "selesai.json").exists():
            salah.append("bahan asli belum ada, jadi status tidak boleh SELESAI")
        bukti = re.search(r"dibaca: (\d+) dari (\d+)", isi)
        if not bukti:
            salah.append("Bukti bahan harus memuat 'Frame/slide dibaca: X dari X'")
        elif bukti.group(1) != bukti.group(2) or bukti.group(1) == "0":
            salah.append(f"frame dibaca {bukti.group(1)} dari {bukti.group(2)}: belum lengkap, jangan ditandai SELESAI")
    if salah:
        sys.exit(f"{sid} DITOLAK:\n- " + "\n- ".join(salah))
    return meta, isi


def tuntaskan(sid: str) -> None:
    r = baca_peta().get(sid) or sys.exit(f"ID tidak ada di peta_simpanan.csv: {sid}")
    sumber = BEDAH / f"{sid}.md"
    if not sumber.exists():
        sys.exit(f"Belum ada {sumber}")
    meta, isi = periksa(sid, sumber.read_text(encoding="utf-8-sig"))
    jenis = "carousel" if len(list((MEDIA / sid).glob("foto-*"))) > 1 else r["jenis"]
    depan = ["---", f"link: {r['link']}", f"id: {kutip(sid)}", f"akun: {kutip(r['akun'])}", f"jenis: {jenis}",
             f"tanggal_disimpan: {r['tanggal_disimpan'][:10]}", f"kategori: {kutip('[[' + nama_aman(meta['kategori']) + ']]')}",
             "tag:" + ("".join(f"\n  - {t}" for t in meta["tag"]) or " []"), f"status: {meta['status']}",
             f"ada_suara: {meta['ada_suara']}", f"nilai: {meta['nilai']}", f"tanggal_bedah: {time.strftime('%Y-%m-%d')}",
             "---", ""]
    tujuan = NOTES / f"{nama_aman(meta['judul'])} - {sid}.md"
    CADANGAN.mkdir(exist_ok=True)
    for lama in NOTES.glob(f"*{sid}.md"):
        if frontmatter(lama.read_text(encoding="utf-8"))[0].get("id") == sid:
            lama.replace(CADANGAN / f"{lama.stem}.{time.strftime('%Y%m%d-%H%M%S')}.md")
    tujuan.write_text("\n".join(depan) + f"\n# {meta['judul']}\n\n{isi.strip()}\n", encoding="utf-8", newline="\n")
    tulis_antrean([i for i in baca_antrean() if i != sid])
    with LOG_SELESAI.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M')} {sid} {meta['status']}\n")
    print(f"OK {tujuan.name}")
    print(tulis_progres())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    tuntaskan(sys.argv[1])

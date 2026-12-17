# /// script
# requires-python = ">=3.12"
# dependencies = ["opencv-python-headless", "numpy"]
# ///
"""Siapkan bahan isi asli: unduh media, transkrip suara, ambil frame, susun lembar kontak.

    uv run skrip/ambil_isi.py                      batch berikutnya dari antrean.txt
    uv run skrip/ambil_isi.py <id> [<id> ...]      simpanan tertentu (juga untuk mencoba ulang yang gagal)
    uv run skrip/ambil_isi.py <id> --lokal a.mp4   pakai berkas di komputer, tanpa mengunduh

Kode keluar: 0 selesai, 2 tanda limit/login dari Instagram, 3 gagal tiga kali berturut-turut.
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from konfig import BROWSER, K, MEDIA, baca_antrean, baca_peta, program, whisper

GAMBAR = (".jpg", ".jpeg", ".png", ".webp")
TANDA_BLOKIR = re.compile(r"\b(401|429)\b|unauthorized|too many requests|rate.?limit|login.?required|login page|"
                          r"accounts/login|checkpoint|challenge|not logged in", re.I)


def jalankan(cmd: list, **kw) -> subprocess.CompletedProcess:
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def galat(teks: str) -> str:
    """Baris error saja, tanpa URL: alamat media berisi token dan angka acak yang mirip kode HTTP."""
    baris = [b for b in teks.splitlines() if re.search(r"error|login|limit|challenge|checkpoint", b, re.I)]
    return re.sub(r"https?://\S+", "<url>", "\n".join(baris[-6:]))


def stempel(detik: float) -> str:
    return f"{int(detik) // 60:02d}:{int(detik) % 60:02d}"


# ---------------------------------------------------------------- 1. unduh
def unduh(link: str, tujuan: Path) -> None:
    """Unduh ke folder sementara. Baru dipindah kalau LENGKAP, supaya sisa unduhan gagal tidak dianggap berhasil."""
    tmp = tujuan / "_sementara"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    catatan = ""
    try:
        if "/p/" not in link:
            r = jalankan([program("yt-dlp"), "--cookies-from-browser", BROWSER, "--ffmpeg-location",
                          Path(program("ffmpeg")).parent, "-f", "bv*+ba/b", "--merge-output-format", "mp4",
                          "--no-playlist", "-o", tmp / "video.%(ext)s", link])
            if r.returncode == 0 and (tmp / "video.mp4").exists():
                (tmp / "video.mp4").replace(tujuan / "video.mp4")
                return
            catatan = galat(r.stderr)
            shutil.rmtree(tmp)
            tmp.mkdir()
        r = jalankan([program("gallery-dl"), "--cookies-from-browser", BROWSER, "-D", tmp,
                      "-f", "foto-{num:>02}.{extension}", link])
        hasil = [p for p in tmp.glob("foto-*") if p.suffix.lower() in (*GAMBAR, ".mp4")]
        if r.returncode or not hasil:
            raise RuntimeError(f"Gagal unduh ({len(hasil)} berkas terunduh, tidak lengkap).\n{catatan}\n{galat(r.stderr)}")
        for p in hasil:
            p.replace(tujuan / p.name)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def media(d: Path) -> tuple[list[Path], list[Path]]:
    semua = sorted([*d.glob("video.mp4"), *d.glob("foto-*")])
    return [p for p in semua if p.suffix.lower() == ".mp4"], [p for p in semua if p.suffix.lower() in GAMBAR]


# ---------------------------------------------------------------- 2. suara
def ffprobe(video: Path, *arg: str) -> str:
    return jalankan([program("ffprobe"), "-v", "error", *arg, "-of", "csv=p=0", video]).stdout.strip()


def transkrip(video: Path, d: Path, akhiran: str) -> list[str] | None:
    """Baris '[mm:ss] teks'. None kalau video tidak punya trek audio."""
    if not ffprobe(video, "-select_streams", "a", "-show_entries", "stream=index"):
        return None
    prog, model = whisper()
    if not prog or not model:
        sys.exit("whisper-cli atau modelnya belum ada. Lihat docs/01-persiapan.md.")
    dasar, wav = d / f"transkrip{akhiran}", d / f"audio{akhiran}.wav"
    jalankan([program("ffmpeg"), "-y", "-i", video, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav])
    r = jalankan([prog, "-m", model, "-f", wav, "-l", K["whisper"]["bahasa"], "-t", K["whisper"]["thread"], "-osrt",
                  "-of", dasar])
    wav.unlink(missing_ok=True)
    srt = d / f"transkrip{akhiran}.srt"
    if r.returncode or not srt.exists():
        raise RuntimeError("Transkripsi gagal.\n" + r.stderr[-600:])
    baris = []
    for blok in srt.read_text(encoding="utf-8").strip().split("\n\n"):
        isi = blok.splitlines()
        if len(isi) >= 3:
            jam, menit, detik = isi[1][:8].split(":")
            baris.append(f"[{int(jam) * 60 + int(menit):02d}:{detik}] {' '.join(isi[2:]).strip()}")
    return baris


# ---------------------------------------------------------------- 3. gambar
def ambil_frame(video: Path, d: Path, awalan: str) -> list[tuple[float, Path]]:
    """Satu frame tiap 2 detik untuk seluruh durasi, ditambah satu frame per adegan."""
    f = d / "frame"
    f.mkdir(exist_ok=True)
    jalankan([program("ffmpeg"), "-y", "-i", video, "-vf", "setparams=color_primaries=bt709:color_trc=bt709:"
              "colorspace=bt709,fps=1/2:round=up,scale=720:-2", "-q:v", "4", f / f"{awalan}-t%03d.jpg"])
    berkala = sorted(f.glob(f"{awalan}-t*.jpg"))
    if not berkala:
        raise RuntimeError("Tidak ada frame yang bisa diambil dari video.")
    jalankan([program("scenedetect"), "-i", video, "-o", f, "detect-adaptive", "list-scenes", "-q", "-f",
              f"{awalan}-scenes.csv", "save-images", "-n", "1", "-W", "720", "-f", f"{awalan}-adegan-$SCENE_NUMBER"])
    hasil = [(i * 2.0, p) for i, p in enumerate(berkala)]
    csv = f / f"{awalan}-scenes.csv"
    for baris in csv.read_text(encoding="utf-8", errors="replace").splitlines() if csv.exists() else []:
        kolom = baris.split(",")
        if len(kolom) > 6 and kolom[0].isdigit():
            p = next(f.glob(f"{awalan}-adegan-*{int(kolom[0]):03d}.jpg"), None)
            if p:
                hasil.append(((float(kolom[3]) + float(kolom[6])) / 2, p))
    return sorted(hasil, key=lambda x: x[0])


def lembar(gambar: list[tuple[str, Path]], d: Path, nama: str, per: int, kolom: int, lebar: int) -> list[Path]:
    """Susun gambar berlabel menjadi lembar kontak."""
    hasil = []
    for k in range(0, len(gambar), per):
        ubin = []
        for label, p in gambar[k:k + per]:
            im = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)  # fromfile: aman untuk path non-ASCII
            if im is None:
                raise RuntimeError(f"Gambar tidak bisa dibaca: {p.name}")
            im = cv2.resize(im, (lebar, int(im.shape[0] * lebar / im.shape[1])))
            im = cv2.copyMakeBorder(im, 28, 0, 0, 4, cv2.BORDER_CONSTANT)  # label di atas gambar, tidak menutupi teks
            cv2.putText(im, label, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            ubin.append(im)
        tinggi = max(u.shape[0] for u in ubin)
        ubin = [cv2.copyMakeBorder(u, 0, tinggi - u.shape[0], 0, 0, cv2.BORDER_CONSTANT) for u in ubin]
        ubin += [np.zeros_like(ubin[0])] * (-len(ubin) % kolom)
        kertas = np.vstack([np.hstack(ubin[i:i + kolom]) for i in range(0, len(ubin), kolom)])
        tujuan = d / f"{nama}-{k // per + 1}.jpg"
        cv2.imencode(".jpg", kertas, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tofile(tujuan)
        hasil.append(tujuan)
    return hasil


# ---------------------------------------------------------------- satu simpanan
def proses(sid: str, link: str, lokal: list[Path]) -> None:
    d = MEDIA / sid
    d.mkdir(parents=True, exist_ok=True)
    if not any(media(d)):
        if lokal:
            for n, p in enumerate(lokal, 1):
                nama = "video.mp4" if len(lokal) == 1 and p.suffix.lower() == ".mp4" else f"foto-{n:02d}{p.suffix.lower()}"
                shutil.copy(p, d / nama)
        else:
            unduh(link, d)
    video, foto = media(d)
    if not video and not foto:
        raise RuntimeError("Tidak ada media yang bisa diproses.")
    md = [f"# Bahan isi asli: {sid}", "", f"- Link: {link}", ""]
    for n, v in enumerate(video, 1):
        akhiran = "" if len(video) == 1 else str(n)
        durasi = float(ffprobe(v, "-show_entries", "format=duration") or 0)
        md += [f"## Video {akhiran} ({v.name})".replace("  ", " "), f"- Durasi: {stempel(durasi)}"]
        teks = transkrip(v, d, akhiran)
        if teks is None:
            md += ["- Audio: tidak ada trek audio"]
        else:
            jumlah = sum(len(t.split()) - 1 for t in teks)
            md += [f"- Transkrip: {jumlah} kata", "", "### Transkrip", "", *(teks or ["(tidak ada ucapan terdeteksi)"])]
        frame = ambil_frame(v, d, f"v{n}")
        ls = lembar([(f"{stempel(t)} {p.stem.split('-')[1]}", p) for t, p in frame], d, f"kontak{akhiran}", 20, 5, 300)
        md += ["", f"- Frame: {len(frame)} gambar dalam {len(ls)} lembar kontak", ""]
    if foto:
        ls = lembar([(p.stem, p) for p in foto], d, "kontakfoto", 10, 5, 300)
        md += ["## Foto / slide", f"- {len(foto)} gambar dalam {len(ls)} lembar kontak", *(f"- {p.name}" for p in foto), ""]
    (d / "bahan.md").write_text("\n".join(md), encoding="utf-8", newline="\n")
    (d / "error.txt").unlink(missing_ok=True)
    (d / "selesai.json").write_text(json.dumps({"id": sid, "waktu": time.strftime("%Y-%m-%d %H:%M"), "video": len(video),
                                                "foto": len(foto)}), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Unduh dan siapkan bahan isi asli.")
    ap.add_argument("id", nargs="*")
    ap.add_argument("--maks", type=int, default=K["unduh"]["maks"])
    ap.add_argument("--jeda", type=float, default=K["unduh"]["jeda"])
    ap.add_argument("--lokal", nargs="+", type=Path, metavar="BERKAS")
    a = ap.parse_args()
    if a.lokal and (len(a.id) != 1 or not all(p.is_file() for p in a.lokal)):
        ap.error("--lokal butuh tepat satu ID dan berkas yang benar-benar ada")
    peta = baca_peta()
    if asing := [i for i in a.id if i not in peta]:
        sys.exit(f"ID tidak ada di peta_simpanan.csv: {', '.join(asing)}")
    ids = a.id or [i for i in baca_antrean() if i in peta and not (MEDIA / i / "error.txt").exists()]
    ids = [i for i in ids if not (MEDIA / i / "selesai.json").exists()][:a.maks]
    print(f"{len(ids)} simpanan akan diproses.", flush=True)
    gagal = 0
    for n, sid in enumerate(ids, 1):
        mulai = time.time()
        try:
            proses(sid, peta[sid]["link"], a.lokal or [])
            gagal = 0
            print(f"[{n}/{len(ids)}] OK    {sid} ({time.time() - mulai:.0f} dtk)", flush=True)
        except Exception as e:  # satu simpanan rusak tidak menghentikan batch
            gagal += 1
            (MEDIA / sid / "error.txt").write_text(str(e), encoding="utf-8")
            print(f"[{n}/{len(ids)}] GAGAL {sid}: {' '.join(str(e).split())[:300]}", flush=True)
            if TANDA_BLOKIR.search(str(e)):
                print("BERHENTI: ada tanda limit atau login dari Instagram. Jangan dipaksa, coba lagi nanti.")
                return 2
            if gagal >= 3:
                print("BERHENTI: tiga unduhan gagal berturut-turut. Periksa error.txt sebelum melanjutkan.")
                return 3
        if n < len(ids) and not a.lokal:
            time.sleep(a.jeda + random.uniform(0, a.jeda))
    return 0


if __name__ == "__main__":
    sys.exit(main())

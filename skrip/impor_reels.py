# /// script
# requires-python = ">=3.12"
# ///
"""Impor simpanan dari ekspor Instagram (JSON). Simpanan yang sudah ada di peta dilewati.

    uv run skrip/impor_reels.py <ekspor.zip | folder> [--coba]

Untuk setiap simpanan baru: satu baris di peta_simpanan.csv, satu catatan awal di 01 Video,
caption lengkap di <media>/<id>/caption.txt, dan satu ID di antrean.txt (urut prioritas kategori).
--coba hanya menampilkan hasilnya tanpa menulis apa pun.
"""
import collections
import csv
import datetime
import json
import re
import sys
import zipfile
from pathlib import Path

from konfig import (K, KATEGORI, KOLOM, MEDIA, NOTES, PENAMPUNG, PETA, baca_antrean, baca_peta, kutip, nama_aman,
                    tulis_antrean)

ZONA = datetime.timezone(datetime.timedelta(hours=K["umum"]["zona_waktu"]))
PRIORITAS = {k["nama"]: k["prioritas"] for k in KATEGORI}
POLA = [(k["nama"], re.compile(k["kata_kunci"], re.I)) for k in KATEGORI if k.get("kata_kunci")]


def perbaiki(s: str) -> str:
    """Ekspor Instagram menyimpan UTF-8 seolah-olah latin-1, sehingga emoji dan aksen rusak."""
    try:
        return s.encode("latin-1").decode("utf-8")
    except UnicodeError:
        return s


def urai(nilai: list[dict]) -> dict:
    r = {"url": "", "caption": [], "tagar": [], "akun": ""}
    for lv in nilai:
        label, judul = lv.get("label"), lv.get("title")
        if label == "URL":
            r["url"] = lv.get("value", "")
        elif label in ("Keterangan", "Caption") and lv.get("value"):
            teks = perbaiki(lv["value"])
            if teks.strip() not in [x.strip() for x in r["caption"]]:  # ekspor kadang menggandakan caption
                r["caption"].append(teks)
        elif judul in ("Tagar", "Hashtags"):
            r["tagar"] = [perbaiki(x["dict"][0]["value"]) for x in lv["dict"] if x.get("dict")]
        elif judul in ("Pemilik", "Owner") and lv.get("dict"):
            o = {x.get("label"): x.get("value", "") for x in lv["dict"][0]["dict"]}
            r["akun"] = perbaiki(o.get("Nama pengguna") or o.get("Username") or "")
    return r


def buka(sumber: Path) -> tuple[list, list]:
    def pilih(daftar, nama):
        return next((n for n in daftar if str(n).replace("\\", "/").endswith("saved/" + nama)), None)

    if sumber.is_file() and zipfile.is_zipfile(sumber):
        with zipfile.ZipFile(sumber) as z:
            p, c = (pilih(z.namelist(), n) for n in ("saved_posts.json", "saved_collections.json"))
            isi = [json.loads(z.read(n)) if n else None for n in (p, c)]
    else:
        semua = list(sumber.rglob("*.json"))
        isi = [json.loads(n.read_text(encoding="utf-8")) if (n := pilih(semua, x)) else None
               for x in ("saved_posts.json", "saved_collections.json")]
    if isi[0] is None:
        sys.exit("saved_posts.json tidak ditemukan. Pastikan ekspor mencentang 'Tersimpan' dan formatnya JSON.")
    for j in isi:
        if j is not None and not (isinstance(j, list) and all("label_values" in e for e in j)):
            sys.exit("Susunan JSON ekspor tidak dikenali (label_values tidak ada). Instagram mungkin mengubah format.")
    return isi[0], isi[1] or []


def tebak_kategori(r: dict) -> tuple[str, str]:
    """Hanya dugaan untuk mengurutkan antrean. Kategori akhir ditentukan setelah isi asli dibedah."""
    for c in r["koleksi"]:
        if c in K["koleksi"]:
            return K["koleksi"][c], "koleksi"
    for dasar, teks in (("tagar", " ".join(r["tagar"])), ("caption", " ".join(r["caption"])[:600])):
        for nama, pola in POLA:
            if pola.search(teks):
                return nama, dasar
    return PENAMPUNG, "-"


def muat(sumber: Path) -> list[dict]:
    posts, cols = buka(sumber)
    koleksi = collections.defaultdict(set)
    for e in cols:
        nama = next((perbaiki(lv["value"]).strip() for lv in e["label_values"]
                     if lv.get("label") in ("Nama", "Name") and lv.get("value")), "")
        for it in next((lv["dict"] for lv in e["label_values"] if "dict" in lv), []):
            if nama and it.get("dict"):
                koleksi[urai(it["dict"])["url"]].add(nama)
    hasil = {}
    for e in posts:
        r = urai(e["label_values"])
        m = re.search(r"instagram\.com/(?:[^/]+/)?(reel|p|tv)/([A-Za-z0-9_-]+)", r["url"])
        if not m:
            continue
        r["id"], r["jenis"] = m.group(2), "foto" if m.group(1) == "p" else "reel"
        r["waktu"] = datetime.datetime.fromtimestamp(e["timestamp"], ZONA)
        r["koleksi"] = sorted(koleksi.get(r["url"], []))
        r["kategori"], r["dasar"] = tebak_kategori(r)
        hasil.setdefault(r["id"], r)
    return sorted(hasil.values(), key=lambda r: r["waktu"])


def cuplikan(r: dict, n: int) -> str:
    s = r["caption"][0].strip().split("\n")[0] if r["caption"] else ""
    s = re.sub(r"\s+", " ", re.sub(r"[^\w\s.,!?&()'+-]", "", re.sub(r"#\S+", "", s))).strip(" .,-")
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


def catatan_awal(r: dict) -> str:
    return "\n".join([
        "---", f"link: {r['url']}", f"id: {kutip(r['id'])}", f"akun: {kutip(r['akun'])}", f"jenis: {r['jenis']}",
        f"tanggal_disimpan: {r['waktu']:%Y-%m-%d}", f"kategori: {kutip('[[' + nama_aman(r['kategori']) + ']]')}",
        "tag: []", "status: belum-dibedah", "---", "", f"# {cuplikan(r, 90) or 'Tanpa keterangan'}", "",
        f"Kategori sementara: [[{nama_aman(r['kategori'])}]] (dugaan dari {r['dasar']}). Isi belum dibedah.", ""])


def main() -> None:
    arg = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(arg) != 1:
        sys.exit(__doc__)
    sumber = Path(arg[0])
    if not sumber.exists():
        sys.exit(f"Tidak ada: {sumber}")
    semua, peta = muat(sumber), baca_peta()
    baru = [r for r in semua if r["id"] not in peta]
    print(f"Simpanan di ekspor: {len(semua)}\nSudah ada         : {len(semua) - len(baru)}\nBaru              : {len(baru)}")
    for nama, n in collections.Counter(r["kategori"] for r in baru).most_common():
        print(f"  {n:4}  {nama}")
    if "--coba" in sys.argv or not baru:
        return
    if not NOTES.is_dir():
        sys.exit("Vault belum disiapkan. Jalankan dulu: uv run skrip/siapkan.py")
    for r in baru:
        d = MEDIA / r["id"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "caption.txt").write_text("\n\n---\n\n".join(r["caption"]), encoding="utf-8", newline="\n")
        nama = nama_aman(f"{r['akun'] or 'anonim'} - {cuplikan(r, 45) or 'tanpa keterangan'}")
        (NOTES / f"{nama} - {r['id']}.md").write_text(catatan_awal(r), encoding="utf-8", newline="\n")
    ada = PETA.exists()
    with PETA.open("a", encoding="utf-8" if ada else "utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, KOLOM)
        if not ada:
            w.writeheader()
        for r in baru:
            w.writerow({"tanggal_disimpan": f"{r['waktu']:%Y-%m-%d %H:%M}", "id": r["id"], "akun": r["akun"],
                        "jenis": r["jenis"], "koleksi": "; ".join(r["koleksi"]), "kategori_dugaan": r["kategori"],
                        "dasar_dugaan": r["dasar"], "link": r["url"]})
    antre = baca_antrean()
    antre += [r["id"] for r in sorted(baru, key=lambda r: PRIORITAS.get(r["kategori"], 99)) if r["id"] not in antre]
    tulis_antrean(antre)
    print(f"Selesai: {len(baru)} catatan awal dibuat. Antrean sekarang: {len(antre)}.")


if __name__ == "__main__":
    main()

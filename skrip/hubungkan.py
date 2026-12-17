# /// script
# requires-python = ">=3.12"
# ///
"""Hubungkan catatan antar topik supaya Graph view Obsidian tersambung. Aman dijalankan berulang.

    uv run skrip/hubungkan.py

- Link [[...]] yang rusak dicocokkan ulang lewat ID video atau nama kategori.
- Tiap catatan SELESAI mendapat maksimal 5 catatan paling mirip (kata di judul/ringkasan/pembahasan, tag, kategori).
- Tag yang dipakai sedikitnya MIN_HUB catatan mendapat hub di "04 Topik".
- Catatan BELUM DIVERIFIKASI tidak dihubungkan karena isinya belum dibaca.
Bagian otomatis berada di antara dua penanda <!-- hubungkan:... -->; isi catatan selain link rusak tidak diubah.
"""
import math
import re
from collections import Counter, defaultdict

from konfig import KATEGORI_DIR, NOTES, TOPIK, VAULT, frontmatter, nama_aman

MULAI, SELESAI = "<!-- hubungkan:mulai -->", "<!-- hubungkan:selesai -->"
JUDUL_BAGIAN = "## Catatan terhubung (otomatis)"
MAKS, AMBANG, MIN_HUB = 5, 0.12, 8

# tag yang menandai bentuk/kualitas, bukan topik
META = {"promosi", "duplikat-topik", "edukasi", "format-lama", "carousel", "tanpa-narasi", "komen-untuk-link",
        "belum-diverifikasi", "gagal-unduh", "klaim-belum-terbukti", "klaim-belum-terverifikasi", "comment-to-dm",
        "comment-funnel", "info-minim", "komen-untuk-info", "before-after", "meme", "sinyal", "lagu-berlirik",
        "tutorial", "daftar-tools", "referensi-visual", "humor", "tanpa-suara", "slideshow",
        "comment-to-get", "klaim-tidak-terbukti", "tidak-terbukti", "umpan-komentar", "opini", "pemula",
        "perbandingan", "showcase", "rekomendasi-video", "bahasa-indonesia", "tools"}
SINONIM = {"agen-ai": "ai-agent", "ai-agents": "ai-agent", "trading-bot": "bot-trading", "github-repo": "github",
           "claude-skill": "claude-skills", "multi-agents": "multi-agent", "opensource": "open-source", "skill": "skills"}
STOP = set("""yang dan di ke dari ini itu untuk dengan atau pada juga ada tidak bisa akan dalam karena oleh sebagai
lebih jadi agar saat kalau sudah masih hanya cara apa satu dua tiga semua para kita kamu aku saya dia mereka
the and for with this that you your are was from into have has not but can will just more how what when all
video reel catatan suara visual teks layar caption slide frame detik menit tag lihat setiap tiap dibaca transkrip
akun bagian awal akhir menampilkan terlihat disebut menyebut berisi tampak dipakai sendiri tanpa""".split())


def bagian(body: str, nama: str) -> str:
    m = re.search(rf"^## {re.escape(nama)}[^\n]*\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    return m.group(1) if m else ""


def kata(s: str) -> list[str]:
    s = re.sub(r"\[[^\]]*\]", " ", s.lower())  # buang [suara 0:12], [[link]]
    return [w for w in re.findall(r"[a-z][a-z0-9\-]{2,}", s) if w not in STOP and not w.isdigit()]


def nama_hub(tag: str) -> str:
    ejaan = {"ai": "AI", "mcp": "MCP", "llm": "LLM", "rag": "RAG", "osint": "OSINT", "umkm": "UMKM",
             "api": "API", "iphone": "iPhone", "chatgpt": "ChatGPT", "github": "GitHub", "deepseek": "DeepSeek",
             "openclaw": "OpenClaw", "youtube": "YouTube", "n8n": "n8n"}
    return nama_aman("Topik - " + " ".join(ejaan.get(w, w.capitalize()) for w in tag.split("-")))


def main() -> None:
    files = sorted(NOTES.glob("*.md"))
    by_id, data = {}, {}
    for p in files:
        t = p.read_text(encoding="utf-8")
        fm, body = frontmatter(t)
        by_id[fm.get("id", p.stem)] = p.stem
        data[p] = (t, fm, body)
    semua_nama = {p.stem for p in VAULT.rglob("*.md")}
    kat_nama = {p.stem for p in KATEGORI_DIR.glob("*.md")}

    # 1) perbaiki link rusak
    def benahi(m: re.Match) -> str:
        isi = m.group(1)
        tgt, sisa = (isi.split("|", 1) + [""])[:2]
        if tgt in semua_nama or tgt.endswith(".base"):
            return m.group(0)
        idm = re.search(r"([A-Za-z0-9_-]{11,})\)?\s*$", tgt)
        if idm and idm.group(1) in by_id:
            baru = by_id[idm.group(1)]
        else:
            kandidat = [k for k in kat_nama if re.sub(r"\W", "", k) == re.sub(r"\W", "", tgt)]
            if not kandidat:
                return m.group(0)
            baru = kandidat[0]
        return f"[[{baru}{'|' + sisa if sisa else ''}]]"

    diperbaiki = 0
    for p, (t, fm, body) in list(data.items()):
        t2 = re.sub(r"\[\[([^\]]+)\]\]", benahi, t)
        if t2 != t:
            diperbaiki += sum(1 for a, b in zip(re.findall(r"\[\[[^\]]+\]\]", t), re.findall(r"\[\[[^\]]+\]\]", t2)) if a != b)
            fm, body = frontmatter(t2)
            data[p] = (t2, fm, body)

    # 2) siapkan dokumen untuk kemiripan
    docs, topik = {}, {}
    for p, (t, fm, body) in data.items():
        if fm.get("status") != "SELESAI":
            continue
        tg = {SINONIM.get(x, x) for x in fm["tag"]} - META
        topik[p] = tg
        judul = (re.search(r"^# (.*)$", body, re.M) or [None, ""])[1]
        teks = " ".join([judul] * 2 + [bagian(body, "Ringkasan"), bagian(body, "Apa yang dibahas")])
        docs[p] = Counter(kata(teks) + [f"#{x}" for x in tg for _ in range(3)])
    N = len(docs)
    df = Counter(w for c in docs.values() for w in c)
    idf = {w: math.log(N / n) for w, n in df.items() if 2 <= n <= 0.3 * N}
    vec = {}
    for p, c in docs.items():
        v = {w: (1 + math.log(n)) * idf[w] for w, n in c.items() if w in idf}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1
        vec[p] = {w: x / norm for w, x in v.items()}
    inv = defaultdict(list)
    for p, v in vec.items():
        for w, x in v.items():
            inv[w].append((p, x))

    # hub topik
    hitung = Counter(x for tg in topik.values() for x in tg)
    hubs = {x for x, n in hitung.items() if n >= MIN_HUB}

    # 3) tulis bagian otomatis
    blok_re = re.compile(rf"\n*{re.escape(JUDUL_BAGIAN)}\n{re.escape(MULAI)}.*?{re.escape(SELESAI)}\n?", re.S)
    ditulis = 0
    anggota_hub = defaultdict(list)
    for p, (t, fm, body) in data.items():
        t_bersih = blok_re.sub("\n", t).rstrip() + "\n"
        if p in vec:
            skor = defaultdict(float)
            for w, x in vec[p].items():
                for q, y in inv[w]:
                    if q != p:
                        skor[q] += x * y
            for q in list(skor):
                sama = len(topik[p] & topik[q])
                skor[q] += 0.08 * min(sama, 3) + (0.05 if data[q][1].get("kategori") == fm.get("kategori") else 0)
            pilih = [q for q in sorted(skor, key=skor.get, reverse=True) if skor[q] >= AMBANG][:MAKS]
            baris = []
            th = sorted(x for x in topik[p] if x in hubs)
            for x in th:
                anggota_hub[x].append(p)
            if th:
                baris.append("- Topik: " + ", ".join(f"[[{nama_hub(x)}]]" for x in th))
            for q in pilih:
                sama = sorted(topik[p] & topik[q])
                baris.append(f"- [[{q.stem}]]" + (f" (tag sama: {', '.join(sama[:3])})" if sama else ""))
            if baris:
                t_bersih += f"\n{JUDUL_BAGIAN}\n{MULAI}\n" + "\n".join(baris) + f"\n{SELESAI}\n"
        if t_bersih != t or data[p][0] != p.read_text(encoding="utf-8"):
            p.write_text(t_bersih, encoding="utf-8")
            ditulis += 1

    # 4) hub topik
    TOPIK.mkdir(exist_ok=True)
    aktif = set()
    for x in sorted(hubs):
        f = TOPIK / f"{nama_hub(x)}.md"
        aktif.add(f.name.lower())
        kat = Counter(data[q][1].get("kategori", "").strip('"') for q in anggota_hub[x]).most_common(2)
        isi = ["---", "tipe: topik", f"tag: {x}", f"jumlah: {len(anggota_hub[x])}", "---", "",
               f"# {nama_hub(x)}", "",
               f"Hub otomatis untuk tag **{x}**. Dibuat oleh `skrip/hubungkan.py`; jangan diedit manual.", "",
               "Kategori utama: " + ", ".join(k for k, _ in kat if k), "", "## Catatan", ""]
        isi += [f"- [[{q.stem}]]" for q in sorted(anggota_hub[x], key=lambda q: q.stem.lower())]
        f.write_text("\n".join(isi) + "\n", encoding="utf-8")
    for f in TOPIK.glob("Topik - *.md"):
        if f.name.lower() not in aktif and "Hub otomatis untuk tag" in f.read_text(encoding="utf-8"):
            f.unlink()
    print(f"link rusak diperbaiki: {diperbaiki}; catatan diperbarui: {ditulis}; "
          f"catatan terhubung: {sum(1 for p in vec)} dari {len(files)}; hub topik: {len(hubs)}")


if __name__ == "__main__":
    main()

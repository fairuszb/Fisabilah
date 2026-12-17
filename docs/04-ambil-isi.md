# 4. Ambil isi asli

Coba satu simpanan dulu. Ganti `<id>` dengan baris pertama di `antrean.txt`:

```powershell
uv run skrip/ambil_isi.py <id>
```

Kalau berhasil, ambil satu batch:

```powershell
uv run skrip/ambil_isi.py
```

Satu batch berisi maksimal 30 simpanan, dengan jeda acak 30 sampai 60 detik di antaranya. Jeda ini menjaga akunmu, jadi jangan dihilangkan. Jalankan lagi untuk batch berikutnya; yang sudah selesai dilewati.

## Hasil per simpanan

Semuanya ada di `<media>/<id>/`:

| Berkas | Isi |
|---|---|
| `video.mp4` atau `foto-01.jpg`, … | Media asli |
| `transkrip.srt` | Ucapan beserta waktunya |
| `frame/` | Satu gambar tiap 2 detik, ditambah satu gambar per adegan |
| `kontak-1.jpg`, … | Lembar kontak: kumpulan frame berlabel waktu |
| `bahan.md` | Ringkasan bahan dan transkrip |
| `selesai.json` | Penanda bahwa bahannya lengkap |
| `error.txt` | Alasan gagal (hanya ada kalau gagal) |

## Kapan skrip berhenti sendiri

- Ada tanda limit, verifikasi, atau permintaan login dari Instagram.
- Tiga unduhan gagal berturut-turut.

Jangan dipaksa. Tunggu beberapa jam, buka Instagram di Firefox untuk memastikan akunmu baik-baik saja, lalu jalankan lagi.

## Simpanan yang gagal

```powershell
uv run skrip/ambil_isi.py <id>       # coba ulang satu ID
uv run skrip/catat_gagal.py          # catat semua yang gagal sebagai BELUM DIVERIFIKASI
```

Simpanan yang sudah dicatat gagal tetap bisa dicoba ulang lain waktu. Kalau berhasil, bedah seperti biasa dan catatan lamanya akan diganti.

ID yang diawali tanda `-` perlu `--` di depannya: `uv run skrip/ambil_isi.py -- -AbC123`.

## Pakai berkas sendiri

Kalau videonya sudah ada di komputer, tidak perlu mengunduh:

```powershell
uv run skrip/ambil_isi.py <id> --lokal "C:\video\rekaman.mp4"
```

Lanjut: [5. Bedah dengan Claude Code](05-bedah.md)

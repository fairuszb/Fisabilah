# 3. Impor ke vault

Lihat dulu hasilnya tanpa menulis apa pun:

```powershell
uv run skrip/impor_reels.py "C:\Users\<nama>\Downloads\ekspor.zip" --coba
```

Kalau jumlahnya masuk akal, jalankan tanpa `--coba`:

```powershell
uv run skrip/impor_reels.py "C:\Users\<nama>\Downloads\ekspor.zip"
```

## Yang dibuat

- `00 Peta/peta_simpanan.csv` di vault: daftar semua simpanan
- `01 Video/`: satu catatan awal per simpanan, berstatus `belum-dibedah`
- `<media>/<id>/caption.txt`: caption lengkap
- `<media>/antrean.txt`: urutan kerja, satu ID per baris

**ID** adalah kode di link Instagram. Contoh: `instagram.com/reel/CONTOH00001/` punya ID `CONTOH00001`.

Kategori pada tahap ini hanya **dugaan** dari koleksi, tagar, dan caption, untuk mengurutkan antrean. Kategori akhir ditentukan setelah isinya dibedah.

## Memilih yang dibedah

Semua simpanan baru masuk antrean. Buka `antrean.txt` dengan Notepad untuk menghapus ID yang tidak perlu dibedah, atau memindahkan yang penting ke atas.

Lanjut: [4. Ambil isi asli](04-ambil-isi.md)

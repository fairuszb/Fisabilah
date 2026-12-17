# 6. Hubungkan catatan dan perawatan rutin

## Hubungkan catatan

Setelah selesai membedah, jalankan:

```powershell
uv run skrip/hubungkan.py
```

Skrip ini menambahkan maksimal lima catatan yang mirip ke setiap catatan, memperbaiki link yang rusak, dan membuat hub topik di `04 Topik` untuk tag yang dipakai minimal 8 catatan. Buka **Graph view** di Obsidian untuk melihat hasilnya.

Jalankan lagi setiap kali ada catatan baru. Menjalankannya berulang kali tidak membuat link ganda.

## Lihat progres

```powershell
uv run skrip/progres.py
```

Rinciannya ada di `<media>/PROGRESS.md`.

## Menambah simpanan baru

Misalnya sebulan sekali:

1. Ekspor lagi dari Instagram. Rentang tanggalnya mulai dari ekspor terakhir. Tumpang tindih beberapa hari tidak masalah.
2. Jalankan `impor_reels.py` dengan ZIP baru. Simpanan yang sudah ada dilewati.
3. Ulangi langkah ambil isi, bedah, dan hubungkan.

## Cadangan

Salin folder `vault` dan `<media>/_bedah` ke tempat lain secara berkala. Versi lama sebuah catatan dipindah ke `<media>/_cadangan`, tidak dihapus.

Lanjut: [7. Masalah yang sering muncul](07-masalah.md)

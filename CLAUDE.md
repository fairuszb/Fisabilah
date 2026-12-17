# Fisabilah: petunjuk kerja

Proyek ini membedah simpanan Instagram pengguna menjadi catatan Obsidian berbahasa Indonesia.
Baca `ATURAN-BEDAH.md` sampai habis sebelum membedah. Aturannya wajib.

Lokasi vault dan media ada di `konfigurasi.toml` (nilai bawaan di `konfigurasi.contoh.toml`).

## Satu simpanan
1. `uv run skrip/lihat.py [id]`: baca seluruh keluarannya.
2. Buka **semua** gambar di daftar WAJIB DIBUKA SEMUA. Kalau teksnya kecil atau gambar cepat berganti: `uv run skrip/rapat.py <id> [--fps 4]`.
3. Tulis `<media>/_bedah/<id>.md` dengan format seperti `contoh/contoh-bedah.md`.
4. `uv run skrip/tuntas.py <id>`. Kalau ditolak, perbaiki penyebabnya. Jangan mengubah angka bukti hanya supaya lolos.

Kerjakan satu per satu sampai yang bahannya siap habis, lalu jalankan `uv run skrip/hubungkan.py`.

## Unduhan
- `uv run skrip/ambil_isi.py` mengambil satu batch. Kode keluar 2 atau 3: berhenti dan laporkan ke pengguna.
- Yang gagal dicatat dengan `uv run skrip/catat_gagal.py`.

## Batasan
- Jangan mengirim atau meng-commit data pengguna: ekspor, media, catatan, cookie, log, `konfigurasi.toml`.
- Jangan pakai `git add -f` dan jangan melonggarkan `.gitignore`.
- Tanyakan dulu sebelum memasang alat baru atau menghapus berkas.
- Laporkan apa adanya: berapa selesai, berapa gagal, dan alasannya.

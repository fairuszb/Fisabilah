# 7. Masalah yang sering muncul

| Masalah | Penyebab dan solusi |
|---|---|
| `python` tidak ditemukan atau malah membuka Microsoft Store | Jalankan skrip dengan `uv run skrip/...`, bukan `python` |
| `uv` atau `yt-dlp` tidak dikenali | Tutup PowerShell dan buka lagi. Kalau masih, jalankan `uv tool update-shell` |
| `saved_posts.json tidak ditemukan` | Ekspor tidak mencentang *Tersimpan*, atau formatnya HTML. Ulangi ekspor |
| `Susunan JSON ekspor tidak dikenali` | Instagram mengubah format ekspor. Sesuaikan fungsi `urai` dan `muat` di `skrip/impor_reels.py` |
| Caption atau nama akun kosong setelah impor | Skrip diuji dengan ekspor berbahasa Indonesia. Label bahasa lain mungkin perlu ditambahkan di fungsi `urai` |
| `BELUM LOGIN` padahal sudah login | Login harus di Firefox, bukan browser lain. Tutup Firefox lalu periksa lagi |
| Semua unduhan tiba-tiba gagal | Perbarui alatnya: `uv tool upgrade yt-dlp gallery-dl` |
| HTTP 400 atau 500 pada satu video saja | Videonya mungkin dihapus, dikunci, atau server bermasalah. Coba lagi lain hari, lalu catat gagal |
| Skrip berhenti karena tanda limit atau login | Tunggu beberapa jam. Jangan mengurangi jeda |
| Transkripsi gagal di kartu NVIDIA | Coba versi CUDA 11.8, model `ggml-small.bin`, atau versi CPU |
| Transkrip berisi kalimat aneh | Whisper kadang mengarang saat hanya ada musik atau hening. Abaikan, dan cocokkan dengan teks di layar |
| Komputer mati di tengah proses | Jalankan perintah yang sama. Simpanan tanpa `selesai.json` diproses ulang |
| Tabel di Obsidian kosong | Aktifkan plugin bawaan **Bases** di Settings → Core plugins |

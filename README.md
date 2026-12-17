# Fisabilah (Progres Otak Kedua Reels Media)

##Ubah reels dan postingan yang kamu **simpan** di Instagram menjadi catatan Obsidian berbahasa Indonesia. Setiap catatan dibuat dari isi aslinya: suaranya ditranskrip, gambarnya dilihat, dan captionnya dibaca.

Proyek oleh **ig: [fairuszb_](https://www.instagram.com/fairuszb_/)**

<img width="1280" height="640" alt="image" src="https://github.com/user-attachments/assets/3a74a350-3f0f-4c1c-a261-1f967bae4c7a" />


## Cara kerjanya

1. **Ekspor.** Minta data simpananmu dari Instagram dalam format JSON.
2. **Impor.** Skrip membuat daftar simpanan dan antrean kerja.
3. **Ambil isi.** Skrip mengunduh media, membuat transkrip, dan menyusun gambar menjadi lembar kontak.
4. **Bedah.** Claude Code membaca semua bahan itu, lalu menulis catatannya.
5. **Hubungkan.** Catatan yang mirip saling ditautkan, sehingga Graph view Obsidian tersambung.

Aturan utamanya: **dilarang menduga**. Simpanan yang gagal diunduh ditandai `BELUM DIVERIFIKASI` dan isinya tidak dikarang.

<img width="1600" height="500" alt="image" src="https://github.com/user-attachments/assets/5b9b8e48-103c-4352-b377-179e22c184f6" />

## Tutorial

Ikuti berurutan:

1. [Persiapan: pasang alat](docs/01-persiapan.md)
2. [Unduh data simpanan dari Instagram](docs/02-ekspor-instagram.md)
3. [Impor ke vault](docs/03-impor.md)
4. [Ambil isi asli](docs/04-ambil-isi.md)
5. [Bedah dengan Claude Code](docs/05-bedah.md)
6. [Hubungkan catatan dan perawatan rutin](docs/06-hubungkan-dan-rawat.md)
7. [Masalah yang sering muncul](docs/07-masalah.md)

Sudah pernah memasang semuanya? Ini ringkasannya:

```powershell
uv run skrip/siapkan.py                     # sekali saja: buat vault dan periksa alat
uv run skrip/impor_reels.py "ekspor.zip"    # setiap ada ekspor baru
uv run skrip/ambil_isi.py                   # unduh satu batch (maksimal 30)
claude                                      # lalu minta: "bedah semua yang bahannya sudah siap"
uv run skrip/hubungkan.py                   # setelah selesai membedah
```

## Isi repo

| Lokasi | Isi |
|---|---|
| `docs/` | Tutorial langkah demi langkah |
| `skrip/` | Skrip Python, dijalankan dengan `uv` |
| `templat/` | Templat awal vault Obsidian |
| `contoh/contoh-bedah.md` | Contoh format catatan (isinya karangan) |
| `ATURAN-BEDAH.md` | Aturan yang wajib diikuti saat membedah |
| `CLAUDE.md` | Petunjuk kerja yang dibaca Claude Code secara otomatis |
| `konfigurasi.contoh.toml` | Lokasi folder, jeda unduhan, dan daftar kategori |

## Privasi dan batas pemakaian

- Data pribadi tidak disimpan di repo ini. Video, catatan, dan daftar simpanan berada di dua folder terpisah di komputermu.
- `.gitignore` menolak semua berkas, kecuali yang didaftarkan. Jangan pakai `git add -f`.
- Skrip tidak pernah meminta kata sandi. yt-dlp dan gallery-dl memakai sesi Instagram yang sudah ada di Firefox.
- Saat membedah, transkrip, caption, dan gambar dibaca oleh Claude, jadi bahan itu dikirim ke layanan Anthropic.
- Pengunduhan otomatis bisa melanggar ketentuan Instagram dan berisiko membatasi akunmu. Pakai seperlunya dan tanggung sendiri risikonya.
- Video tetap milik pembuatnya. Pakai hasilnya untuk belajar pribadi, dan jangan unggah ulang videonya.

## Terima kasih

Proyek ini berjalan berkat alat-alat berikut:

- [yt-dlp](https://github.com/yt-dlp/yt-dlp) dan [gallery-dl](https://github.com/mikf/gallery-dl): mengunduh media
- [FFmpeg](https://ffmpeg.org/) dan [PySceneDetect](https://www.scenedetect.com/): mengolah video dan mengambil gambar
- [whisper.cpp](https://github.com/ggml-org/whisper.cpp): mengubah suara menjadi teks
- [uv](https://docs.astral.sh/uv/): menjalankan skrip Python
- [Obsidian](https://obsidian.md/): membaca dan menghubungkan catatan
- [Claude Code](https://code.claude.com/docs): membedah bahan dan menulis catatan

Fisabilah adalah proyek pribadi dan tidak berafiliasi dengan Instagram maupun pembuat alat-alat di atas.

## Lisensi

Skrip dan tutorial ini memakai [lisensi MIT](LICENSE). Lisensi ini tidak mencakup video, caption, atau konten Instagram milik orang lain.

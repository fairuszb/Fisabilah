# 1. Persiapan

Tutorial ini ditulis dan diuji di Windows 10. Perintahnya dijalankan di **PowerShell**. Di Mac atau Linux skripnya mungkin jalan, tetapi belum diuji.

## Yang dibutuhkan

| Alat | Untuk apa |
|---|---|
| [uv](https://docs.astral.sh/uv/) | Menjalankan skrip Python. Python tidak perlu dipasang sendiri |
| FFmpeg | Mengolah video dan audio |
| yt-dlp dan gallery-dl | Mengunduh reel dan carousel |
| PySceneDetect | Mengambil gambar di setiap pergantian adegan |
| whisper.cpp | Mengubah suara menjadi teks di komputermu sendiri |
| Firefox | Menyimpan sesi login Instagram |
| [Obsidian](https://obsidian.md/) | Membaca catatan |
| [Claude Code](https://code.claude.com/docs) | Membedah bahan. Butuh akun Claude berbayar atau kredit API |

Siapkan ruang disk yang lega, karena semua video dan gambarnya disimpan. Kartu grafis NVIDIA mempercepat transkripsi, tetapi tidak wajib.

## Langkah 1: pasang program

```powershell
winget install astral-sh.uv
winget install Gyan.FFmpeg
winget install Mozilla.Firefox
winget install Obsidian.Obsidian
winget install Git.Git
```

Tutup PowerShell, buka lagi, lalu:

```powershell
uv tool install yt-dlp
uv tool install gallery-dl
uv tool install "scenedetect[opencv-headless]"
uv tool update-shell
```

Pasang Claude Code dengan mengikuti [petunjuk resminya](https://code.claude.com/docs).

## Langkah 2: pasang whisper.cpp

1. Buka [halaman rilis whisper.cpp](https://github.com/ggml-org/whisper.cpp/releases). Rilis teratas kadang tidak punya berkas Windows. Kalau begitu, turun ke rilis yang bagian *Assets*-nya berisi ZIP.
2. Unduh salah satu:
   - Tanpa kartu NVIDIA: `whisper-bin-x64.zip`
   - Dengan kartu NVIDIA: ZIP yang namanya memuat `cuda` atau `cublas`. Versi 11.8 cocok untuk kartu lama.
3. Ekstrak ke `C:\Users\<nama>\tools\whisper\`.
4. Unduh model suara ke `C:\Users\<nama>\tools\whisper\models\`. Cukup satu:

| Model | Ukuran | Cocok untuk |
|---|---|---|
| [ggml-large-v3-turbo-q8_0.bin](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q8_0.bin) | 834 MB | Hasil lebih teliti |
| [ggml-small.bin](https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin) | 465 MB | Komputer yang lebih lambat |

## Langkah 3: ambil repo ini dan atur lokasinya

Di halaman GitHub repo ini, klik **Code → Download ZIP**, lalu ekstrak. Bisa juga dengan `git clone`. Buka PowerShell di foldernya, lalu:

```powershell
Copy-Item konfigurasi.contoh.toml konfigurasi.toml
notepad konfigurasi.toml
```

Yang perlu diisi:

- `vault` dan `media`: dua folder **berbeda**. Keduanya sebaiknya di luar folder repo.
- `program` di bagian `[whisper]`: lokasi `whisper-cli.exe` hasil ekstrak. Pakai garis miring `/`, contohnya `"~/tools/whisper/Release/whisper-cli.exe"`.
- `[koleksi]` (boleh dilewati): nama koleksi Instagram-mu dan kategorinya.
- `[[kategori]]` (boleh diubah): kalau mengubah kategori, tulis ulang seluruh daftarnya.

## Langkah 4: login Instagram di Firefox

Buka Firefox, login ke instagram.com seperti biasa, lalu tutup Firefox. Kata sandi tidak pernah diketik ke skrip.

## Langkah 5: siapkan vault dan periksa alat

```powershell
uv run skrip/siapkan.py
```

Semua baris harus `[OK]`. Kalau ada yang kurang, perbaiki, lalu periksa lagi dengan `uv run skrip/siapkan.py --cek`.

Terakhir, buka Obsidian, pilih **Open folder as vault**, dan arahkan ke folder `vault` tadi.

Lanjut: [2. Unduh data simpanan dari Instagram](02-ekspor-instagram.md)

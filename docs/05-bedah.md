# 5. Bedah dengan Claude Code

Buka PowerShell di folder repo ini, lalu jalankan:

```powershell
claude
```

Claude Code otomatis membaca `CLAUDE.md`, yang mengarahkannya ke [ATURAN-BEDAH.md](../ATURAN-BEDAH.md). Mulai dengan satu simpanan:

> Bedah simpanan pertama di antrean yang bahannya sudah siap. Ikuti ATURAN-BEDAH.md.

Saat Claude Code meminta izin membaca folder media dan vault, izinkan kedua folder itu saja.

Periksa hasilnya di Obsidian. Kalau sudah sesuai, lanjutkan:

> Lanjutkan membedah semua yang bahannya sudah siap, satu per satu.

## Yang terjadi pada setiap simpanan

1. `uv run skrip/lihat.py` menampilkan transkrip, caption, dan daftar lembar kontak.
2. Claude membuka **semua** lembar kontak. Untuk teks kecil atau video cepat, `uv run skrip/rapat.py <id>` membuat lembar yang lebih besar dan rapat.
3. Claude menulis `<media>/_bedah/<id>.md` sesuai [contoh](../contoh/contoh-bedah.md).
4. `uv run skrip/tuntas.py <id>` memeriksa catatan, menulisnya ke vault, dan mengeluarkan ID dari antrean.

`tuntas.py` menolak catatan `SELESAI` kalau bahannya belum ada, ada bagian yang hilang, atau jumlah frame yang dibaca belum lengkap. Angka frame itu ditulis oleh Claude sendiri, jadi tetap periksa beberapa catatan secara acak dengan menonton videonya.

## Kalau terhenti di tengah jalan

Progres disimpan di berkas, bukan di percakapan. Buka Claude Code lagi dan tulis:

> Baca PROGRESS.md di folder media, lalu lanjutkan pekerjaan.

Lanjut: [6. Hubungkan catatan dan perawatan rutin](06-hubungkan-dan-rawat.md)

# 2. Unduh data simpanan dari Instagram

Instagram menyediakan salinan datamu secara resmi. Yang dibutuhkan hanya data **Tersimpan** (Saved), bukan Suka (Likes).

1. Buka <https://accountscenter.instagram.com/info_and_permissions/dyi/>. Lewat aplikasi: **Pengaturan → Pusat Akun → Informasi dan izin Anda → Unduh informasi Anda**.
2. Pilih **Unduh atau transfer informasi**, lalu pilih akunmu.
3. Pilih **Sebagian informasi Anda**, lalu centang **Tersimpan** saja.
4. Pilih **Unduh ke perangkat**.
5. Atur pilihannya:
   - **Rentang tanggal**: *Sepanjang waktu* untuk ekspor pertama
   - **Format**: **JSON**, bukan HTML
   - **Kualitas media**: Rendah
6. Mulai ekspor, lalu tunggu pemberitahuan. Prosesnya bisa beberapa menit sampai beberapa hari.
7. Kembali ke halaman yang sama dan unduh berkas ZIP-nya. Tidak perlu diekstrak.

Nama menu bisa sedikit berbeda karena Instagram sering mengubahnya.

## Isi yang dipakai

| Berkas di dalam ZIP | Isi |
|---|---|
| `your_instagram_activity/saved/saved_posts.json` | Daftar postingan yang disimpan (wajib ada) |
| `your_instagram_activity/saved/saved_collections.json` | Koleksi simpanan (tidak wajib) |

## Penting

ZIP ini berisi **data pribadi**. Jangan dibagikan, jangan diunggah ke GitHub, dan hapus kalau sudah tidak dipakai.

Lanjut: [3. Impor ke vault](03-impor.md)

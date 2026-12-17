---
tipe: kategori
---

# {{kategori}}

```base
filters:
  and:
    - file.inFolder("01 Video")
    - file.hasLink(this.file)
views:
  - type: table
    name: Semua
    order: [file.name, akun, status, nilai, tanggal_bedah]
```

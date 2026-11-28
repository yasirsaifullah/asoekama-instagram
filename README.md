# Posting Otomatis Instagram @asoekama (API Meta)

> **Status 28 Nov 2026: belum aktif.** Aplikasi Meta "Asoekama Penjadwal Konten" sudah dibuat, tetapi token belum bisa dibuat. Penyebabnya, @asoekama terdaftar di portofolio bisnis lain yang dibatasi Meta. Untuk sementara, posting dijadwalkan manual lewat fitur jadwal di aplikasi Instagram. Begitu kepemilikan @asoekama beres, ikuti `PANDUAN-TOKEN-META.md` (pakai token System User + variabel `IG_USER_ID`).

Sistem ini memposting konten Instagram yang **sudah disetujui Direktur** secara otomatis pada jam yang ditentukan. Caranya lewat **Instagram API resmi dari Meta** dan **GitHub Actions** (gratis, tetap berjalan walau Mac mati).

## Cara kerja singkat
1. Daftar posting ada di **`antrean.json`**: tanggal, jam, gambar, caption, dan status.
2. Setiap 15 menit, GitHub menjalankan `jadwal.py`. Posting yang waktunya sudah tiba **dan** bertanda `"disetujui": true` akan langsung tayang.
3. Setelah tayang, statusnya otomatis berubah menjadi `"terposting"`.

> 🔒 **Pengaman**
> - Posting **tidak akan tayang** sebelum Direktur mengubah `"disetujui": false` menjadi `true` untuk posting tersebut.
> - Token Meta hanya disimpan di **GitHub Secrets**, tidak pernah ditulis di file.
> - Skrip berhenti sendiri jika token bukan milik @asoekama.

## Isi folder
| File | Fungsi |
|---|---|
| `antrean.json` | Jadwal posting dan statusnya |
| `media/` | Gambar JPEG (dan video Reels) yang akan diposting |
| `jadwal.py` | Program pemosting |
| `.github/workflows/posting-instagram.yml` | Penjadwal otomatis di GitHub |
| `alat/siapkan_minggu1.py` | Menyiapkan gambar dan antrean dari folder draf |
| `PANDUAN-TOKEN-META.md` | Langkah membuat token Meta (dikerjakan Direktur) |

## Status posting
- `terjadwal`: menunggu jam tayang (tayang hanya jika `disetujui: true`)
- `menunggu_video`: Reels yang videonya belum ada
- `terposting`: sudah tayang
- `gagal`: ada masalah, lihat `catatan_gagal`

## Menjalankan uji coba
- **Di Mac:** `MODE=uji python3 jadwal.py` memeriksa antrean tanpa memposting.
- **Di GitHub:** tab **Actions → Posting Instagram terjadwal → Run workflow**. Pilih `uji` atau `cek-token`.

## Batasan dari Meta
- Gambar harus **JPEG**. Carousel 2–10 gambar. Maksimal 100 posting per 24 jam.
- Token akses berlaku **60 hari** dan perlu diperbarui sebelum habis (lihat panduan token).
- Jam tayang bisa mundur **beberapa menit sampai ±20 menit**, karena GitHub tidak selalu tepat waktu.

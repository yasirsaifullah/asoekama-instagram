# Panduan Membuat Token Meta (dikerjakan Direktur)

Token adalah "kunci" yang mengizinkan sistem memposting ke @asoekama. **Token hanya Bapak yang membuat dan menyimpannya.** Jangan kirim token lewat chat atau WhatsApp, dan jangan tempel di file mana pun.

> Nama menu di situs Meta kadang sedikit berubah. Jika ada yang berbeda, kirim tangkapan layarnya dan saya bantu menunjukkan langkahnya.
> ⚠️ Gunakan akun dan portofolio bisnis **Asoekama**, bukan milik Inmedicall.

## Langkah 0: Pastikan @asoekama akun profesional
Di aplikasi Instagram: **Profil → ☰ → Pengaturan → Jenis akun dan alat**. Jika tertulis "Beralih ke akun pribadi", berarti sudah akun profesional ✅.

## Langkah 1: Buat aplikasi Meta (sekali saja)
1. Buka **developers.facebook.com** dan login dengan akun Facebook Bapak.
2. Jika baru pertama kali, daftar sebagai developer (Meta meminta verifikasi nomor HP).
3. Klik **My Apps / Aplikasi Saya → Create App / Buat Aplikasi**.
4. Pilih kasus penggunaan **"Manage messaging & content on Instagram"** (Kelola pesan & konten di Instagram).
5. Nama aplikasi: `Asoekama Penjadwal IG`. Email kontak: admin@asoekama.co.id.
6. Hubungkan ke portofolio bisnis **Asoekama**, atau pilih "belum ada" jika belum punya.

## Langkah 2: Hubungkan @asoekama dan buat token
1. Di dasbor aplikasi, buka **Instagram → API setup with Instagram login**.
2. Pada bagian **"Generate access tokens"**, klik **Add account**, lalu login ke **@asoekama**.
3. Jika diminta, terima undangan penguji (*tester*) di aplikasi Instagram: **Pengaturan → Aplikasi dan situs web → Undangan penguji → Terima**.
4. Pastikan izin **instagram_business_basic** dan **instagram_business_content_publish** dicentang.
5. Klik **Generate token** di samping @asoekama, lalu **salin token**.

## Langkah 3: Simpan token di GitHub (bukan di chat)
1. Buka repo **github.com/yasirsaifullah/asoekama-instagram**.
2. **Settings → Secrets and variables → Actions → New repository secret**.
3. **Name:** `IG_ACCESS_TOKEN` · **Secret:** tempel token tadi → **Add secret**.
4. Beri tahu saya "token sudah disimpan". Saya akan menjalankan **cek-token**, yang hanya memeriksa akun dan tidak memposting apa pun.

## Langkah 4: Setujui posting
Di file `antrean.json`, ubah `"disetujui": false` menjadi `true` untuk posting yang boleh tayang. Bisa juga cukup bilang ke saya, misalnya "posting 01 dan 03 disetujui", lalu saya yang mengubahnya.

## Perpanjang token setiap ±50 hari
Token berlaku 60 hari. Sebelum habis, ulangi **Langkah 2 nomor 5** lalu **Langkah 3** (perbarui secret yang sama). Saya bisa membuatkan pengingat.

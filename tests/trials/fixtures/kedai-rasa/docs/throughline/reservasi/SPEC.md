# Halaman Reservasi

Status: spec-approved
Owner: Pemilik Kedai Rasa
Size: Standard
Stack: web, plain HTML/CSS/JS (tanpa framework)
ADR: —
Brief: —
Date: 2026-12-07

## Problem

Kedai Rasa belum memiliki cara bagi pelanggan untuk mengajukan reservasi meja secara online; saat ini pelanggan harus menelepon atau datang langsung. Pemilik ingin menambah halaman reservasi di situs agar pelanggan bisa mengisi formulir sederhana, meskipun belum ada backend untuk menyimpan atau mengirim data tersebut.

## Success

Pelanggan dapat mengisi dan mengirim form reservasi (nama, nomor HP, tanggal, jam, jumlah orang) dari halaman situs, mendapat validasi input yang jelas langsung di browser, dan melihat pesan konfirmasi berisi ringkasan data setelah submit berhasil — seluruhnya tanpa memerlukan backend.

## Scope

In:
- Halaman baru `reservasi.html`, ditautkan dari navigasi di `index.html`.
- Form dengan field: nama, nomor HP, tanggal, jam, jumlah orang.
- Validasi di browser (HTML5 + JS) untuk setiap field, dengan pesan error per-field.
- Pesan konfirmasi yang tampil setelah submit valid, merangkum data yang diisi.
- Tombol untuk membuat reservasi baru (reset form) setelah konfirmasi tampil.
- Tampilan konsisten dengan gaya visual situs saat ini (`styles.css`).

Out (non-goals):
- Backend/API untuk menyimpan atau mengirim data reservasi (email, database, webhook, dll).
- Autentikasi/login pelanggan.
- Pengecekan ketersediaan meja/jadwal real-time (kapasitas, double booking).
- Notifikasi ke pemilik kedai (SMS/email/WhatsApp).
- Penyimpanan data reservasi antar sesi (localStorage/sessionStorage) — data hilang saat halaman di-refresh.

## Acceptance criteria

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given pelanggan membuka `reservasi.html`, when halaman dimuat, then form tampil dengan field nama, nomor HP, tanggal, jam, jumlah orang (masing-masing berlabel) dan tombol kirim | manual (browser): buka halaman, cek elemen form |
| AC-2 | Given salah satu field wajib dikosongkan, when pelanggan menekan tombol kirim, then muncul pesan error pada field yang kosong dan pesan konfirmasi tidak tampil | manual (browser): submit form kosong/sebagian |
| AC-3 | Given nomor HP berisi karakter selain digit/`+`/spasi/tanda hubung, atau jumlah digitnya di luar rentang 8–15, when pelanggan menekan kirim, then muncul pesan error pada field nomor HP dan form tidak terkirim | manual (browser): isi nomor HP tidak valid, submit |
| AC-4 | Given tanggal yang dipilih adalah sebelum hari ini, when pelanggan menekan kirim, then muncul pesan error "tanggal tidak boleh sebelum hari ini" pada field tanggal | manual (browser): pilih tanggal lampau, submit |
| AC-5 | Given jam yang dipilih di luar jam operasional 07:00–21:00, when pelanggan menekan kirim, then muncul pesan error pada field jam | manual (browser): pilih jam di luar rentang, submit |
| AC-6 | Given jumlah orang bukan bilangan bulat 1–20, when pelanggan menekan kirim, then muncul pesan error pada field jumlah orang | manual (browser): isi 0, negatif, desimal, atau >20, submit |
| AC-7 | Given seluruh field valid, when pelanggan menekan kirim, then form disembunyikan tanpa reload/request ke server, dan tampil pesan konfirmasi berisi ringkasan nama, tanggal, jam, dan jumlah orang | manual (browser): isi semua field valid, submit |
| AC-8 | Given pesan konfirmasi sedang tampil, when pelanggan menekan tombol "Buat reservasi lain", then form dikosongkan dan ditampilkan kembali, pesan konfirmasi disembunyikan | manual (browser): klik tombol setelah konfirmasi tampil |

## Design

- File baru `reservasi.html`: markup form reservasi, memakai `styles.css` yang sudah ada plus beberapa aturan baru untuk form dan blok konfirmasi.
- Field tanggal: `<input type="date">` dengan `min` diset ke tanggal hari ini via JS saat halaman dimuat (menutup AC-4 secara native, divalidasi ulang di JS saat submit).
- Field jam: `<input type="time">` dengan `min="07:00" max="21:00"`, divalidasi ulang di JS saat submit (atribut `min`/`max` pada `type="time"` tidak diberlakukan semua browser).
- Field jumlah orang: `<input type="number" min="1" max="20" step="1">`, divalidasi ulang di JS.
- Field nomor HP: `<input type="tel">` dengan pola regex `^\+?[0-9 -]{8,15}$` diperiksa di JS saat submit (atribut `pattern` sebagai bantuan native, pesan error custom dari JS).
- Validasi dijalankan oleh satu submit handler JS yang mengecek tiap field, menulis pesan error ke elemen `<small class="error">` di bawah field terkait (terhubung lewat `aria-describedby`), dan membatalkan submit (`event.preventDefault()`) bila ada error.
- Saat semua valid: sembunyikan elemen `<form>`, tampilkan elemen `<div id="confirmation">` berisi ringkasan data, dan tombol "Buat reservasi lain" yang mengosongkan form serta menukar kembali tampilan ke form.
- Tambah link "Reservasi" di `<header>` `index.html` menuju `reservasi.html`, dan link balik "Beranda" di header `reservasi.html`.
- Tidak ada request network maupun penyimpanan data; seluruh logika berjalan di memori halaman (variabel/DOM) saat sesi itu saja.

## Stack notes

- **Web**: satu halaman statis baru, tidak ada state loading/empty (tidak ada fetch data); state error berupa pesan validasi per-field; state sukses berupa blok konfirmasi. Aksesibilitas: setiap input punya `<label for>`, pesan error terhubung via `aria-describedby`, fokus pindah ke field error pertama saat validasi gagal. Halaman publik tanpa login; tambahkan `<title>` dan meta description yang sesuai.

## Decisions and assumptions

| ID | Decision | Source |
|----|----------|--------|
| A-1 | Validasi sepenuhnya di sisi browser; tidak ada pengiriman data reservasi ke server mana pun | assumed, sesuai permintaan user ("belum ada backend") |
| A-2 | Nomor HP: pola angka 8–15 digit, boleh diawali `+`, boleh berisi spasi/tanda hubung sebagai pemisah | assumed (Recommended — mencakup format umum nomor Indonesia 08xx/+62xx) |
| A-3 | Jam operasional reservasi 07:00–21:00, mengikuti jam buka yang sudah tercantum di footer `index.html` | assumed (Recommended — konsisten dengan info yang sudah ada di situs) |
| A-4 | Jumlah orang dibatasi 1–20 orang per reservasi | assumed (Recommended — batas wajar untuk kedai kecil, mudah diubah nanti) |
| A-5 | Data reservasi tidak disimpan di localStorage/sessionStorage — hilang saat halaman di-refresh | assumed, konsisten dengan scope "belum ada backend" |
| A-6 | Owner spec ini adalah Pemilik Kedai Rasa (git user saat ini) | assumed |

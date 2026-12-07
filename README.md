# BRIDGE-CLI — Two-Device Local Accessibility Chat

Aplikasi *Command Line Interface* (CLI) untuk komunikasi langsung (*peer-to-peer*) antara **dua perangkat** pada jaringan lokal (LAN/WiFi) yang sama bagi pengguna **tunanetra** dan **tunarungu**.

## Fitur Utama
- **Koneksi Langsung Dua Perangkat (LAN/WiFi):** Terhubung langsung ke alamat IP perangkat tujuan dalam jaringan lokal tanpa server pusat maupun pengelolaan daftar kontak.
- **Dukungan Peran Aksesibilitas:**
  - **Pengguna Tunanetra:** Input suara (rekam suara dengan penyelesaian otomatis saat hening/timeout, percepatan ke *playback* via `Enter`, dan kirim via `Enter` pada *playback*), keluaran suara (*Text-to-Speech* / *screen reader*), serta kontrol pemutaran riwayat sesuai kebutuhan.
  - **Pengguna Tunarungu:** Tampilan riwayat percakapan visual yang jelas di terminal, informasi status koneksi, serta konteks pesan.
- **Riwayat Percakapan & Reply:** Menyimpan riwayat pesan secara lokal per perangkat lawan bicara dan mendukung fitur balasan (*reply*) pesan.
- **Shortcut Keyboard:** Navigasi dan aksi cepat melalui *keyboard* untuk mendukung efisiensi penggunaan di terminal.

## Ruang Lingkup & Batasan
- **In-Scope:** Komunikasi dua perangkat (1-on-1) di jaringan lokal/LAN yang sama, pengiriman/penerimaan pesan, STT & TTS, fitur *reply*, dan riwayat percakapan lokal.
- **Out-of-Scope:** Komunikasi lintas internet / di luar LAN yang sama, enkripsi/keamanan jaringan tingkat lanjut, sesi multi-perangkat (>2 *device*), antarmuka GUI, serta penerjemahan bahasa isyarat penuh (BISINDO).

## Teknologi & Prasyarat
- **Sistem Operasi:** Windows / Linux / macOS (dalam jaringan WiFi/LAN yang sama)
- **Bahasa & Dependensi:** *(Sesuaikan dengan stack tim, misalnya Python 3.x + library jaringan, audio/STT/TTS, dan terminal)*

## Instalasi & Menjalankan Aplikasi
1. Clone repositori ini:
   ```bash
   git clone <url-repository-anda>
   cd <nama-folder-repo>

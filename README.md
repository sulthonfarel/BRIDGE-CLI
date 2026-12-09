# BRIDGE - Komunikasi Tunarungu dan Tunanetra

Aplikasi komunikasi dua arah antara pengguna tunarungu (teks dan visual) dan tunanetra (suara) lewat jaringan lokal (LAN), tanpa internet. Kerangka proyek: sistem koneksi sudah berisi kode, bagian lain diisi per kelompok.

## Persiapan (lakukan sekali sebelum menjalankan)

Butuh **Python 3.10 atau lebih baru** (`python --version`; di Windows kadang `py --version`).

1. Masuk ke folder proyek:

       cd bridge_app

2. Buat virtual environment:

       python -m venv venv

3. Aktifkan (prompt akan berawalan `(venv)`; ulangi di setiap terminal baru):

       # Windows (CMD)
       venv\Scripts\activate
       # Windows (PowerShell)
       venv\Scripts\Activate.ps1
       # macOS / Linux
       source venv/bin/activate

   Jika PowerShell menolak: `Set-ExecutionPolicy -Scope Process Bypass`, lalu ulangi.

4. Pasang pustaka:

       pip install -r requirements.txt

5. Paket sistem (hanya Linux):

       sudo apt install espeak-ng libportaudio2

6. Windows, khusus suara Indonesia: Settings > Time & Language > Speech > Add voices > Indonesian.
7. Izinkan Python di Firewall (jaringan privat) saat popup muncul; port UDP 5051 dan TCP 5050.

Cek hasilnya:

    python suara/text_to_speech.py "Halo, ini tes"

Mengerjakan bagian jaringan saja? Langkah 4 sampai 6 boleh dilewati, karena `koneksi/` hanya memakai pustaka bawaan Python.

## Menjalankan chat

Dua komputer di Wi-Fi/LAN yang sama, jalankan dari dalam `bridge_app` dengan venv aktif:

    python main.py --nama Dimas
    python main.py --nama Aurora

Alurnya: pilih peran (1 Tunanetra, 2 Tunarungu) > scan perangkat > terhubung, ketik `L` Lanjutkan atau `S` Scan ulang > chat setelah kedua sisi Lanjutkan. Hanya perangkat berperan berlawanan yang tersambung.

- Tunarungu: ketik pesan lalu Enter, `/keluar` untuk berhenti.
- Tunanetra: ketik `M` bicara (STT), `S` dengar ulang pesan terakhir, `Q` keluar, masing-masing diakhiri Enter. Setelah `M`, hasil STT dibacakan ulang: Enter saja untuk kirim, `M` untuk rekam ulang, `B` untuk batal; semua keluaran dibacakan (TTS) dan tetap tampil di layar.
- `--peran tunanetra` atau `--peran tunarungu` melewati layar pilih peran.
- Uji di satu komputer: dua terminal dengan port berbeda (`--port 5060` dan `--port 5061`). Ctrl+C untuk batal.
- Antarmuka sekarang minimal (placeholder untuk dikembangkan kelompok masing-masing).

## Virtual environment (venv)

Wajib untuk semua anggota. Alasannya: pustaka suara cukup besar dan bisa bentrok dengan paket lain di komputer; di Linux dan macOS terbaru `pip install` ke Python sistem sering ditolak; dan semua orang jadi memakai versi pustaka yang sama dari `requirements.txt`. Folder `venv/` tidak dimasukkan ke Git (sudah ada di `.gitignore`). Pustaka baru: pasang di venv, tambahkan ke `requirements.txt`, kabari tim.

## Techstack per fitur

| Fitur | Teknologi | Catatan |
|---|---|---|
| Penemuan perangkat | Python stdlib: `socket` (UDP broadcast), `json`, `threading` | Tanpa install |
| Koneksi chat | Python stdlib: `socket` (TCP), `threading`, `queue`, `json` | Tanpa install |
| Format pesan | JSON satu baris per pesan | |
| TTS (teks ke suara) | `pyttsx3` | Offline, memakai suara bawaan OS |
| STT (suara ke teks) | `faster-whisper`, `sounddevice`, `numpy`; opsional `google-genai` (Gemini API) | Whisper offline (model diunduh sekali); Gemini online, aktif jika `GEMINI_API_KEY` diisi |
| Antarmuka Tunarungu | CLI teks (stdlib), versi minimal | Dikembangkan pemilik file |
| Antarmuka Tunanetra | CLI + TTS/STT dari `suara/`, versi minimal | Dikembangkan pemilik file |
| Riwayat pesan | Usulan: stdlib `json` (`.jsonl`) atau `sqlite3` | Dipilih kelompok riwayat |
| Pengujian | Usulan: stdlib `unittest` | Dipilih kelompok uji |

Techstack per file ada di tabel "Struktur, fungsi, dan techstack tiap file" di bawah, dan juga di dua baris komentar awal tiap file (`Modul:` dan `Techstack:`).

## Struktur, fungsi, dan techstack tiap file

Status: **Ditetapkan** = sudah dipakai di kode. **Usulan** = rencana awal, belum ada kode; pemilik file boleh mengubahnya, asal memperbarui tabel ini, baris `# Techstack:` di file, dan `requirements.txt` jika memakai pustaka pihak ketiga.

| File | Fungsi | Techstack | Status |
|---|---|---|---|
| `main.py` | Titik masuk program | stdlib: argparse, socket | Ditetapkan |
| `config.py` | Port dan pengaturan | Tidak ada (konstanta) | Ditetapkan |
| `requirements.txt` | Daftar pustaka pihak ketiga | Daftar pustaka pihak ketiga | Ditetapkan |
| `koneksi/penemuan_perangkat.py` | Saling menemukan perangkat lewat UDP broadcast | stdlib: socket (UDP broadcast), json, threading, time | Ditetapkan |
| `koneksi/sambungan_tcp.py` | Buka, terima, kirim, dan baca koneksi TCP | stdlib: socket (TCP), json, threading | Ditetapkan |
| `koneksi/pesan_tes.py` | Satu pesan tes untuk memastikan koneksi hidup | Tidak ada tambahan | Ditetapkan |
| `inti/alur_aplikasi.py` | Alur: pilih peran, scan, terhubung, lanjut atau scan ulang, chat | stdlib: queue, threading, time, uuid | Ditetapkan |
| `inti/pilih_peran.py` | Layar pilih peran di awal aplikasi | stdlib; memakai `suara/text_to_speech.py` | Ditetapkan |
| `inti/antrean_kejadian.py` | Antrean kejadian antar bagian program | stdlib: queue | Usulan |
| `inti/format_pesan.py` | Format pesan yang dikirim antar perangkat | stdlib: json (mengikuti format pesan di `alur_aplikasi.py`) | Usulan |
| `inti/kontrak_antarmuka.py` | Method yang wajib dimiliki tiap antarmuka | stdlib: abc | Usulan |
| `inti/balas_pesan.py` | Logika membalas pesan tertentu | stdlib saja; memakai id pesan dan field `reply_to` | Usulan |
| `inti/riwayat_pesan.py` | Simpan dan muat riwayat percakapan | stdlib: json (file `.jsonl`) atau sqlite3 | Usulan |
| `tunarungu/antarmuka_teks.py` | Tampilan dan masukan berbasis teks | stdlib: sys, threading (CLI; GUI di luar lingkup SKPL 1.4 poin 2) | Ditetapkan (minimal) |
| `tunarungu/notifikasi_visual.py` | Penanda visual pesan baru dan status lawan | stdlib: kode warna ANSI; atau colorama/rich (pihak ketiga, perlu disepakati) | Usulan |
| `tunarungu/tampilan_riwayat.py` | Tampilan riwayat mode tunarungu | sama dengan notifikasi visual; memakai `inti/riwayat_pesan.py` | Usulan |
| `tunanetra/antarmuka_suara.py` | Masukan dan keluaran berbasis suara | stdlib: sys, threading; memakai modul `suara/` dan `konfirmasi_suara.py` | Ditetapkan (minimal) |
| `tunanetra/konfirmasi_suara.py` | Konfirmasi sebelum pesan dikirim (bacakan ulang hasil STT; Enter kirim, M ulang, B batal) | Tidak ada | Ditetapkan |
| `tunanetra/tombol_pintas.py` | Pemetaan tombol pintas | stdlib: msvcrt (Windows), termios/tty (Linux/macOS) agar tombol tanpa Enter; atau pynput (pihak ketiga, perlu disepakati) | Usulan |
| `tunanetra/riwayat_suara.py` | Pembacaan riwayat lewat suara | memakai `suara/text_to_speech.py` dan `inti/riwayat_pesan.py` | Usulan |
| `suara/speech_to_text.py` | Suara menjadi teks (STT) | faster-whisper, sounddevice, numpy; opsional google-genai (Gemini, menunggu persetujuan SKPL) | Ditetapkan (Whisper); Gemini opsional |
| `suara/text_to_speech.py` | Teks menjadi suara (TTS) | pyttsx3 | Ditetapkan |
| `util/alamat_ip.py` | Mencari IP komputer ini | stdlib: socket | Ditetapkan |
| `util/log_debug.py` | Log teknis untuk debugging | stdlib: logging | Usulan |
| `uji/uji_koneksi.py` | Pengujian koneksi dua perangkat | stdlib: unittest (atau pytest, pihak ketiga) | Usulan |
| `uji/uji_pesan.py` | Pengujian kirim dan terima pesan | stdlib: unittest (atau pytest, pihak ketiga) | Usulan |

## Suara (TTS dan STT)

Belum disambungkan ke antarmuka tunanetra. Tes cepat:

    python suara/text_to_speech.py "Halo, ini tes"   # harus terdengar DUA kali: teks Anda, lalu "Ini ucapan kedua."
    python suara/speech_to_text.py

- STT: saat pertama dipanggil, model Whisper "base" (sekitar 140 MB) diunduh, setelahnya offline. Ubah `MODEL` di `speech_to_text.py` ke "tiny" (cepat, kurang akurat) atau "small" (lebih akurat, lebih lambat). Merekam sampai hening 1,2 detik atau maksimal 15 detik.
- TTS: tanpa suara Indonesia di OS, kata dibaca dengan logat asing.
- Jika pustaka belum terpasang, `ucapkan()` hanya mencetak teks dan `dengarkan()` mengembalikan None dengan pesan jelas.

## STT dengan Gemini (opsional)

Bawaannya STT memakai Whisper offline. Jika variabel lingkungan `GEMINI_API_KEY` terisi, STT memakai Gemini API; kalau Gemini gagal (tanpa internet, kuota habis, model salah), otomatis kembali ke Whisper.

1. Buat API key di Google AI Studio (https://aistudio.google.com), tiap anggota memakai key sendiri.
2. Isi di terminal yang sama dengan tempat program dijalankan:

       # Windows (CMD)
       set GEMINI_API_KEY=isi_key_anda
       # Windows (PowerShell)
       $env:GEMINI_API_KEY="isi_key_anda"
       # macOS / Linux
       export GEMINI_API_KEY=isi_key_anda

3. Cek: `python suara/speech_to_text.py` (baris pertama menampilkan mesin yang dipakai).

- Ganti model: `GEMINI_MODEL=nama_model`. Nama model di dokumentasi Gemini berubah-ubah; cek daftar terbaru di ai.google.dev jika muncul error model tidak ditemukan.
- Paksa offline: `STT_MESIN=whisper`.
- **Jangan** menaruh key di kode, README, atau Git. `.env` sudah ada di `.gitignore`.
- **Perhatian:** audio dikirim ke server Google, jadi butuh internet. SKPL membatasi lingkup ke LAN, jadi pemakaian Gemini perlu disepakati dengan PM/dosen. Cek juga ketentuan data untuk tier yang dipakai.

## Cara kerja koneksi (singkat)

1. Tiap komputer menyiarkan "saya BRIDGE" lewat UDP (port 5051) tiap detik.
2. Komputer lain yang mendengar mencatat IP pengirim.
3. Komputer ber-ID acak lebih kecil membuka koneksi TCP (port 5050), agar tidak terjadi dua koneksi sekaligus.
4. Setelah tersambung, masing-masing mengirim perkenalan (nama dan peran) berformat satu baris JSON, lalu konfirmasi Lanjutkan, lalu chat.

## Kalau tidak saling menemukan

- Windows Firewall: izinkan Python di jaringan privat (UDP 5051 dan TCP 5050).
- Wi-Fi kampus atau publik sering memblokir broadcast; coba hotspot HP.
- Cek IP dengan `ipconfig` (Windows) atau `hostname -I` (Linux).

## Pembagian kerja (isi nama)

| Folder | Pemilik |
|---|---|
| `koneksi/`, `inti/`, `main.py`, `config.py` | Tech Lead |
| `tunarungu/` | (isi) |
| `tunanetra/` | (isi) |
| `suara/` | (isi) |
| `uji/` | (isi) |

## Aturan penulisan

- Tiap file diawali `# Modul:` dan `# Techstack:`. Ganti atau tambah pustaka = perbarui header file, tabel techstack di README ini, dan `requirements.txt`, lalu kabari tim.
- Komentar fungsi hanya satu baris singkat di atas fungsi. Catatan panjang ditulis di README ini.
- Satu file satu pemilik; ubah file orang lain hanya setelah disepakati.

## Catatan

- Antarmuka tunarungu dan tunanetra baru minimal; `koneksi/pesan_tes.py` tidak lagi dipanggil `main.py`, dipertahankan untuk pengujian.
- Belum diuji di dua komputer sungguhan (baru dua proses di satu mesin), dan kode suara belum diuji dengan mikrofon dan speaker sungguhan.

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

## Menjalankan tes koneksi

Dua komputer di Wi-Fi/LAN yang sama, jalankan dari dalam `bridge_app` dengan venv aktif:

    python main.py --nama Dimas
    python main.py --nama Aurora

Keduanya saling menemukan, tersambung, bertukar satu pesan tes, lalu menampilkan "Koneksi berhasil." dan selesai. Ctrl+C untuk batal.
Uji di satu komputer: buka dua terminal dengan port berbeda (`--port 5060` dan `--port 5061`).

## Virtual environment (venv)

Wajib untuk semua anggota. Alasannya: pustaka suara cukup besar dan bisa bentrok dengan paket lain di komputer; di Linux dan macOS terbaru `pip install` ke Python sistem sering ditolak; dan semua orang jadi memakai versi pustaka yang sama dari `requirements.txt`. Folder `venv/` tidak dimasukkan ke Git (sudah ada di `.gitignore`). Pustaka baru: pasang di venv, tambahkan ke `requirements.txt`, kabari tim.

## Techstack per fitur

| Fitur | Teknologi | Catatan |
|---|---|---|
| Penemuan perangkat | Python stdlib: `socket` (UDP broadcast), `json`, `threading` | Tanpa install |
| Koneksi chat | Python stdlib: `socket` (TCP), `threading`, `queue`, `json` | Tanpa install |
| Format pesan | JSON satu baris per pesan | |
| TTS (teks ke suara) | `pyttsx3` | Offline, memakai suara bawaan OS |
| STT (suara ke teks) | `faster-whisper`, `sounddevice`, `numpy` | Offline; model diunduh sekali (internet) |
| Antarmuka Tunarungu | Belum ditentukan | Isi pemilik file |
| Antarmuka Tunanetra | Belum ditentukan, memakai modul suara | Isi pemilik file |
| Riwayat pesan | Belum ditentukan | Isi pemilik file |
| Pengujian | Belum ditentukan | Isi pemilik file |

Tiap file kode diawali dua baris komentar: `Modul:` (fungsi file) dan `Techstack:` (pustaka yang dipakai).

## Struktur dan fungsi tiap file

| File | Fungsi |
|---|---|
| `main.py` | Titik masuk program |
| `config.py` | Port dan pengaturan |
| `requirements.txt` | Daftar pustaka pihak ketiga |
| `koneksi/penemuan_perangkat.py` | Saling menemukan perangkat lewat UDP broadcast |
| `koneksi/sambungan_tcp.py` | Buka, terima, kirim, dan baca koneksi TCP |
| `koneksi/pesan_tes.py` | Satu pesan tes untuk memastikan koneksi hidup |
| `inti/alur_aplikasi.py` | Alur: mencari, terhubung, lanjut atau scan ulang, chat |
| `inti/antrean_kejadian.py` | Antrean kejadian antar bagian program |
| `inti/format_pesan.py` | Format pesan yang dikirim antar perangkat |
| `inti/kontrak_antarmuka.py` | Method yang wajib dimiliki tiap antarmuka |
| `inti/balas_pesan.py` | Logika membalas pesan tertentu |
| `inti/riwayat_pesan.py` | Simpan dan muat riwayat percakapan |
| `tunarungu/antarmuka_teks.py` | Tampilan dan masukan berbasis teks |
| `tunarungu/notifikasi_visual.py` | Penanda visual pesan baru dan status lawan |
| `tunarungu/tampilan_riwayat.py` | Tampilan riwayat mode tunarungu |
| `tunanetra/antarmuka_suara.py` | Masukan dan keluaran berbasis suara |
| `tunanetra/tombol_pintas.py` | Pemetaan tombol pintas |
| `tunanetra/konfirmasi_suara.py` | Konfirmasi sebelum pesan dikirim |
| `tunanetra/riwayat_suara.py` | Pembacaan riwayat lewat suara |
| `suara/speech_to_text.py` | Suara menjadi teks (STT) |
| `suara/text_to_speech.py` | Teks menjadi suara (TTS) |
| `util/alamat_ip.py` | Mencari IP komputer ini |
| `util/log_debug.py` | Log teknis untuk debugging |
| `uji/uji_koneksi.py` | Pengujian koneksi dua perangkat |
| `uji/uji_pesan.py` | Pengujian kirim dan terima pesan |

## Suara (TTS dan STT)

Belum disambungkan ke antarmuka tunanetra. Tes cepat:

    python suara/text_to_speech.py "Halo, ini tes"
    python suara/speech_to_text.py

- STT: saat pertama dipanggil, model Whisper "base" (sekitar 140 MB) diunduh, setelahnya offline. Ubah `MODEL` di `speech_to_text.py` ke "tiny" (cepat, kurang akurat) atau "small" (lebih akurat, lebih lambat). Merekam sampai hening 1,2 detik atau maksimal 15 detik.
- TTS: tanpa suara Indonesia di OS, kata dibaca dengan logat asing.
- Jika pustaka belum terpasang, `ucapkan()` hanya mencetak teks dan `dengarkan()` mengembalikan None dengan pesan jelas.

## Cara kerja koneksi (singkat)

1. Tiap komputer menyiarkan "saya BRIDGE" lewat UDP (port 5051) tiap detik.
2. Komputer lain yang mendengar mencatat IP pengirim.
3. Komputer ber-ID acak lebih kecil membuka koneksi TCP (port 5050), agar tidak terjadi dua koneksi sekaligus.
4. Setelah tersambung, masing-masing mengirim satu pesan tes berformat satu baris JSON.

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

- Tiap file diawali `# Modul:` dan `# Techstack:`; perbarui jika menambah pustaka.
- Komentar fungsi hanya satu baris singkat di atas fungsi. Catatan panjang ditulis di README ini.
- Satu file satu pemilik; ubah file orang lain hanya setelah disepakati.

## Catatan

- Pilihan Lanjutkan atau Scan ulang belum ada; tempatnya di `inti/alur_aplikasi.py`.
- Belum diuji di dua komputer sungguhan (baru dua proses di satu mesin), dan kode suara belum diuji dengan mikrofon dan speaker sungguhan.

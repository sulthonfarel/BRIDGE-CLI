# BRIDGE - Komunikasi Tunarungu dan Tunanetra

Aplikasi komunikasi dua arah antara pengguna tunarungu (teks dan visual) dan tunanetra (suara) lewat jaringan lokal (LAN), tanpa internet. Kerangka proyek: sistem koneksi sudah berisi kode, bagian lain diisi per kelompok.

## Persiapan (lakukan sekali sebelum menjalankan)

Butuh **Python 3.10 atau lebih baru** (`python --version`; di Windows kadang `py --version`).

1. Masuk ke folder proyek:

       cd BRIDGE-CLI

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

Cek hasilnya (TTS lalu STT):

    python -c "from suara import suara_tts; suara_tts.ucapkan('Halo, ini tes')"

Mengerjakan bagian jaringan saja? Langkah 4 sampai 6 boleh dilewati, karena `koneksi.py` hanya memakai pustaka bawaan Python.

## Menjalankan chat

Dua komputer di Wi-Fi/LAN yang sama, jalankan dari folder proyek dengan venv aktif:

    python main.py

Alurnya: masukkan nama > pilih peran (1 Tunanetra, 2 Tunarungu) > pilih perangkat yang ditemukan (`L` Hubungkan / `S` Scan ulang) > chat setelah kedua sisi terhubung.

- Tunanetra menjawab nama dengan suara; hasil STT dikonfirmasi (1 benar, 2 rekam ulang). Bila STT gagal, kembali ke pilihan ketik/bicara.

- Tunarungu: menu teks `[1] Kirim  [2] Riwayat  [3] Status  [4] Balas  [5] Keluar`.
- Tunanetra: menu suara `[1] Bicara  [2] Riwayat  [3] Status  [4] Keluar`; panah atas/bawah memilih pesan, Enter membalas pesan terpilih. Setelah merekam, hasil STT dibacakan ulang: 1 kirim (Enter juga mengirim), 2 putar ulang, 3 rekam ulang, 4 batal. Bila STT gagal, sistem menawarkan rekam ulang, bukan meminta mengetik.
- Pesan masuk langsung membarui layar chat tunanetra tanpa perlu membuka riwayat.
- Saat tunanetra sedang merekam suara, tunarungu menampilkan status "menunggu tunanetra yang sedang mengirim pesan" dan sementara tidak bisa mengirim atau membalas pesan.
- Riwayat percakapan disimpan ke `riwayat_pesan.jsonl` (satu baris JSON per pesan) dan tidak ikut Git.
- Uji di satu komputer: dua terminal; satu sisi memindai lebih dulu, sisi lain menyusul.

## Virtual environment (venv)

Wajib untuk semua anggota. Alasannya: pustaka suara cukup besar dan bisa bentrok dengan paket lain di komputer; di Linux dan macOS terbaru `pip install` ke Python sistem sering ditolak; dan semua orang jadi memakai versi pustaka yang sama dari `requirements.txt`. Folder `venv/` tidak dimasukkan ke Git (sudah ada di `.gitignore`). Pustaka baru: pasang di venv, tambahkan ke `requirements.txt`, kabari tim.

## Techstack per fitur

| Fitur | Teknologi | Catatan |
|---|---|---|
| Penemuan perangkat | Python stdlib: `socket` (UDP broadcast), `json`, `threading` | Tanpa install |
| Koneksi chat | Python stdlib: `socket` (TCP), `threading`, `json` | Tanpa install |
| Format pesan | JSON satu baris per pesan (`isi`, `waktu`, `balas`) | |
| TTS (teks ke suara) | `pyttsx3` | Offline, memakai suara bawaan OS |
| STT (suara ke teks) | `faster-whisper`, `sounddevice`, `numpy` | Whisper offline (model diunduh sekali) |
| Antarmuka Tunarungu | CLI teks (stdlib) | `tunarungu/antarmuka_teks.py` |
| Antarmuka Tunanetra | CLI + TTS/STT | `tunanetra/antarmuka_suara.py` |
| Riwayat pesan | stdlib `json` (file `.jsonl`) | `inti/riwayat_pesan.py` |
| Pengujian | Belum ada pengujian otomatis | Alat bantu manual: `cek_jaringan.py` |

Techstack per file ada di tabel "Struktur, fungsi, dan techstack tiap file" di bawah, dan juga di dua baris komentar awal tiap file (`Modul:` dan `Techstack:`).

## Struktur, fungsi, dan techstack tiap file

Struktur folder:

    BRIDGE-CLI/
    ├── main.py
    ├── config.py
    ├── koneksi.py
    ├── alamat_ip.py
    ├── cek_jaringan.py
    ├── requirements.txt
    ├── README.md
    ├── inti/
    │   ├── alur_percakapan.py
    │   ├── riwayat_pesan.py
    │   ├── status.py
    │   └── reply_tunarungu.py
    ├── tunarungu/
    │   └── antarmuka_teks.py
    ├── tunanetra/
    │   └── antarmuka_suara.py
    └── suara/
        ├── suara_tts.py
        └── suara_stt.py

Tiap folder berisi `__init__.py` agar dianggap paket Python. Jalankan program dari folder root (`python main.py`) supaya impor antar-folder berjalan; modul di dalam folder tidak dijalankan langsung.

Status: **Ditetapkan** = sudah dipakai di kode. **Usulan** = rencana awal, belum ada kode; pemilik file boleh mengubahnya, asal memperbarui tabel ini, baris `# Techstack:` di file, dan `requirements.txt` jika memakai pustaka pihak ketiga.

| File | Fungsi | Techstack | Status |
|---|---|---|---|
| `main.py` | Titik masuk: pilih peran, sambungkan, jalankan antarmuka | stdlib: threading | Ditetapkan |
| `config.py` | Port dan pengaturan | Konstanta | Ditetapkan |
| `requirements.txt` | Daftar pustaka pihak ketiga | — | Ditetapkan |
| `koneksi.py` | Penemuan perangkat (UDP) dan sambungan pesan (TCP) | stdlib: socket, json, threading | Ditetapkan |
| `inti/alur_percakapan.py` | Inti kirim, terima, dan simpan pesan | stdlib: time; `koneksi.py`, `inti/riwayat_pesan.py`, `suara/suara_tts.py` | Ditetapkan |
| `inti/riwayat_pesan.py` | Model pesan di memori + simpan/muat JSON Lines | stdlib: json, time, threading | Ditetapkan |
| `inti/status.py` | Format status koneksi/TTS/STT lewat callback | stdlib; `inti/riwayat_pesan.py` | Ditetapkan |
| `inti/reply_tunarungu.py` | Logika membalas pesan (konfirmasi kirim/ubah/batal) | stdlib; `inti/riwayat_pesan.py` | Ditetapkan |
| `tunarungu/antarmuka_teks.py` | Menu chat teks tunarungu | stdlib | Ditetapkan |
| `tunanetra/antarmuka_suara.py` | Menu chat suara tunanetra (TTS/STT, riwayat, balas) | stdlib: os, sys, time, msvcrt; `suara/suara_tts.py`, `suara/suara_stt.py` | Ditetapkan |
| `suara/suara_tts.py` | Teks menjadi suara (TTS) | pyttsx3 | Ditetapkan |
| `suara/suara_stt.py` | Suara menjadi teks (STT) | faster-whisper, sounddevice, numpy | Ditetapkan |
| `alamat_ip.py` | Mencari IP komputer ini | stdlib: socket | Ditetapkan |
| `cek_jaringan.py` | Alat uji broadcast UDP manual | stdlib: socket | Ditetapkan |

## Suara (TTS dan STT)

Sudah dipakai oleh antarmuka tunanetra. Tes cepat:

    python -c "from suara import suara_tts; suara_tts.ucapkan('Halo, ini tes')"
    python -c "from suara import suara_stt; print(suara_stt.dengarkan())"

- STT: saat pertama dipanggil, model Whisper `medium` (lihat `MODEL` di `suara/suara_stt.py`) diunduh, setelahnya offline. Ubah ke `tiny` (cepat, kurang akurat) atau `base` (lebih ringan). Merekam sampai hening 1,2 detik atau maksimal 15 detik.
- TTS: tanpa suara Indonesia di OS, kata dibaca dengan logat asing.
- Jika pustaka belum terpasang, `ucapkan()` hanya mencetak teks dan `dengarkan()` mengembalikan None dengan pesan jelas.

## Cara kerja koneksi (singkat)

1. Tiap komputer menyiarkan `BRIDGE|id|nama` lewat UDP (port 5051) tiap 0,5 detik.
2. Komputer ber-ID acak lebih kecil membuka koneksi TCP (port 5050), agar tidak terjadi dua koneksi sekaligus.
3. Setelah tersambung, chat dimulai; tiap pesan dikirim sebagai satu baris JSON (`isi`, `waktu`, `balas`).

Pencarian perangkat dibatasi 30 detik (`BATAS_WAKTU` di `koneksi.py`). Bila tidak ada perangkat ditemukan, program menampilkan pesan dan menunggu Enter untuk scan ulang. Socket chat dikembalikan ke mode blocking setelah tersambung, supaya percakapan tidak terputus saat lawan diam.

## Kalau tidak saling menemukan

- Windows Firewall: izinkan Python di jaringan privat (UDP 5051 dan TCP 5050).
- Wi-Fi kampus atau publik sering memblokir broadcast; coba hotspot HP.
- Cek IP dengan `ipconfig` (Windows) atau `hostname -I` (Linux).

## Aturan penulisan

- Tiap file diawali `# Modul:` dan `# Techstack:`. Ganti atau tambah pustaka = perbarui header file, tabel techstack di README ini, dan `requirements.txt`, lalu kabari tim.
- Komentar fungsi hanya satu baris singkat di atas fungsi. Catatan panjang ditulis di README ini.
- Satu file satu pemilik; ubah file orang lain hanya setelah disepakati.

## Catatan

- `main.py` hanya mengatur alur; logika pesan ada di `inti/alur_percakapan.py`, tampilan di `tunarungu/antarmuka_teks.py` dan `tunanetra/antarmuka_suara.py`.
- Riwayat lama berbasis txt (`riwayat.py`, `riwayat_chat.txt`) sudah dihapus; sekarang memakai `riwayat_pesan.jsonl`.
- Belum ada pengujian otomatis; `cek_jaringan.py` dipakai manual.
- Belum diuji di dua komputer sungguhan dan dengan mikrofon/speaker sungguhan.

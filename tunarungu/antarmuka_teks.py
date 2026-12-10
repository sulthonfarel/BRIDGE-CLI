# Modul: antarmuka tunarungu minimal: semua berbasis teks di terminal.
# Techstack: Python stdlib (sys, threading)

import sys
import threading


class AntarmukaTeks:
    # Mulai baca ketikan pengguna di thread latar dan kirim ke antrean sebagai ("in", teks).
    def mulai(self, antrean):
        def baca():
            for baris in sys.stdin:
                antrean.put(("in", baris.strip()))
            antrean.put(("in", "/keluar"))
        threading.Thread(target=baca, daemon=True).start()

    # Tampilkan bahwa sedang scan.
    def mencari(self):
        print("Memindai perangkat BRIDGE di jaringan ...")

    # Tampilkan perangkat yang terhubung dan pilihan Lanjutkan atau Scan ulang.
    def terhubung(self, nama, ip, peran_lawan):
        print(f"\nTerhubung dengan {nama} ({peran_lawan}, {ip})")
        print("[L] Lanjutkan    [S] Scan ulang    (ketik huruf lalu Enter)")

    # Tampilkan bahwa chat dimulai.
    def chat_dimulai(self, nama):
        print(f"\n=== Chat dengan {nama}. Ketik pesan lalu Enter, /keluar untuk berhenti ===")

    # Tampilkan pesan dari lawan.
    def pesan_masuk(self, nama, pesan):
        print(f"{nama} [{pesan['time']}]: {pesan['text']}")

    # Dipanggil setelah pesan kita terkirim.
    def pesan_keluar(self, pesan):
        pass

    # Tampilkan pemberitahuan biasa.
    def info(self, teks):
        print(teks)

    # Tampilkan pemberitahuan kesalahan.
    def error(self, teks):
        print("[!]", teks)

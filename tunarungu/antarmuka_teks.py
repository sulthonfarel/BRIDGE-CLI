# Modul: antarmuka tunarungu berbasis teks di terminal (tanpa library eksternal).
# Techstack: Python stdlib (sys, threading)

import sys
import threading


class AntarmukaTeks:
    # Mulai baca ketikan pengguna di thread latar dan kirim ke antrean sebagai ("in", teks).
    # Referensi materi: fungsi/method (def), perulangan for, tipe data tuple & string.
    def mulai(self, antrean):
        def baca():
            for baris in sys.stdin:
                teks_bersih = baris.strip()
                antrean.put(("in", teks_bersih))
            antrean.put(("in", "/keluar"))

        threading.Thread(target=baca, daemon=True).start()

    # Tampilkan bahwa sedang memindai perangkat.
    # Referensi materi: fungsi print() dan tipe data string.
    def mencari(self):
        print("\nMemindai perangkat BRIDGE di jaringan...")

    # Tampilkan perangkat yang ditemukan dan pilihan Lanjutkan atau Scan ulang.
    # Referensi materi: fungsi print(), f-string, parameter fungsi.
    def terhubung(self, nama, ip, peran_lawan):
        print(f"\nDitemukan: {nama} ({peran_lawan}, {ip}).")
        print("Ketik [L] Hubungkan / [S] Scan ulang: ")

    # Tampilkan info awal ruang chat tanpa memunculkan riwayat atau status otomatis.
    # Referensi materi: fungsi print(), f-string.
    def chat_dimulai(self, nama):
        print(f"\nTerhubung dengan {nama}! Ketik /riwayat, /balas, /status, atau /keluar")

    # Tampilkan pesan masuk dalam satu baris yang ringkas.
    # Referensi materi: tipe data dictionary (.get()), kondisional if-else, f-string.
    def pesan_masuk(self, nama, pesan):
        no_pesan = pesan.get("id")
        waktu = pesan.get("time", "-")
        isi = pesan.get("text", "")
        balas_ke = pesan.get("reply_to")

        label_no = f"#{no_pesan} " if no_pesan is not None else ""
        info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""
        print(f"{label_no}[{waktu}] {nama}{info_balas}: {isi}")

    # Tampilkan pesan keluar dalam satu baris yang ringkas.
    # Referensi materi: tipe data dictionary (.get()), kondisional if, f-string.
    def pesan_keluar(self, pesan):
        if type(pesan) is dict:
            no_pesan = pesan.get("id")
            waktu = pesan.get("time", "-")
            isi = pesan.get("text", "")
            balas_ke = pesan.get("reply_to")

            label_no = f"#{no_pesan} " if no_pesan is not None else ""
            info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""
            print(f"{label_no}[{waktu}] Anda{info_balas}: {isi}")

    # Tampilkan informasi biasa.
    # Referensi materi: fungsi print() dan parameter.
    def info(self, teks):
        print(teks)

    # Tampilkan informasi kesalahan.
    # Referensi materi: fungsi print() dengan argumen terpisah koma.
    def error(self, teks):
        print("[!]", teks)
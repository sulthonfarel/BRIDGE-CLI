# Modul: antarmuka tunarungu berbasis teks di terminal (Python stdlib saja).
# Techstack: Python stdlib (os, sys, threading)

import os
import sys
import threading


# Bersihkan layar terminal agar tampilan terasa berpindah halaman.
# Referensi materi: fungsi/prosedur (def), kondisional if-else.
def bersihkan_layar():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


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

    # Tampilkan bahwa sedang mencari perangkat.
    def mencari(self):
        print("")
        print("  Mencari perangkat BRIDGE di jaringan...")

    # Tampilkan perangkat yang ditemukan dan pilihan Hubungkan atau Scan ulang.
    def terhubung(self, nama, ip, peran_lawan):
        print("")
        print("  +------------------------------------------------+")
        print("  | Status     : Perangkat terhubung               |")
        print(f"  | Perangkat  : {nama:<33} |")
        print(f"  | Peran / IP : {peran_lawan} ({ip})" + " " * max(1, 21 - len(peran_lawan) - len(ip)) + "|")
        print("  +------------------------------------------------+")
        print("  Ketik [L] Hubungkan  atau  [S] Scan ulang: ")

    # Tampilkan header ruang chat utama di layar bersih.
    def chat_dimulai(self, nama):
        bersihkan_layar()
        print("  ================================================")
        print(f"   BRIDGE-CLI  |  Chat dengan {nama} (Terhubung)")
        print("  ================================================")
        print("   Perintah: /riwayat  |  /balas <no> <teks>  |  /status  |  /keluar")
        print("   Ketik pesan biasa lalu Enter untuk mengirim.")
        print("  ------------------------------------------------")

    # Gambar ulang layar chat utama beserta daftar pesan setelah kembali dari /riwayat atau /status.
    # Referensi materi: perulangan for dengan range() & len(), kondisional if-else.
    # Gambar ulang layar chat utama setelah kembali dari /riwayat atau /status.
    def gambar_ulang_chat(self, nama, daftar_pesan):
        self.chat_dimulai(nama)
        for i in range(len(daftar_pesan)):
            item = daftar_pesan[i]
            no_pesan = i + 1
            waktu = item.get("time", "-")
            isi = item.get("text", "")
            balas_ke = item.get("reply_to")
            info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""

            print("")
            if item.get("direction") == "keluar":
                print(f"  -> #{no_pesan} [{waktu}] Anda{info_balas}")
                print(f"     {isi}")
            else:
                pengirim = item.get("sender", nama)
                print(f"  <- #{no_pesan} [{waktu}] {pengirim}{info_balas}")
                print(f"     {isi}")

    # Tampilkan pesan masuk dari lawan bicara.
    def pesan_masuk(self, nama, pesan):
        no_pesan = pesan.get("id")
        waktu = pesan.get("time", "-")
        isi = pesan.get("text", "")
        balas_ke = pesan.get("reply_to")

        label_no = f"#{no_pesan} " if no_pesan is not None else ""
        print("")
        print(f"  <- {label_no}[{waktu}] {nama}")
        if balas_ke is not None:
            print(f"     `-- Membalas pesan #{balas_ke}")
        print(f"     {isi}")

    # Tampilkan pesan keluar dari kita.
    # Konfirmasi singkat saat pesan keluar terkirim agar tidak terasa mengulang ketikan user.
    def pesan_keluar(self, pesan):
        if type(pesan) is dict:
            no_pesan = pesan.get("id")
            waktu = pesan.get("time", "-")
            balas_ke = pesan.get("reply_to")

            label_no = f"#{no_pesan}" if no_pesan is not None else "Pesan"
            info_balas = f" -> balas #{balas_ke}" if balas_ke is not None else ""
            print(f"   [Terkirim {label_no}{info_balas} | {waktu}]")

    def info(self, teks):
        print(f"  [i] {teks}")

    def error(self, teks):
        print("  [!]", teks)
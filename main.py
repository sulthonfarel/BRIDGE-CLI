import threading
import time

import config
import koneksi
import riwayat
import suara_stt
import suara_tts

daftar_pesan = []


def bilang(peran, teks):
    print(teks)
    if peran == "tunanetra":
        suara_tts.ucapkan(teks)


def terima_pesan(file_koneksi, peran, nama_lawan):
    while True:
        paket = koneksi.baca_paket(file_koneksi)
        if not paket:
            bilang(peran, "\n[!] Lawan bicara keluar.")
            break

        no = len(daftar_pesan) + 1
        isi, waktu, balas = paket["isi"], paket["waktu"], paket.get("balas", "")
        daftar_pesan.append(isi)
        riwayat.simpan(waktu, nama_lawan, isi, balas)

        info_balas = f" (Balas: '{balas}')" if balas else ""
        print(f"\n#{no} [{waktu}] {nama_lawan}{info_balas}: {isi}")
        if peran == "tunanetra":
            suara_tts.ucapkan(f"Pesan nomor {no} dari {nama_lawan}: {isi}")


def kirim_pesan(sambungan, peran, nama_saya, isi, balas=""):
    no = len(daftar_pesan) + 1
    waktu = time.strftime("%H:%M")
    daftar_pesan.append(isi)
    riwayat.simpan(waktu, nama_saya, isi, balas)

    koneksi.kirim_paket(sambungan, {"isi": isi, "waktu": waktu, "balas": balas})
    print(f"#{no} [{waktu}] Anda: {isi}")
    if peran == "tunanetra":
        suara_tts.ucapkan("Terkirim.")


def main():
    nama = input("Nama Anda: ").strip() or "Pengguna"

    # 1. Pilih Peran
    suara_tts.ucapkan("Ketik 1 untuk tunanetra, 2 untuk tunarungu.")
    peran = "tunanetra" if input("[1] Tunanetra  [2] Tunarungu : ") == "1" else "tunarungu"

    # 2. Otomatis Scan & Sambungkan
    if peran == "tunanetra":
        suara_tts.ucapkan("Memindai perangkat di sekitar.")
    sambungan, nama_lawan = koneksi.cari_dan_sambung(nama, peran)

    # 3. Mulai Terima Pesan di Latar Belakang
    file_koneksi = sambungan.makefile("r", encoding=config.ENC)
    bilang(peran, f"\nTerhubung dengan {nama_lawan}! Ketik /riwayat, /balas, /status, atau /keluar\n")
    threading.Thread(target=terima_pesan, args=(file_koneksi, peran, nama_lawan), daemon=True).start()

    # 4. Loop Kirim Pesan
    while True:
        teks = input("Tekan Enter untuk bicara (atau perintah): " if peran == "tunanetra" else "> ").strip()

        if teks == "/keluar":
            break
        elif teks == "/riwayat":
            print("\n--- RIWAYAT ---\n" + (riwayat.baca_semua() or "Masih kosong."))
        elif teks == "/status":
            bilang(peran, f"TTS: {suara_tts.cek_status()} | STT: {suara_stt.cek_status()}")
        elif teks.startswith("/balas "):
            bagian = teks.split(" ", 2)
            if len(bagian) == 3 and bagian[1].isdigit() and 1 <= int(bagian[1]) <= len(daftar_pesan):
                kirim_pesan(sambungan, peran, nama, bagian[2], daftar_pesan[int(bagian[1]) - 1])
            else:
                bilang(peran, "Format salah. Contoh: /balas 1 oke siap")
        elif peran == "tunanetra" and teks == "":
            suara_tts.ucapkan("Silakan bicara.")
            hasil = suara_stt.dengarkan()
            if hasil:
                suara_tts.ucapkan(f"Pesan: {hasil}. Enter untuk kirim, U untuk ulang.")
                if input(f"Kirim '{hasil}'? [Enter=Ya / U=Batal]: ").lower() == "":
                    kirim_pesan(sambungan, peran, nama, hasil)
        elif teks:
            kirim_pesan(sambungan, peran, nama, teks)

    sambungan.close()
    print("BRIDGE ditutup.")


main()
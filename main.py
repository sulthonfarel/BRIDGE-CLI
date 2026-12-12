"""BRIDGE — program utama. Jalankan dengan: python main.py"""

import threading
import config, koneksi, riwayat, suara_tts, suara_stt
import alur_percakapan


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
    alur_percakapan.jalankan_suara(peran, f"\nTerhubung dengan {nama_lawan}! Ketik /riwayat, /balas, /status, atau /keluar\n")
    threading.Thread(target=alur_percakapan.terima_pesan, args=(file_koneksi, peran, nama_lawan), daemon=True).start()

    # 4. Loop Kirim Pesan
    while True:
        teks = input("Tekan Enter untuk bicara (atau perintah): " if peran == "tunanetra" else "> ").strip()

        if teks == "/keluar":
            break
        elif teks == "/riwayat":
            print("\n--- RIWAYAT ---\n" + (riwayat.baca_semua() or "Masih kosong."))
        elif teks == "/status":
            alur_percakapan.jalankan_suara(peran, f"TTS: {suara_tts.cek_status()} | STT: {suara_stt.cek_status()}")
        elif teks.startswith("/balas "):
            bagian = teks.split(" ", 2)
            if len(bagian) == 3 and bagian[1].isdigit() and 1 <= int(bagian[1]) <= len(alur_percakapan.daftar_pesan):
                alur_percakapan.kirim_pesan(sambungan, peran, nama, bagian[2], alur_percakapan.daftar_pesan[int(bagian[1]) - 1])
            else:
                alur_percakapan.jalankan_suara(peran, "Format salah. Contoh: /balas 1 oke siap")
        elif peran == "tunanetra" and teks == "":
            suara_tts.ucapkan("Silakan bicara.")
            hasil = suara_stt.dengarkan()
            if hasil:
                suara_tts.ucapkan(f"Pesan: {hasil}. Enter untuk kirim, U untuk ulang.")
                if input(f"Kirim '{hasil}'? [Enter=Ya / U=Batal]: ").lower() == "":
                    alur_percakapan.kirim_pesan(sambungan, peran, nama, hasil)
        elif teks:
            alur_percakapan.kirim_pesan(sambungan, peran, nama, teks)

    sambungan.close()
    print("BRIDGE ditutup.")


if __name__ == "__main__":
    main()

"""BRIDGE - program utama. Materi: Pertemuan 2-4, 6, 7, 9, dan 14."""

import threading

import alur_percakapan
import antarmuka_teks
import config
import koneksi
import suara_stt
import suara_tts
from fitur_tunanetra import antarmuka_suara

daftar_pesan = []


# Tampilkan pesan masuk sesuai antarmuka pengguna.
def tampilkan_pesan_masuk(peran, item, nomor):
    if peran == "tunanetra":
        antarmuka_suara.terima_pesan(item["pengirim"], item["teks"],
                                     item.get("balas", ""), 0, False)
    else:
        antarmuka_teks.tampilkan_pesan(item, nomor)


# Jalankan program utama.
def main():
    nama = input("Nama Anda: ").strip() or "Pengguna"

    suara_tts.ucapkan("Ketik 1 untuk tunanetra, 2 untuk tunarungu.")
    pilihan = input("[1] Tunanetra  [2] Tunarungu : ").strip()
    if pilihan == "1":
        peran = "tunanetra"
    else:
        peran = "tunarungu"

    if peran == "tunanetra":
        suara_tts.ucapkan("Memindai perangkat di sekitar.")
    sambungan, nama_lawan = koneksi.cari_dan_sambung(nama, peran)

    file_koneksi = sambungan.makefile("r", encoding=config.ENC)

    # Fungsi kirim yang dipakai kedua antarmuka.
    def kirim(teks, balas=""):
        return alur_percakapan.kirim_pesan(sambungan, peran, nama, teks, balas)

    # Fungsi tampil yang dipanggil thread penerima.
    def tampilkan(item, nomor):
        tampilkan_pesan_masuk(peran, item, nomor)

    # Status koneksi untuk menu status.
    def cek_koneksi():
        return "Terhubung dengan " + nama_lawan

    threading.Thread(
        target=alur_percakapan.terima_pesan,
        args=(file_koneksi, peran, nama_lawan, daftar_pesan, tampilkan),
        daemon=True,
    ).start()
    alur_percakapan.mulai()

    alur_percakapan.bilang(peran, "Terhubung dengan " + nama_lawan + "!")

    if peran == "tunanetra":
        antarmuka_suara.atur_koneksi(nama, nama_lawan, "jaringan lokal", daftar_pesan)
        antarmuka_suara.fungsi_kirim = kirim
        antarmuka_suara.jalankan()
    else:
        antarmuka_teks.jalankan_menu(
            daftar_pesan,
            fungsi_kirim=kirim,
            fungsi_cek_koneksi=cek_koneksi,
            fungsi_cek_tts=suara_tts.cek_status,
            fungsi_cek_stt=suara_stt.cek_status,
        )

    alur_percakapan.hentikan()
    sambungan.close()
    print("BRIDGE ditutup.")


if __name__ == "__main__":
    main()

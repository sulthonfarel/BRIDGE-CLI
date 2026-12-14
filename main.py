"""BRIDGE - program utama. Materi: Pertemuan 2-4, 6, 7, 9, dan 14."""

import socket
import threading

from inti import alur_percakapan
from tunarungu import antarmuka_teks
import config
import koneksi
from suara import suara_stt, suara_tts
from tunanetra import antarmuka_suara

daftar_pesan = []


# Tampilkan pesan masuk sesuai antarmuka pengguna.
def tampilkan_pesan_masuk(peran, item, nomor):
    if peran == "tunanetra":
        antarmuka_suara.terima_pesan(item["pengirim"], item["teks"],
                                     item.get("balas", ""), 0, False)
    else:
        antarmuka_teks.tampilkan_pesan(item, nomor)


# Tanyakan peran pengguna.
def pilih_peran():

    suara_tts.ucapkan(
        "Ketik 1 untuk tunanetra, 2 untuk tunarungu."
    )

    while True:
        pilihan = input(
            "[1] Tunanetra  [2] Tunarungu : "
        ).strip()

        if pilihan == "1":
            return "tunanetra"

        elif pilihan == "2":
            return "tunarungu"

        else:
            print("Pilihan tidak tersedia.")
            suara_tts.ucapkan("Pilihan tidak tersedia.")


# Konfirmasi nama hasil rekaman dan beri kesempatan merekam ulang.
def konfirmasi_nama(nama):
    while True:
        print("Nama Anda:", nama)
        suara_tts.ucapkan("Nama Anda " + nama + ". Ketik 1 jika benar, 2 untuk rekam ulang.")
        pilihan = input("[1] Benar  [2] Rekam ulang : ").strip()

        if pilihan == "1":
            return nama

        elif pilihan == "2":
            suara_tts.ucapkan_tunggu("Silakan sebutkan nama Anda.")
            hasil = suara_stt.dengarkan()

            if hasil:
                nama = hasil.strip()

            else:
                print("Nama tidak berhasil dikenali.")
                suara_tts.ucapkan("Nama tidak berhasil dikenali. Silakan rekam ulang.")

        else:
            print("Pilihan tidak tersedia.")
            suara_tts.ucapkan("Pilihan tidak tersedia.")


# Tanyakan nama; tunanetra boleh menjawab dengan suara.
def tanya_nama():

    print("=== Pilih Cara Memasukan Nama ===")

    suara_tts.ucapkan(
        "Pilih cara memasukkan nama. "
        "Tekan 1 untuk ketik. "
        "Tekan 2 untuk bicara."
    )

    while True:
        pilihan = input("[1] Ketik  [2] Bicara : ").strip()

        if pilihan == "1":
            nama = input("Nama Anda: ").strip()

            if nama:
                return nama

            print("Nama tidak boleh kosong.")

        elif pilihan == "2":
            suara_tts.ucapkan_tunggu("Silakan sebutkan nama Anda.")

            nama = suara_stt.dengarkan()

            if nama:
                return konfirmasi_nama(nama.strip())

            print("Nama tidak berhasil dikenali.")
            suara_tts.ucapkan("Nama tidak berhasil dikenali.")

        else:
            print("Pilihan tidak tersedia.")
            suara_tts.ucapkan("Pilihan tidak tersedia.")


# Satu sesi chat: sambungkan, ngobrol, lalu tutup.
def sesi_chat(nama, peran):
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

    def cari_scan():
        return "Perangkat tersambung: " + nama_lawan

    # Kirim status aktivitas ke lawan bicara.
    def kirim_status(status):
        return alur_percakapan.kirim_status(sambungan, status)

    # Terima status aktivitas dari lawan bicara.
    def ubah_status(status):
        antarmuka_teks.atur_status_tunanetra(status)

    penerima = threading.Thread(
        target=alur_percakapan.terima_pesan,
        args=(file_koneksi, peran, nama_lawan, daftar_pesan, tampilkan, ubah_status),
        daemon=True,
    )
    penerima.start()
    alur_percakapan.mulai()

    alur_percakapan.bilang(peran, "Terhubung dengan " + nama_lawan + "!")

    if peran == "tunanetra":
        antarmuka_suara.atur_koneksi(nama, nama_lawan, "jaringan lokal", daftar_pesan)
        antarmuka_suara.fungsi_kirim = kirim
        antarmuka_suara.fungsi_status = kirim_status
        antarmuka_suara.jalankan()
    else:
        antarmuka_teks.atur_koneksi(nama, nama_lawan, "jaringan lokal", daftar_pesan)
        antarmuka_teks.jalankan_menu(
            daftar_pesan,
            fungsi_kirim=kirim,
            fungsi_cek_koneksi=cek_koneksi,
            fungsi_cek_tts=suara_tts.cek_status,
            fungsi_cek_stt=suara_stt.cek_status,
            fungsi_scan=cari_scan,
        )

    # Tutup koneksi lama sebelum keluar atau scan ulang.
    alur_percakapan.hentikan()
    try:
        sambungan.shutdown(socket.SHUT_RDWR)   # bangunkan thread penerima
    except OSError:
        pass                                   # sudah terputus, abaikan
    penerima.join(timeout=2)                   # tunggu thread lama selesai
    file_koneksi.close()
    sambungan.close()

    # Reset status "menunggu" supaya tidak terbawa ke sesi baru.
    antarmuka_teks.MENUNGGU_TUNANETRA = False

    # True artinya user minta cari perangkat lagi.
    if peran == "tunanetra":
        return antarmuka_suara.minta_scan
    return antarmuka_teks.minta_scan


# Jalankan program utama.
def main():
    nama = tanya_nama()
    peran = pilih_peran()

    while sesi_chat(nama, peran):   # ulang selama user minta scan
        antarmuka_suara.bersihkan()
        print("Mencari perangkat. Mohon tunggu.")

    print("BRIDGE ditutup.")


# Tutup percakapan dengan rapi saat pengguna menekan Ctrl+C.
def keluar_dengan_rapi():
    alur_percakapan.hentikan()
    print("")
    print("BRIDGE ditutup.")


# Jalankan program utama; Ctrl+C dianggap sebagai perintah keluar.
def jalankan_main():
    try:
        main()
    except KeyboardInterrupt:
        keluar_dengan_rapi()


if __name__ == "__main__":
    jalankan_main()
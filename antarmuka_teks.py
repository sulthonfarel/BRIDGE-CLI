# Modul: tampilan teks untuk pengguna tunarungu.
# Techstack: Python stdlib (input, print)

# Minta pengguna mengetik pesan atau perintah.
def input_teks():
    return input("> ").strip()


# Tampilkan pesan yang diterima dari lawan bicara.
def tampilkan_pesan_masuk(nomor, waktu, nama, isi, balasan=""):
    if balasan:
        print("\n#{} [{}] {} (Membalas: '{}'): {}".format(nomor, waktu, nama, balasan, isi))
    else:
        print("\n#{} [{}] {}: {}".format(nomor, waktu, nama, isi))


# Tampilkan pesan yang dikirim oleh pengguna.
def tampilkan_pesan_keluar(nomor, waktu, isi, balasan=""):
    if balasan:
        print("\n#{} [{}] Anda (Membalas: '{}'): {}".format(nomor, waktu, balasan, isi))
    else:
        print("\n#{} [{}] Anda: {}".format(nomor, waktu, isi))


# Tampilkan bahwa pengguna sudah terhubung.
def tampilkan_terhubung(nama):
    print("\nTerhubung dengan {}!".format(nama))
    print("Perintah: /riwayat, /balas, /status, /keluar")


# Tampilkan isi riwayat percakapan.
def tampilkan_riwayat(isi):
    print("\n--- RIWAYAT ---")
    if isi:
        print(isi)
    else:
        print("Masih kosong.")


# Tampilkan status koneksi dan kesiapan suara.
def tampilkan_status(koneksi, tts, stt):
    print("Koneksi: {} | TTS: {} | STT: {}".format(koneksi, tts, stt))


# Tampilkan informasi biasa.
def tampilkan_info(teks):
    print(teks)


# Tampilkan informasi kesalahan.
def tampilkan_error(teks):
    print("[!] {}".format(teks))

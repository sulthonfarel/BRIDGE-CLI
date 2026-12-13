
# Modul: antarmuka pengguna tunanetra

import suara_stt
import suara_tts
import koneksi
import riwayat


# ==================================================
# VARIABEL
# ==================================================

# Identitas pengguna sementara
nama_saya = "Dimas"
nama_lawan = "Aditia"

# Menyimpan pesan yang sedang dibalas
pesan_dibalas = None

# Menyimpan koneksi perangkat
sock = None


# ==================================================
# FUNGSI DASAR
# ==================================================

# Membacakan teks menggunakan TTS
def bicara(teks):
    if teks:
        suara_tts.ucapkan(teks)


# Merekam suara dan mengubahnya menjadi teks
def dengar():
    hasil = suara_stt.dengarkan()
    return (hasil or "").strip()


# Membacakan seluruh pilihan menu
def bacakan_menu(judul, daftar_opsi):
    teks = judul + ". "

    for nomor, nama_opsi in daftar_opsi:
        teks += f"Tekan {nomor} untuk {nama_opsi}. "

    bicara(teks)


# ==================================================
# FUNGSI PENYIMPANAN PESAN
# ==================================================

# Menyimpan pesan ke riwayat untuk pengujian
def fungsi_kirim(teks, pesan_balasan=None):
    from datetime import datetime

    waktu_sekarang = datetime.now()

    pesan = {
        "id": int(waktu_sekarang.timestamp() * 1000),
        "teks": teks,
        "waktu": waktu_sekarang.strftime("%H:%M:%S")
    }

    # Jika pesan merupakan balasan
    if pesan_balasan:
        pesan["jenis_pesan"] = "balasan"
        pesan["id_balasan"] = pesan_balasan.get("id")
        pesan["balas_ke"] = pesan_balasan.get("nama", "Tidak diketahui")
        pesan["teks_balasan"] = pesan_balasan.get(
            "teks",
            pesan_balasan.get("isi", "")
        )

    try:
        riwayat.simpan(
            pesan,
            "keluar",
            nama_saya
        )

        print("\n[UNIT TEST] Pesan berhasil disimpan.")
        return True

    except (OSError, ValueError) as e:
        print("Gagal menyimpan pesan:", e)
        return False


# Mengambil riwayat pesan
def fungsi_riwayat(batas=10):
    return riwayat.muat(batas)


# ==================================================
# FUNGSI FORMAT TAMPILAN PESAN
# ==================================================

# Menampilkan pesan biasa atau pesan balasan
def tampilkan_format_pesan(nomor, pesan):

    teks = pesan.get("teks", pesan.get("isi", ""))
    teks_asli = pesan.get("teks_balasan", "")

    # Jika pesan merupakan balasan
    if (
        pesan.get("jenis_pesan") == "balasan"
        or teks_asli
    ):
        print(
            f"{nomor}. Pesan yang ingin dibalas : {teks_asli}"
        )

        print(f"   Balasan saya : {teks}")

    # Jika pesan biasa
    else:
        print(f"{nomor}. {teks}")


# ==================================================
# FITUR BICARA
# ==================================================

# Meminta pengguna membuat pesan
def buat_pesan():
    global pesan_dibalas

    while True:

        # Jika sedang membalas pesan
        if pesan_dibalas:
            print("\n================================")
            print("          BALAS PESAN")
            print("================================")

            nama = pesan_dibalas.get(
                "nama",
                "Tidak diketahui"
            )

            teks_asli = pesan_dibalas.get(
                "teks",
                pesan_dibalas.get("isi", "")
            )

            print(f"\nPesan yang ingin dibalas : {teks_asli}")

            bicara(
                "Membalas pesan dari " + nama +
                ". Isi pesan: " + teks_asli
            )

        else:
            print("\n================================")
            print("          PESAN BARU")
            print("================================")

        print("\nSilakan bicara...")
        bicara("Silakan bicara.")

        teks = dengar()

        if not teks:
            print("Tidak ada suara yang terdeteksi.")
            bicara("Tidak ada suara yang terdeteksi.")
            continue

        # Meminta konfirmasi hasil rekaman
        hasil = konfirmasi_pesan(teks)

        # Jika memilih rekam ulang
        if hasil == "ulang":
            continue

        return


# Menampilkan hasil rekaman dan meminta konfirmasi
def konfirmasi_pesan(teks):
    global pesan_dibalas

    if pesan_dibalas:

        teks_asli = pesan_dibalas.get(
            "teks",
            pesan_dibalas.get("isi", "")
        )

        print("\n================================")
        print("          BALAS PESAN")
        print("================================")

        print(f"\nPesan yang ingin dibalas : {teks_asli}")
        print(f"Balasan saya : {teks}")

    else:
        print("\nPesan saya:")
        print(teks)

    bicara("Pesan Anda adalah: " + teks)

    while True:

        print("\n1. Kirim pesan")
        print("2. Rekam ulang")
        print("3. Batalkan")

        daftar_opsi = [
            ("1", "Kirim Pesan"),
            ("2", "Rekam Ulang"),
            ("3", "Batalkan")
        ]

        bacakan_menu("Konfirmasi pesan", daftar_opsi)

        pilihan = input("Pilih: ").strip()

        if pilihan == "1":

            kirim_pesan(teks)
            return

        elif pilihan == "2":

            bicara("Silakan rekam ulang pesan.")
            return "ulang"

        elif pilihan == "3":

            bicara("Pesan dibatalkan.")
            pesan_dibalas = None
            return

        else:
            bicara("Pilihan tidak tersedia. Silakan pilih kembali.")


# Menyimpan pesan yang akan dikirim
def kirim_pesan(teks):
    global pesan_dibalas

    if fungsi_kirim(teks, pesan_dibalas):
        bicara("Pesan berhasil disimpan.")
        pesan_dibalas = None

    else:
        bicara("Pesan gagal disimpan.")


# ==================================================
# FITUR RIWAYAT PESAN
# ==================================================

# Menampilkan riwayat pesan
def buka_riwayat():
    data = fungsi_riwayat(10)

    if not data:
        print("\nRiwayat pesan masih kosong.")
        bicara("Riwayat pesan masih kosong.")
        return

    print("\n================================")
    print("          RIWAYAT PESAN")
    print("================================")

    # Menampilkan seluruh pesan
    for nomor, pesan in enumerate(data, start=1):
        tampilkan_format_pesan(nomor, pesan)

    bicara(
        "Terdapat " + str(len(data)) +
        " pesan dalam riwayat."
    )

    while True:

        bicara(
            "Masukkan nomor pesan yang ingin didengar "
            "atau nol untuk kembali."
        )

        pilihan = input(
            "\nMasukkan nomor pesan yang ingin didengar "
            "atau 0 untuk kembali: "
        ).strip()

        if not pilihan.isdigit():
            bicara("Pilihan tidak valid.")
            continue

        nomor = int(pilihan)

        if nomor == 0:
            return

        if 1 <= nomor <= len(data):

            pesan = data[nomor - 1]

            nama = pesan.get("nama", "Tidak diketahui")
            teks = pesan.get("teks", pesan.get("isi", ""))

            # Membacakan pesan yang dipilih
            if (
                pesan.get("jenis_pesan") == "balasan"
                or pesan.get("teks_balasan")
            ):

                bicara(
                    "Pesan yang ingin dibalas: " +
                    pesan.get("teks_balasan", "")
                )

                bicara("Balasan saya: " + teks)

            else:
                bicara(nama + " berkata: " + teks)

            menu_pesan(pesan)

            return

        else:
            bicara("Nomor pesan tidak ditemukan.")


# ==================================================
# MENU TINDAKAN PESAN
# ==================================================

def menu_pesan(pesan):
    global pesan_dibalas

    while True:

        print("\n1. Balas pesan")
        print("2. Kembali")

        daftar_opsi = [
            ("1", "Balas Pesan"),
            ("2", "Kembali")
        ]

        bacakan_menu("Menu tindakan pesan", daftar_opsi)

        pilihan = input("Pilih: ").strip()

        if pilihan == "1":

            pesan_dibalas = pesan
            buat_pesan()
            return

        elif pilihan == "2":

            return

        else:
            bicara("Pilihan tidak tersedia. Silakan pilih kembali.")


# ==================================================
# FITUR PENERIMAAN PESAN
# ==================================================

# Menerima dan menyimpan pesan masuk
def terima_pesan(pengirim, teks, waktu=""):

    pesan = {
        "teks": teks,
        "waktu": waktu
    }

    try:
        riwayat.simpan(
            pesan,
            "masuk",
            pengirim
        )

        print(f"\nPesan baru dari {pengirim}: {teks}")

        bicara(
            "Pesan baru dari " + pengirim + ": " + teks
        )

    except (OSError, ValueError) as e:
        print("Gagal menyimpan pesan masuk:", e)


# ==================================================
# TAMPILAN PESAN TERBARU
# ==================================================

# Menampilkan pesan terbaru pada tampilan awal
def tampilkan_pesan_awal():

    data = fungsi_riwayat(5)

    print("\n================================")
    print("          PESAN TERBARU")
    print("================================")

    if not data:
        print("Belum ada pesan.")
        bicara("Belum ada pesan.")
        return

    # Menampilkan pesan terbaru terlebih dahulu
    for nomor, pesan in enumerate(reversed(data), start=1):
        tampilkan_format_pesan(nomor, pesan)


# ==================================================
# MENU STATUS
# ==================================================

# Memeriksa status koneksi perangkat
def cek_sinyal():

    print("\n=== CEK SINYAL ===")

    if sock is None:
        print("Belum ada perangkat yang terhubung.")
        bicara("Belum ada perangkat yang terhubung.")
        return

    if koneksi.cek_koneksi(sock):
        print("Perangkat masih aktif.")
        bicara("Perangkat masih aktif.")

    else:
        print("Koneksi perangkat terputus.")
        bicara("Koneksi perangkat terputus.")


# Menguji perangkat pengenalan suara
def tes_suara():

    print("\n=== TES SUARA ===")

    if not suara_stt.cek_status():
        print("Komponen pengenalan suara belum siap.")
        bicara("Komponen pengenalan suara belum siap.")
        return

    print("Silakan bicara...")
    bicara("Silakan bicara.")

    hasil = suara_stt.dengarkan()

    if hasil:
        print("Suara berhasil dikenali:", hasil)
        bicara("Suara berhasil dikenali.")

    else:
        print("Suara tidak berhasil dikenali.")
        bicara("Suara tidak berhasil dikenali.")


# Menampilkan menu status
def menu_status():

    while True:

        print("\n================================")
        print("             STATUS")
        print("================================")

        print("1. Cek Sinyal")
        print("2. Tes Suara")
        print("3. Cari Perangkat")
        print("4. Kembali")

        daftar_opsi = [
            ("1", "Cek Sinyal"),
            ("2", "Tes Suara"),
            ("3", "Cari Perangkat"),
            ("4", "Kembali")
        ]

        bacakan_menu("Menu Status", daftar_opsi)

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":

            cek_sinyal()

        elif pilihan == "2":

            tes_suara()

        elif pilihan == "3":

            print(
                "\nPencarian perangkat akan ditangani oleh main.py."
            )

            bicara("Pencarian perangkat belum tersedia.")

        elif pilihan == "4":

            return

        else:
            bicara("Pilihan tidak tersedia. Silakan pilih kembali.")


# ==================================================
# MENU UTAMA
# ==================================================

def jalankan():

    bicara("Aplikasi BRIDGE siap digunakan.")

    while True:

        print("\n================================")
        print("             BRIDGE")
        print("================================")

        # Menampilkan pesan terbaru
        tampilkan_pesan_awal()

        print("\n=== MENU UTAMA ===")
        print("1. Bicara")
        print("2. Riwayat")
        print("3. Status")
        print("4. Keluar")

        daftar_opsi = [
            ("1", "Bicara"),
            ("2", "Riwayat"),
            ("3", "Status"),
            ("4", "Keluar")
        ]

        bacakan_menu("Menu utama", daftar_opsi)

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":

            buat_pesan()

        elif pilihan == "2":

            buka_riwayat()

        elif pilihan == "3":

            menu_status()

        elif pilihan == "4":

            bicara("Aplikasi BRIDGE ditutup.")
            print("\nAplikasi BRIDGE ditutup.")
            break

        else:
            bicara("Pilihan tidak tersedia. Silakan pilih kembali.")


# ==================================================
# MENJALANKAN ANTARMUKA
# ==================================================

if __name__ == "__main__":
    jalankan()

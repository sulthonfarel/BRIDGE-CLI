# Modul antarmuka chat suara untuk pengguna tunanetra.
# Tampilan menu dibuat sederhana seperti antarmuka_teks.py.
# Fitur suara (STT/TTS), konfirmasi, riwayat, balasan, dan status tetap dipertahankan.

import time
import suara_stt
import suara_tts

BATAS_RIWAYAT = 10

# Data percakapan
nama_lawan = "Laptop Dimas"
koneksi = "Wi-Fi"
durasi_rekam = 5
pesan = []
draf = ""
balas_ke = None
berjalan = True

# Fungsi penghubung yang dapat diisi oleh main.py
fungsi_tts = suara_tts.ucapkan
fungsi_rekam = None
fungsi_stt = None
fungsi_kirim = None
fungsi_riwayat = None
fungsi_cek_sinyal = None
fungsi_cari = None


def bicara(teks):
    """Menyampaikan informasi melalui TTS; tampilkan teks sebagai pendamping."""
    if teks is None or str(teks).strip() == "":
        return

    teks = str(teks)
    print(teks)

    if fungsi_tts is not None:
        try:
            fungsi_tts(teks)
        except Exception as err:
            print("[TTS gagal]", err)


def dengar():
    """Merekam suara dan mengubahnya menjadi teks."""
    bicara("Silakan bicara.")
    hasil = ""

    try:
        if fungsi_rekam is not None and fungsi_stt is not None:
            audio = fungsi_rekam(durasi_rekam)
            hasil = fungsi_stt(audio)
        else:
            hasil = suara_stt.dengarkan()

        if hasil is None:
            hasil = ""

        hasil = str(hasil).strip()

    except Exception as err:
        print("[STT gagal]", err)

    if hasil == "":
        print("Tidak ada hasil suara.")
        try:
            hasil = input("Ketik hasil bicara untuk simulasi: ").strip()
        except EOFError:
            hasil = ""

    return hasil


def tampilkan_menu():
    print("\n=== BRIDGE - CHAT SUARA ===")
    print("Dengan:", nama_lawan)
    print("Koneksi:", koneksi)
    print("[1] Bicara")
    print("[2] Riwayat")
    print("[3] Status")
    print("[4] Balas pesan")
    print("[5] Keluar")


def tampilkan_pesan(item, nomor=None):
    if not isinstance(item, dict):
        return

    pengirim = item.get("pengirim", "Tidak diketahui")
    teks = item.get("teks", "")
    waktu = item.get("waktu", "")

    if nomor is not None:
        print(str(nomor) + ".", end=" ")

    print(pengirim + ":", teks, waktu)


def tampilkan_riwayat():
    """Mengambil dan menampilkan paling banyak BATAS_RIWAYAT pesan terakhir."""
    global daftar_riwayat

    data = []

    if fungsi_riwayat is not None:
        try:
            data = fungsi_riwayat(BATAS_RIWAYAT)
        except Exception as err:
            print("[Riwayat gagal dimuat]", err)

    if not isinstance(data, list) or len(data) == 0:
        data = pesan[-BATAS_RIWAYAT:]

    daftar_riwayat = list(data)

    print("\n=== RIWAYAT PESAN ===")

    if len(daftar_riwayat) == 0:
        bicara("Riwayat masih kosong.")
        return daftar_riwayat

    awal = max(0, len(pesan) - len(daftar_riwayat))

    for i in range(len(daftar_riwayat)):
        tampilkan_pesan(daftar_riwayat[i], awal + i + 1)

    return daftar_riwayat


def kirim_draf():
    """Mengirim hasil STT setelah pengguna menyetujuinya."""
    global draf, balas_ke

    if draf == "":
        bicara("Tidak ada pesan untuk dikirim.")
        return

    berhasil = True

    if fungsi_kirim is not None:
        try:
            # Parameter kedua dipertahankan seperti antarmuka sebelumnya.
            berhasil = fungsi_kirim(draf, "") is True
        except Exception as err:
            print("[Kirim gagal]", err)
            berhasil = False

    if not berhasil:
        bicara("Pesan gagal dikirim.")
        return

    item_baru = {
        "pengirim": "Anda",
        "teks": draf,
        "waktu": time.strftime("%H:%M"),
        "keluar": True
    }

    if balas_ke is not None and balas_ke < len(daftar_riwayat):
        item_baru["balas"] = daftar_riwayat[balas_ke].get("pengirim", "")

    pesan.append(item_baru)
    draf = ""
    balas_ke = None
    bicara("Pesan terkirim.")


def konfirmasi_draf():
    """Memberi pilihan sebelum pesan hasil STT dikirim."""
    global draf, balas_ke

    while draf != "":
        print("\n=== KONFIRMASI PESAN ===")
        print("Pesan:", draf)
        print("[1] Kirim")
        print("[2] Putar ulang")
        print("[3] Bicara lagi")
        print("[4] Batal")

        pilihan = input("Pilih menu: ").strip().lower()

        if pilihan in ("1", "kirim"):
            kirim_draf()
            return
        elif pilihan in ("2", "putar ulang", "putar"):
            bicara(draf)
        elif pilihan in ("3", "bicara lagi", "ulang"):
            hasil = dengar()
            if hasil != "":
                draf = hasil
                bicara("Hasil suara: " + draf)
            else:
                bicara("Tidak ada suara yang dikenali.")
        elif pilihan in ("4", "batal", "esc"):
            draf = ""
            balas_ke = None
            bicara("Pesan dibatalkan.")
            return
        else:
            bicara("Pilihan tidak dikenal.")


def mulai_bicara():
    """Memulai proses STT, lalu meminta konfirmasi pengguna."""
    global draf, balas_ke

    balas_ke = None
    hasil = dengar()

    if hasil == "":
        bicara("Tidak ada suara yang dikenali. Silakan coba lagi.")
        return

    draf = hasil
    bicara("Hasil suara: " + draf)
    konfirmasi_draf()


def baca_pesan_terpilih(daftar, indeks):
    if indeks < 0 or indeks >= len(daftar):
        bicara("Nomor pesan tidak tersedia.")
        return

    item = daftar[indeks]
    bicara(item.get("pengirim", "Pengirim tidak diketahui") + " berkata: " +
           item.get("teks", ""))


def balas_pesan():
    """Memilih pesan dari riwayat, lalu merekam balasannya."""
    global draf, balas_ke

    daftar = tampilkan_riwayat()

    if len(daftar) == 0:
        return

    pilihan = input("Nomor pesan yang ingin dibalas: ").strip()

    if not pilihan.isdigit():
        bicara("Nomor pesan harus berupa angka.")
        return

    indeks = int(pilihan) - 1

    if indeks < 0 or indeks >= len(daftar):
        bicara("Nomor pesan tidak tersedia.")
        return

    item = daftar[indeks]

    if item.get("keluar") is True:
        bicara("Pesan yang Anda kirim sendiri tidak perlu dibalas.")
        return

    balas_ke = indeks
    bicara("Membalas pesan dari " + item.get("pengirim", "pengirim tidak diketahui"))

    hasil = dengar()

    if hasil == "":
        balas_ke = None
        bicara("Tidak ada suara yang dikenali.")
        return

    draf = hasil
    bicara("Isi balasan: " + draf)
    konfirmasi_draf()


def tampilkan_status():
    """Menampilkan dan membacakan status koneksi, TTS, dan STT."""
    print("\n=== STATUS ===")

    if suara_tts.cek_status():
        status_tts = "TTS siap"
    else:
        status_tts = "TTS tidak tersedia"

    if suara_stt.cek_status():
        status_stt = "STT siap"
    else:
        status_stt = "STT tidak tersedia"

    hasil_koneksi = "Terhubung dengan " + nama_lawan + " lewat " + koneksi

    print("Koneksi:", hasil_koneksi)
    print("Suara:", status_tts)
    print("Mikrofon:", status_stt)

    bicara(hasil_koneksi + ". " + status_tts + ". " + status_stt + ".")

    while True:
        print("\n[1] Cek sinyal")
        print("[2] Tes suara")
        print("[3] Cari perangkat")
        print("[4] Kembali")

        pilihan = input("Pilih menu: ").strip().lower()

        if pilihan in ("1", "cek sinyal", "cek"):
            cek_sinyal()
        elif pilihan in ("2", "tes suara", "tes"):
            bicara("Tes suara berhasil. Pembaca pesan aktif.")
        elif pilihan in ("3", "cari perangkat", "cari"):
            cari_perangkat()
        elif pilihan in ("4", "kembali", "back"):
            return
        else:
            bicara("Pilihan tidak dikenal.")


def cek_sinyal():
    if fungsi_cek_sinyal is not None:
        try:
            hasil = fungsi_cek_sinyal()
        except Exception as err:
            hasil = "Gagal memeriksa sinyal: " + str(err)
    else:
        hasil = "Terhubung dengan " + nama_lawan + " lewat " + koneksi

    bicara("Hasil pemeriksaan sinyal: " + str(hasil))


def cari_perangkat():
    bicara("Mencari perangkat di jaringan lokal.")

    if fungsi_cari is None:
        bicara("Fitur pencarian perangkat ditangani oleh modul jaringan.")
        return

    try:
        daftar = fungsi_cari()
    except Exception as err:
        bicara("Pencarian perangkat gagal: " + str(err))
        return

    if daftar:
        bicara("Perangkat ditemukan: " + ", ".join(str(x) for x in daftar))
    else:
        bicara("Tidak ada perangkat ditemukan.")


def terima_pesan(pengirim, teks, waktu=""):
    """Dipanggil main.py ketika ada pesan masuk."""
    if not waktu:
        waktu = time.strftime("%H:%M")

    item = {
        "pengirim": pengirim,
        "teks": teks,
        "waktu": waktu,
        "keluar": False
    }

    pesan.append(item)
    bicara("Pesan baru dari " + str(pengirim) + ": " + str(teks))


def jalankan():
    """Loop utama antarmuka suara; nama fungsi dipertahankan untuk main.py."""
    global berjalan

    berjalan = True
    bicara("Chat suara siap. Pilih menu dengan mengetik angka.")

    while berjalan:
        tampilkan_menu()

        try:
            pilihan = input("Pilih menu: ").strip().lower()
        except EOFError:
            break

        if pilihan in ("1", "bicara", "kirim"):
            mulai_bicara()
        elif pilihan in ("2", "riwayat"):
            daftar = tampilkan_riwayat()
            if len(daftar) > 0:
                pilihan_baca = input("Nomor pesan untuk dibacakan, atau Enter untuk kembali: ").strip()
                if pilihan_baca.isdigit():
                    baca_pesan_terpilih(daftar, int(pilihan_baca) - 1)
        elif pilihan in ("3", "status"):
            tampilkan_status()
        elif pilihan in ("4", "balas"):
            balas_pesan()
        elif pilihan in ("5", "keluar", "exit", "x"):
            berjalan = False
        elif pilihan == "":
            bicara("Pilihan tidak boleh kosong.")
        else:
            bicara("Pilihan tidak dikenal. Masukkan angka 1 sampai 5.")

    bicara("BRIDGE ditutup.")


if __name__ == "__main__":
    pesan = [
        {
            "pengirim": "Laptop Dimas",
            "teks": "Halo, sudah sampai?",
            "waktu": "14:05",
            "keluar": False
        },
        {
            "pengirim": "Anda",
            "teks": "Sudah, terima kasih.",
            "waktu": "14:05",
            "keluar": True
        },
        {
            "pengirim": "Laptop Dimas",
            "teks": "Oke, saya turun.",
            "waktu": "14:12",
            "keluar": False
        }
    ]

    jalankan()

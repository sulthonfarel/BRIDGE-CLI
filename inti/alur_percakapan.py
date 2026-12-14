"""Fungsi pesan: menampilkan, menerima, dan mengirim pesan."""

import time

import koneksi
from inti import riwayat_pesan
from suara import suara_tts

_AKTIF = True


# Tandai percakapan sedang berjalan.
def mulai():
    global _AKTIF
    _AKTIF = True


# Tandai percakapan selesai agar pesan putus tidak dicetak saat keluar.
def hentikan():
    global _AKTIF
    _AKTIF = False


# Tampilkan teks; jika pengguna tunanetra, ucapkan juga lewat suara.
def bilang(peran, teks):
    print(teks)
    if peran == "tunanetra":
        suara_tts.ucapkan(teks)


# Kirim status aktivitas ke lawan, misalnya saat tunanetra sedang merekam.
def kirim_status(sambungan, status):
    return koneksi.kirim_paket(sambungan, {"jenis": "status", "status": status})


# Simpan ke riwayat lalu kirim pesan ke lawan bicara.
def kirim_pesan(sambungan, peran, nama_saya, isi, balas=""):
    waktu = time.strftime("%H:%M")
    berhasil = koneksi.kirim_paket(sambungan, {"isi": isi, "waktu": waktu, "balas": balas})

    if not berhasil:
        print("[!] Pesan gagal dikirim.")
        return False

    item = riwayat_pesan.buat_item_pesan(nama_saya, isi, True, waktu, balas)
    if item is not None:
        riwayat_pesan.simpan(item, "keluar", nama_saya)
    return True


# Jalankan di thread latar belakang untuk menerima pesan terus-menerus.
def terima_pesan(file_koneksi, peran, nama_lawan, daftar_pesan, tampilkan=None,
                 ubah_status=None):
    while True:
        paket = koneksi.baca_paket(file_koneksi)
        if not paket:
            if ubah_status is not None:
                ubah_status("selesai")
            if _AKTIF:
                bilang(peran, "\n[!] Lawan bicara keluar.")
                # Simpan juga di status layar supaya tidak hilang saat digambar ulang.
                if ubah_status is not None:
                    ubah_status("keluar")
            break

        # Paket status tidak disimpan sebagai pesan biasa.
        if paket.get("jenis", "pesan") == "status":
            if ubah_status is not None:
                ubah_status(paket.get("status", ""))
            continue

        isi = paket.get("isi", "")
        waktu = paket.get("waktu", time.strftime("%H:%M"))
        balas = paket.get("balas", "")

        item = riwayat_pesan.simpan_pesan_masuk(daftar_pesan, nama_lawan, isi, waktu, balas)
        if item is None:
            continue

        riwayat_pesan.simpan(item, "masuk", nama_lawan)
        no = riwayat_pesan.jumlah_pesan(daftar_pesan)
        if tampilkan is not None:
            tampilkan(item, no)
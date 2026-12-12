"""Fungsi pesan: menampilkan, menerima, dan mengirim pesan."""

import time
import koneksi, riwayat, suara_tts

# Daftar isi semua pesan (dikirim maupun diterima), dipakai untuk nomor pesan dan /balas
daftar_pesan = []


def bilang(peran, teks):
    """Tampilkan teks; jika pengguna tunanetra, ucapkan juga lewat suara."""
    print(teks)
    if peran == "tunanetra":
        suara_tts.ucapkan(teks)

def kirim_pesan(sambungan, peran, nama_saya, isi, balas=""):
    """Simpan ke riwayat lalu kirim pesan ke lawan bicara."""
    no = len(daftar_pesan) + 1
    waktu = time.strftime("%H:%M")
    daftar_pesan.append(isi)
    riwayat.simpan(waktu, nama_saya, isi, balas)

    koneksi.kirim_paket(sambungan, {"isi": isi, "waktu": waktu, "balas": balas})
    print(f"#{no} [{waktu}] Anda: {isi}")
    if peran == "tunanetra":
        suara_tts.ucapkan("Terkirim.")

def terima_pesan(file_koneksi, peran, nama_lawan):
    """Dijalankan di thread latar belakang untuk menerima pesan terus-menerus."""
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
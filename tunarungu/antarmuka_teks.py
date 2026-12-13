"""Menu chat teks tunarungu. Materi: Pertemuan 2-4, 6, 7, 9, 14."""
from inti import reply_tunarungu as rt
from inti import riwayat_pesan as rp
from inti import status

BATAS_RIWAYAT = 10
BATAS_BARIS = 96
GARIS = "-" * 56
MENU_SIAP = False
SEDANG_DI_MENU = False

def kepala(judul):
    spasi = " " * ((56 - len(judul)) // 2)
    return "\n" + ("=" * 56) + "\n" + spasi + judul + "\n" + ("=" * 56) + "\n"

def rapi(teks, batas=BATAS_BARIS):
    hasil = ""
    baris = ""
    for kata in str(teks).split():
        if baris != "" and len(baris) + len(kata) + 1 > batas:
            hasil = hasil + baris + "\n"
            baris = ""
        if baris == "":
            baris = kata
        else:
            baris = baris + " " + kata
    return hasil + baris

def teks_menu():
    teks = kepala("MENU CHAT TEKS")
    teks = teks + "1. Kirim pesan\n2. Buka riwayat\n3. Periksa status\n"
    teks = teks + "4. Balas pesan\n5. Keluar\n" + GARIS + "\n"
    return teks + "Ketik angka pilihan lalu Enter.\n"

def teks_layar(daftar_pesan):
    data = rp.ambil_riwayat(daftar_pesan, 6)
    teks = kepala("RUANG CHAT TEKS") + "\nPesan terakhir:\n" + GARIS + "\n"
    if len(data) == 0:
        return teks + "  (Belum ada pesan)\n" + GARIS + "\n"
    for posisi in range(len(data)):
        nomor = len(daftar_pesan) - len(data) + posisi + 1
        baris = rt.format_pesan(data[posisi], nomor)
        for potong in rapi(baris).split("\n"):
            teks = teks + "  " + potong + "\n"
    return teks + GARIS + "\n"

def tampilkan_pesan(item, nomor=None, fungsi_tts=None, fungsi_cetak=print):
    global MENU_SIAP
    isi = rt.format_pesan(item, nomor)
    teks = "\n" + GARIS + "\n" + (" " * 23) + "PESAN BARU\n" + GARIS + "\n"
    fungsi_cetak(teks + rapi(isi) + "\n" + GARIS + "\n")
    if SEDANG_DI_MENU:
        fungsi_cetak(teks_menu())
        MENU_SIAP = True

def tampilkan_riwayat(daftar_pesan, batas=BATAS_RIWAYAT, fungsi_cetak=print):
    data = rp.ambil_riwayat(daftar_pesan, batas)
    if len(data) == 0:
        fungsi_cetak("Riwayat masih kosong.")
        return []
    teks = kepala("RIWAYAT PESAN")
    for posisi in range(len(data)):
        nomor = len(daftar_pesan) - len(data) + posisi + 1
        baris = rt.format_pesan(data[posisi], nomor)
        teks = teks + "\n" + rapi(baris) + "\n"
    fungsi_cetak(teks)
    return data

def kirim_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input,
                fungsi_cetak=print):
    while True:
        teks = rt.baca_input("Ketik pesan: ", fungsi_input)
        if teks is None:
            fungsi_cetak("Dibatalkan.")
            return None
        teks = rp.rapikan_teks(teks)
        if teks != "":
            break
        fungsi_cetak("Pesan tidak boleh kosong. Silakan ketik ulang.")
    berhasil, pesan = rt.kirim_lewat_callback(fungsi_kirim, teks, "", "Pesan")
    if not berhasil:
        fungsi_cetak(rapi(pesan))
        return None
    item = rp.simpan_pesan_keluar(daftar_pesan, teks)
    if item is None:
        fungsi_cetak("Pesan terkirim, tetapi gagal dicatat.")
        return None
    fungsi_cetak("Pesan terkirim.")
    return item

def balas_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input,
                fungsi_cetak=print):
    tampilkan_riwayat(daftar_pesan, BATAS_RIWAYAT, fungsi_cetak)
    if daftar_pesan == []:
        return None
    prompt = "Ketik nomor pesan (1-" + str(len(daftar_pesan)) + "): "
    jawab = rp.rapikan_teks(rt.baca_input(prompt, fungsi_input))
    if jawab == "":
        return None
    for huruf in jawab:
        if huruf < "0" or huruf > "9":
            fungsi_cetak("Nomor pesan tidak valid.")
            return None
    nomor = int(jawab)
    if nomor < 1 or nomor > len(daftar_pesan):
        fungsi_cetak("Nomor pesan di luar jangkauan.")
        return None
    return rt.balas_pesan(rp.baca_pesan(daftar_pesan, nomor - 1),
                          fungsi_kirim, daftar_pesan, fungsi_input,
                          fungsi_cetak)

def jalankan_menu(daftar_pesan=None, fungsi_kirim=None, fungsi_cek_koneksi=None,
                  fungsi_cek_tts=None, fungsi_cek_stt=None, fungsi_tts=None,
                  fungsi_input=input, fungsi_cetak=print,
                  batas_riwayat=BATAS_RIWAYAT):
    global MENU_SIAP, SEDANG_DI_MENU
    if daftar_pesan is None:
        daftar_pesan = []
    fungsi_cetak(teks_layar(daftar_pesan) + teks_menu())
    MENU_SIAP = True
    while True:
        if not MENU_SIAP:
            fungsi_cetak(teks_menu())
            MENU_SIAP = True
        SEDANG_DI_MENU = True
        pilihan = rt.baca_input("Pilih menu: ", fungsi_input)
        SEDANG_DI_MENU = False
        MENU_SIAP = False
        if pilihan is None:
            break
        fungsi_cetak("")
        pilihan = rp.rapikan_teks(pilihan)
        if rt.sama_salah_satu(pilihan, ("1", "kirim")):
            kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("2", "riwayat")):
            tampilkan_riwayat(daftar_pesan, batas_riwayat, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("3", "status")):
            hasil = status.ambil_status(fungsi_cek_koneksi, fungsi_cek_tts,
                                        fungsi_cek_stt)
            fungsi_cetak(rapi(status.format_status(hasil)))
        elif rt.sama_salah_satu(pilihan, ("4", "balas")):
            balas_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("5", "keluar", "exit", "x")):
            break
        else:
            fungsi_cetak("Pilihan tidak dikenal. Ketik angka 1 sampai 5.")
    fungsi_cetak("Menu chat ditutup.")


if __name__ == "__main__":
    jalankan_menu()
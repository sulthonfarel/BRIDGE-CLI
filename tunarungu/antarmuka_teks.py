"""Menu chat teks ramah pembaca layar. Materi: Pertemuan 2-4, 6, 7, 9, 14."""
from inti import reply_tunarungu as rt
from inti import riwayat_pesan as rp
from inti import status
BATAS_RIWAYAT = 10

def teks_menu(): return ("Menu chat teks:  [1] Kirim  |  [2] Riwayat  |  [3] Status  |  [4] Balas  |  [5] Keluar\n"
                        "Ketik angka pilihan lalu Enter.")

def sampaikan(teks, fungsi_tts=None, fungsi_cetak=print):
    if teks is None: return
    teks = str(teks)
    if teks == "": return
    if fungsi_tts is not None:
        if not rp.bisa_dipanggil(fungsi_tts): fungsi_cetak("[TTS gagal] Fungsi TTS tidak valid."); fungsi_cetak(teks); return
        if fungsi_tts(teks) is not False: return
        fungsi_cetak("[TTS gagal] Teks ditampilkan sebagai ganti.")
    fungsi_cetak(teks)

def minta_teks(prompt="Ketik pesan: ", fungsi_input=input, fungsi_cetak=print):
    while True:
        teks = rt.baca_input(prompt, fungsi_input)
        if teks is None: fungsi_cetak("Dibatalkan."); return None
        if type(teks) != str: fungsi_cetak("Input tidak valid. Silakan ketik teks."); continue
        teks = rp.rapikan_teks(teks)
        if teks != "": return teks
        fungsi_cetak("Pesan tidak boleh kosong. Silakan ketik ulang.")

def tampilkan_menu(fungsi_tts=None, fungsi_cetak=print): sampaikan(teks_menu(), fungsi_tts, fungsi_cetak)

def tampilkan_pesan(item, nomor=None, fungsi_tts=None, fungsi_cetak=print): sampaikan(rt.format_pesan(item, nomor), fungsi_tts, fungsi_cetak)

def tampilkan_riwayat(daftar_pesan, batas=BATAS_RIWAYAT, fungsi_tts=None, fungsi_cetak=print):
    if type(daftar_pesan) != list: fungsi_cetak("Riwayat pesan harus berupa list."); return []
    data = rp.ambil_riwayat(daftar_pesan, batas)
    if len(data) == 0: sampaikan("Riwayat masih kosong.", fungsi_tts, fungsi_cetak); return []
    teks = "Riwayat " + str(len(data)) + " pesan terbaru:"
    awal = len(daftar_pesan) - len(data)
    posisi = 0
    while posisi < len(data): teks = teks + "\n" + rt.format_pesan(data[posisi], awal + posisi + 1); posisi = posisi + 1
    sampaikan(teks, fungsi_tts, fungsi_cetak)
    return data

def tampilkan_status(fungsi_cek_koneksi=None, fungsi_cek_tts=None, fungsi_cek_stt=None, fungsi_tts=None, fungsi_cetak=print):
    hasil = status.ambil_status(fungsi_cek_koneksi, fungsi_cek_tts, fungsi_cek_stt)
    sampaikan(status.format_status(hasil), fungsi_tts, fungsi_cetak); return hasil

def kirim_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input, fungsi_tts=None, fungsi_cetak=print, balas=None):
    teks = minta_teks("Ketik pesan: ", fungsi_input, fungsi_cetak)
    if teks is None: return None
    balas_teks = ""
    if balas is not None: balas_teks = rp.rapikan_teks(str(balas))
    berhasil, pesan_error = rt.kirim_lewat_callback(fungsi_kirim, teks, balas_teks, "Pesan")
    if not berhasil: sampaikan(pesan_error, fungsi_tts, fungsi_cetak); return None
    item = rp.simpan_pesan_keluar(daftar_pesan, teks, balas=balas_teks)
    if item is None: sampaikan("Pesan terkirim, tetapi gagal dicatat.", fungsi_tts, fungsi_cetak); return None
    sampaikan("Pesan terkirim.", fungsi_tts, fungsi_cetak); return item

def adalah_angka(teks):
    if type(teks) != str or teks == "": return False
    for huruf in teks:
        if huruf < "0" or huruf > "9": return False
    return True

def pilih_nomor(daftar_pesan, fungsi_input=input, fungsi_cetak=print):
    if type(daftar_pesan) != list or len(daftar_pesan) == 0: fungsi_cetak("Riwayat pesan tidak tersedia."); return None
    jawab = rt.baca_input("Ketik nomor pesan (1-" + str(len(daftar_pesan)) + ") atau Enter: ", fungsi_input)
    if jawab is None or type(jawab) != str: return None
    jawab = rp.rapikan_teks(jawab)
    if jawab == "": return None
    if not adalah_angka(jawab): fungsi_cetak("Nomor pesan harus berupa angka."); return None
    nomor = int(jawab)
    if nomor < 1 or nomor > len(daftar_pesan): fungsi_cetak("Nomor pesan di luar jangkauan."); return None
    return nomor - 1

def balas_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input, fungsi_cetak=print):
    tampilkan_riwayat(daftar_pesan, fungsi_cetak=fungsi_cetak)
    indeks = pilih_nomor(daftar_pesan, fungsi_input, fungsi_cetak)
    if indeks is None: return None
    item = rp.baca_pesan(daftar_pesan, indeks)
    if item is None: fungsi_cetak("Pesan tidak dapat dibaca."); return None
    if rt.pesan_keluar(item): fungsi_cetak("Pesan keluar tidak perlu dibalas."); return None
    return rt.balas_pesan(item, fungsi_kirim, daftar_pesan, fungsi_input, fungsi_cetak)

def jalankan_menu(daftar_pesan=None, fungsi_kirim=None, fungsi_cek_koneksi=None, fungsi_cek_tts=None, fungsi_cek_stt=None, fungsi_tts=None, fungsi_input=input, fungsi_cetak=print, batas_riwayat=BATAS_RIWAYAT):
    if daftar_pesan is None: daftar_pesan = []
    while True:
        tampilkan_menu(fungsi_tts, fungsi_cetak)
        pilihan = rt.baca_input("Pilih menu: ", fungsi_input)
        if pilihan is None: break
        fungsi_cetak("")
        if type(pilihan) != str: fungsi_cetak("Input tidak valid. Ketik angka 1 sampai 5."); continue
        pilihan = rp.rapikan_teks(pilihan)
        if rt.sama_salah_satu(pilihan, ("1", "kirim", "Kirim", "KIRIM")): kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_tts, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("2", "riwayat", "Riwayat", "RIWAYAT")): tampilkan_riwayat(daftar_pesan, batas_riwayat, fungsi_tts, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("3", "status", "Status", "STATUS")): tampilkan_status(fungsi_cek_koneksi, fungsi_cek_tts, fungsi_cek_stt, fungsi_tts, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("4", "balas", "Balas", "BALAS")): balas_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("5", "keluar", "Keluar", "KELUAR", "exit", "Exit", "EXIT", "x", "X")): break
        elif pilihan == "": fungsi_cetak("Pilihan tidak boleh kosong. Ketik angka 1 sampai 5.")
        else: fungsi_cetak("Pilihan tidak dikenal. Ketik angka 1 sampai 5.")
    sampaikan("Menu chat ditutup.", fungsi_tts, fungsi_cetak)

if __name__ == "__main__":
    jalankan_menu()
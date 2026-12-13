"""Balasan teks untuk pengguna tunarungu. Materi: Pertemuan 2-4, 6, 7, 9, 14."""
from inti import riwayat_pesan as rp

def _isi(item, kunci):
    if type(item) != dict or kunci not in item or item[kunci] is None: return ""
    return rp.rapikan_teks(str(item[kunci]))

def pesan_keluar(item):
    return type(item) == dict and "keluar" in item and item["keluar"] == True

def ambil_teks(item): return _isi(item, "teks")

def sama_salah_satu(teks, daftar_pilihan):
    for pilihan in daftar_pilihan:
        if teks == pilihan: return True
    return False

def format_pesan(item, nomor=None):
    if type(item) != dict: return "Pesan tidak valid."
    teks = ambil_teks(item) or "(kosong)"
    pengirim = _isi(item, "pengirim")
    if pengirim == "": pengirim = "Lawan bicara"
    hasil = "Pesan keluar dari Anda"
    if not pesan_keluar(item): hasil = "Pesan masuk dari " + pengirim
    waktu = _isi(item, "waktu")
    if waktu != "": hasil = hasil + " pukul " + waktu
    hasil = hasil + ": " + teks
    balas = _isi(item, "balas")
    if balas != "": hasil = hasil + " (Membalas: " + balas + ")"
    if nomor is not None: hasil = "Pesan " + str(nomor) + ": " + hasil
    return hasil

def tampilkan_pesan_masuk(item, fungsi_cetak=print): fungsi_cetak(format_pesan(item))

def baca_input(prompt, fungsi_input=input):
    if not rp.bisa_dipanggil(fungsi_input): return None
    return fungsi_input(prompt)

def minta_balasan(fungsi_input=input, fungsi_cetak=print):
    while True:
        teks = baca_input("Ketik balasan (B untuk batal): ", fungsi_input)
        if teks is None: fungsi_cetak("Balasan dibatalkan."); return None
        if type(teks) != str: fungsi_cetak("Input tidak valid. Silakan ketik teks balasan."); continue
        teks = rp.rapikan_teks(teks)
        if teks == "": fungsi_cetak("Balasan tidak boleh kosong. Silakan ketik ulang."); continue
        if sama_salah_satu(teks, ("b", "B", "batal", "Batal", "BATAL")):
            fungsi_cetak("Balasan dibatalkan."); return None
        return teks

def konfirmasi_balasan(teks, fungsi_input=input, fungsi_cetak=print):
    while True:
        fungsi_cetak('Balasan yang akan dikirim:\n  "' + teks + '"')
        fungsi_cetak("[K] Kirim  [U] Ubah  [B] Batal")
        pilihan = baca_input("Pilih: ", fungsi_input)
        if pilihan is None: return "batal"
        if type(pilihan) != str: fungsi_cetak("Input tidak valid. Ketik K, U, atau B."); continue
        pilihan = rp.rapikan_teks(pilihan)
        if sama_salah_satu(pilihan, ("k", "K", "kirim", "Kirim", "KIRIM")): return "kirim"
        if sama_salah_satu(pilihan, ("u", "U", "ubah", "Ubah", "UBAH")): return "ubah"
        if sama_salah_satu(pilihan, ("b", "B", "batal", "Batal", "BATAL")): return "batal"
        if pilihan == "": fungsi_cetak("Pilihan tidak boleh kosong. Ketik K, U, atau B.")
        else: fungsi_cetak("Pilihan tidak dikenal. Ketik K, U, atau B.")

def kirim_lewat_callback(fungsi_kirim, teks, balas="", sebutan="Pesan"):
    if not rp.bisa_dipanggil(fungsi_kirim): return False, "Pengiriman belum terhubung. " + sebutan + " tidak dikirim."
    if fungsi_kirim(teks, balas) is not True: return False, "Pengiriman belum terhubung atau gagal dikonfirmasi. " + sebutan + " tidak dikirim."
    return True, ""

def balas_pesan(pesan_masuk, fungsi_kirim=None, daftar_pesan=None, fungsi_input=input, fungsi_cetak=print, waktu=None):
    if type(pesan_masuk) != dict: fungsi_cetak("Pesan masuk tidak valid."); return None
    if ambil_teks(pesan_masuk) == "": fungsi_cetak("Pesan masuk tidak memiliki teks."); return None
    if pesan_keluar(pesan_masuk): fungsi_cetak("Pesan keluar tidak perlu dibalas."); return None
    fungsi_cetak(format_pesan(pesan_masuk))
    teks = minta_balasan(fungsi_input, fungsi_cetak)
    if teks is None: return None
    while True:
        pilihan = konfirmasi_balasan(teks, fungsi_input, fungsi_cetak)
        if pilihan == "kirim": break
        if pilihan == "batal": fungsi_cetak("Balasan dibatalkan."); return None
        teks = minta_balasan(fungsi_input, fungsi_cetak)
        if teks is None: return None
    if daftar_pesan is None: daftar_pesan = []
    teks_dibalas = ambil_teks(pesan_masuk)
    berhasil, pesan_error = kirim_lewat_callback(fungsi_kirim, teks, teks_dibalas, "Balasan")
    if not berhasil: fungsi_cetak(pesan_error); return None
    item = rp.simpan_pesan_keluar(daftar_pesan, teks, waktu=waktu, balas=teks_dibalas)
    if item is None: fungsi_cetak("Balasan terkirim, tetapi gagal dicatat."); return None
    fungsi_cetak("Balasan terkirim."); return item

def balas_pesan_terakhir(daftar_pesan, fungsi_kirim=None, fungsi_input=input, fungsi_cetak=print, waktu=None):
    if type(daftar_pesan) != list or len(daftar_pesan) == 0: fungsi_cetak("Belum ada pesan yang bisa dibalas."); return None
    posisi = len(daftar_pesan) - 1
    while posisi >= 0:
        item = daftar_pesan[posisi]
        if type(item) == dict and not pesan_keluar(item) and ambil_teks(item) != "":
            return balas_pesan(item, fungsi_kirim, daftar_pesan, fungsi_input, fungsi_cetak, waktu)
        posisi = posisi - 1
    fungsi_cetak("Belum ada pesan masuk untuk dibalas."); return None
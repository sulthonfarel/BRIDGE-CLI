# Modul: antarmuka chat suara tunanetra - bicara, STT, konfirmasi, riwayat, balasan.
# Materi acuan: Pertemuan 2-4 (tipe data), 6 (kondisional), 7 (pengulangan),
#               9 (fungsi/prosedur), 10 (array/list), dan 14 (module).
# Techstack: Python stdlib (os, sys, time, msvcrt); memakai suara_stt.py dan suara_tts.py.
import os
import sys
import time

from suara import suara_stt, suara_tts

# msvcrt hanya ada di Windows; di sistem lain panah dibaca lewat input().
if os.name == "nt":
    import msvcrt
else:
    msvcrt = None

# Deteksi layar terminal cukup sekali. Bila bukan terminal, teks suara dicetak.
LAYAR_TTY = sys.stdout.isatty()

# ---- Pengaturan tampilan ----
LEBAR = 64
BATAS_PESAN = 6

# ---- Data program ----
nama_saya = "Anda"
nama_lawan = "Lawan"
koneksi = "Wi-Fi"
daftar_pesan = []
pilih_pesan = 0
draf = ""
balas_ke = -1
berjalan = True
fungsi_kirim = None
fungsi_status = None
fungsi_scan = None 


# Atur data koneksi dari main.py sebelum chat dimulai.
def atur_koneksi(nama_baru, lawan_baru, info_koneksi, daftar):
    global nama_saya, nama_lawan, koneksi, daftar_pesan
    nama_saya = nama_baru
    nama_lawan = lawan_baru
    koneksi = info_koneksi
    daftar_pesan = daftar

def cari_perangkat():
    if fungsi_scan == None:
        bicara("Cari perangkat belum tersambung ke modul jaringan.")
        return
    bicara("Mencari perangkat. Mohon tunggu.")
    hasil = fungsi_scan()
    bicara(str(hasil))


# Teks rata tengah tanpa method center.
def tengah(teks, lebar):
    sisa = lebar - len(teks)
    if sisa <= 0:
        return teks
    return " " * (sisa // 2) + teks


# Potong teks panjang agar layar tidak melebar.
def potong(teks, batas):
    if len(teks) > batas:
        return teks[:batas - 3] + "..."
    return teks


# Cek apakah teks hanya berisi angka 0 sampai 9.
def adalah_angka(teks):
    if teks == "":
        return False
    for huruf in teks:
        if huruf not in "0123456789":
            return False
    return True


# Bersihkan layar terminal supaya layar baru mulai dari paling atas.
def bersihkan():
    if LAYAR_TTY:
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")


# Cetak kepala layar bergaya lampiran.
def kepala(judul):
    print("=" * LEBAR)
    print(tengah(judul, LEBAR))
    print("=" * LEBAR)
    print("")


# Bacakan teks lewat TTS.
def bicara(teks):
    if teks == "":
        return
    if not LAYAR_TTY:
        print("[Suara] " + teks)
    suara_tts.ucapkan(teks)


# Bacakan teks sampai benar-benar selesai. Dipakai sebelum merekam supaya
# suara TTS tidak ikut tertangkap mikrofon.
def bicara_tunggu(teks):
    if teks == "":
        return
    if not LAYAR_TTY:
        print("[Suara] " + teks)
    suara_tts.ucapkan_tunggu(teks)


# Baca satu tombol; kembalikan "baru" bila jumlah pesan berubah.
def baca_tombol(jumlah_awal=-1):
    if msvcrt != None and sys.stdin.isatty():
        while True:
            if jumlah_awal >= 0 and len(daftar_pesan) != jumlah_awal:
                return "baru"
            if msvcrt.kbhit():
                huruf = msvcrt.getwch()
                if huruf == "\x00" or huruf == "\xe0":
                    kode = msvcrt.getwch()
                    if kode == "H":
                        return "atas"
                    if kode == "P":
                        return "bawah"
                elif huruf == "\r":
                    return "enter"
                elif huruf == "\x1b" or huruf == "\x03":
                    return "esc"
                elif huruf != "":
                    return huruf
            time.sleep(0.1)
    jawab = input().strip().lower()
    if jawab == "":
        return "enter"
    return jawab


# Kabari main.py bahwa perekaman dimulai atau sudah selesai.
def kirim_status(status):
    if fungsi_status != None:
        fungsi_status(status)


# Rekam suara lalu ubah menjadi teks. Hasil kosong berarti STT gagal.
def rekam():
    kirim_status("merekam")
    hasil = suara_stt.dengarkan()
    kirim_status("selesai")
    if not hasil:
        return ""
    return hasil.strip()


# Tambah satu pesan dan pilih pesan terbaru.
def tambah_pesan(pengirim, teks, keluar, balas="", balas_no=0):
    global pilih_pesan
    baru = {"pengirim": pengirim, "teks": teks, "keluar": keluar}
    if balas != "":
        baru["balas"] = balas
        baru["balas_no"] = balas_no
    daftar_pesan.append(baru)
    pilih_pesan = len(daftar_pesan) - 1


# Teks penanda pesan balasan, misalnya "Anda membalas pesan 2: halo".
def teks_balasan(p):
    if p.get("balas", "") == "":
        return ""
    nomor = p.get("balas_no", 0)
    if p["keluar"]:
        label = "Anda membalas pesan"
    else:
        label = p["pengirim"] + " membalas pesan"
    if nomor > 0:
        label = label + " " + str(nomor)
    return label + ": " + p["balas"]


# Terima pesan dari modul jaringan lalu bacakan.
def terima_pesan(pengirim, teks, balas="", balas_no=0, simpan=True):
    global pilih_pesan
    if simpan:
        tambah_pesan(pengirim, teks, False, balas, balas_no)
    else:
        pilih_pesan = len(daftar_pesan) - 1
    info = "Pesan baru dari " + pengirim + ": " + teks
    if balas != "":
        info = "Pesan baru dari " + pengirim + ", membalas"
        if balas_no > 0:
            info = info + " pesan " + str(balas_no)
        info = info + ": " + balas + ". Isinya: " + teks
    bicara(info)


# Kirim pesan lewat jaringan (bila fungsi_kirim diisi) lalu simpan.
def kirim_pesan(teks, indeks_balas=-1):
    balas = ""
    balas_no = 0
    if 0 <= indeks_balas < len(daftar_pesan):
        balas = daftar_pesan[indeks_balas]["teks"]
        balas_no = indeks_balas + 1
    berhasil = True
    if fungsi_kirim != None:
        berhasil = fungsi_kirim(teks, balas) is True
    if not berhasil:
        return False
    tambah_pesan(nama_saya, teks, True, balas, balas_no)
    return True


# Geser pilihan pesan dengan panah lalu bacakan pesan yang dipilih.
def geser_pilihan(arah):
    global pilih_pesan
    if len(daftar_pesan) == 0:
        bicara("Belum ada pesan.")
        return
    pilih_pesan = pilih_pesan + arah
    if pilih_pesan < 0:
        pilih_pesan = 0
    if pilih_pesan >= len(daftar_pesan):
        pilih_pesan = len(daftar_pesan) - 1
    p = daftar_pesan[pilih_pesan]
    teks = "Pesan %d dari %s: %s" % (pilih_pesan + 1, p["pengirim"], p["teks"])
    if p.get("balas", "") != "":
        teks = teks + ". " + teks_balasan(p)
    bicara(teks)


# ---- Layar ----
def tampilkan_chat():
    bersihkan()
    kepala("RUANG CHAT")
    print("Saya     : " + nama_saya)
    print("Lawan    : " + nama_lawan)
    print("Koneksi  : " + koneksi)
    print("")
    print("Pesan (panah atas/bawah memilih dan membacakan):")
    jumlah = len(daftar_pesan)
    if jumlah == 0:
        print("  (Belum ada pesan)")
    else:
        total = jumlah
        awal = pilih_pesan - BATAS_PESAN + 1
        if awal < 0:
            awal = 0
        if awal + BATAS_PESAN > total:
            awal = total - BATAS_PESAN
        if awal < 0:
            awal = 0
        akhir = awal + BATAS_PESAN
        if akhir > total:
            akhir = total
        for i in range(awal, akhir):
            p = daftar_pesan[i]
            tanda = " "
            if i == pilih_pesan:
                tanda = ">"
            print("%s %2d. %s: %s" % (tanda, i + 1, p["pengirim"], potong(p["teks"], LEBAR - 20)))
            if p.get("balas", "") != "":
                print("        " + potong(teks_balasan(p), LEBAR - 8))
        print("")
        p = daftar_pesan[pilih_pesan]
        print("Pesan terpilih: %d. %s: %s" % (pilih_pesan + 1, p["pengirim"], potong(p["teks"], LEBAR - 20)))
        print("Tekan Enter untuk membalas pesan terpilih.")
    if jumlah == 0:
        print("Tekan Enter atau 1 untuk bicara.")
    print("")
    print("1. Bicara")
    print("2. Riwayat")
    print("3. Status")
    print("4. Keluar")
    print("")


def tampilkan_riwayat(data):
    bersihkan()
    kepala("RIWAYAT PESAN")
    if len(data) == 0:
        print("  (Riwayat kosong)")
    else:
        for i in range(len(data)):
            p = data[i]
            if p.get("balas", "") != "":
                print("%d. Pesan yang ingin dibalas : %s" % (i + 1, potong(p["balas"], LEBAR - 34)))
                if p["keluar"]:
                    label = "Balasan saya"
                else:
                    label = "Balasan " + p["pengirim"]
                print("   %s : %s" % (label, potong(p["teks"], LEBAR - 18)))
            else:
                print("%d. %s" % (i + 1, potong(p["teks"], LEBAR - 6)))
    print("")


def tampilkan_pesan_riwayat(p, nomor):
    bersihkan()
    kepala("RIWAYAT PESAN")
    print("Pesan %d:" % nomor)
    print("  %s: %s" % (p["pengirim"], p["teks"]))
    if p.get("balas", "") != "":
        print("  " + teks_balasan(p))
    print("")
    print("1. Dengar lagi")
    print("2. Kembali")


# Cetak keterangan pesan yang sedang dibalas.
def tampilkan_target_balasan():
    if 0 <= balas_ke < len(daftar_pesan):
        p = daftar_pesan[balas_ke]
        print("Anda membalas pesan %d dari %s:" % (balas_ke + 1, p["pengirim"]))
        print("  " + potong(p["teks"], LEBAR - 4))


def tampilkan_rekam():
    bersihkan()
    kepala("REKAM SUARA")
    if 0 <= balas_ke < len(daftar_pesan):
        tampilkan_target_balasan()
        print("")
    print("Silakan bicara sekarang...")
    print("(Perekaman berhenti otomatis saat hening.)")


def tampilkan_konfirmasi():
    bersihkan()
    kepala("KONFIRMASI PESAN")
    tampilkan_target_balasan()
    print("Pesan    : " + potong(draf, LEBAR - 11))
    print("")
    print("1. Kirim (Enter)")
    print("2. Putar ulang")
    print("3. Rekam ulang")
    print("4. Batal kirim dan kembali ke ruang chat")


def tampilkan_status():
    bersihkan()
    kepala("STATUS")
    print("Koneksi  : Terhubung dengan " + nama_lawan + " lewat " + koneksi)
    if suara_tts.cek_status():
        print("Suara    : TTS siap")
    else:
        print("Suara    : TTS tidak tersedia")
    if suara_stt.cek_status():
        print("Mikrofon : STT siap")
    else:
        print("Mikrofon : STT tidak tersedia")
    print("")
    print("1. Cek sinyal")
    print("2. Tes suara")
    print("3. Cari perangkat")
    print("4. Kembali")


# ---- Alur suara ----
# Rekam pesan baru atau balasan, lalu konfirmasi.
def mulai_bicara(indeks_balas=-1):
    global draf, balas_ke
    balas_ke = indeks_balas
    draf = ""
    tampilkan_rekam()
    if 0 <= indeks_balas < len(daftar_pesan):
        p = daftar_pesan[indeks_balas]
        bicara_tunggu("Anda membalas pesan %d dari %s: %s. Silakan bicara." % (indeks_balas + 1, p["pengirim"], p["teks"]))
    else:
        bicara_tunggu("Silakan bicara.")
    hasil = rekam()
    if hasil == "":
        bicara("Tidak ada suara terdengar. Silakan rekam ulang.")
        hasil = rekam_sampai_berhasil()
    if hasil == "":
        balas_ke = -1
        bicara("Perekaman dibatalkan. Kembali ke ruang chat.")
        return
    draf = hasil
    konfirmasi()


# Rekam ulang sampai ada hasil atau pengguna memilih kembali ke chat.
def rekam_sampai_berhasil():
    while True:
        tampilkan_rekam()
        bicara_tunggu("Silakan bicara lagi.")
        hasil = rekam()
        if hasil != "":
            return hasil
        bicara("Tidak ada suara terdengar. Ketik 1 untuk rekam ulang, 2 untuk kembali ke ruang chat.")
        pilih = input("Pilih: ").strip()
        if pilih == "2" or pilih == "":
            return ""
        elif pilih != "1":
            bicara("Ketik 1 untuk rekam ulang, atau 2 untuk kembali ke ruang chat.")


# Rekam ulang tanpa meninggalkan layar konfirmasi.
def rekam_ulang():
    global draf
    tampilkan_rekam()
    bicara_tunggu("Silakan bicara lagi.")
    hasil = rekam()
    if hasil == "":
        bicara("Tidak ada suara terdengar. Silakan rekam ulang.")
        hasil = rekam_sampai_berhasil()
    if hasil == "":
        bicara("Draf lama tetap dipakai.")
        return
    draf = hasil


# Tampilkan hasil STT, bacakan, lalu minta konfirmasi.
def konfirmasi():
    global draf, balas_ke
    bacakan = True
    while True:
        tampilkan_konfirmasi()
        if bacakan:
            info = "Hasilnya: " + draf
            if 0 <= balas_ke < len(daftar_pesan):
                p = daftar_pesan[balas_ke]
                info = info + ". Anda membalas pesan " + str(balas_ke + 1) + " dari " + p["pengirim"] + ": " + p["teks"]
            bicara(info + ". Ketik 1 atau Enter untuk kirim, 2 untuk putar ulang, 3 untuk rekam ulang, "
                   "4 untuk batal kirim dan kembali ke ruang chat.")
            bacakan = False
        pilih = input("Pilih: ").strip()
        if pilih == "1" or pilih == "":
            membalas = 0 <= balas_ke < len(daftar_pesan)
            terkirim = kirim_pesan(draf, balas_ke)
            if not terkirim:
                bicara("Pesan gagal dikirim. Ketik 1 untuk coba lagi, atau 4 untuk batal.")
                continue
            if membalas:
                bicara("Balasan terkirim.")
            else:
                bicara("Pesan terkirim.")
            draf = ""
            balas_ke = -1
            return
        elif pilih == "2":
            bacakan = True
        elif pilih == "3":
            rekam_ulang()
            bacakan = True
        elif pilih == "4":
            draf = ""
            balas_ke = -1
            bicara("Dibatalkan.")
            return
        else:
            bicara("Pilihan tidak tersedia. Ketik 1 atau Enter untuk kirim, 2 untuk putar ulang, "
                   "3 untuk rekam ulang, 4 untuk batal.")


# ---- Riwayat ----
# Tampilkan pesan terakhir, lalu minta nomor pesan yang ingin didengar.
def buka_riwayat():
    data = daftar_pesan
    if len(data) > BATAS_PESAN:
        data = data[-BATAS_PESAN:]
    if len(data) == 0:
        tampilkan_riwayat(data)
        bicara("Riwayat masih kosong.")
        input("Tekan Enter untuk kembali: ")
        return
    while True:
        tampilkan_riwayat(data)
        bicara("Riwayat. Ada %d pesan. Masukkan nomor pesan yang ingin didengar, atau 0 untuk kembali." % len(data))
        jawab = input("Masukkan nomor pesan yang ingin didengar atau 0 untuk kembali: ").strip()
        if jawab == "0" or jawab == "":
            return
        nomor = 0
        if adalah_angka(jawab):
            nomor = int(jawab)
        if 1 <= nomor <= len(data):
            p = data[nomor - 1]
            bicara(p["pengirim"] + " berkata: " + p["teks"] +
                   ". Ketik 1 untuk dengar lagi, atau 2 untuk kembali.")
            while True:
                tampilkan_pesan_riwayat(p, nomor)
                pilih = input("Pilih: ").strip()
                if pilih == "1":
                    bicara(p["pengirim"] + " berkata: " + p["teks"])
                elif pilih == "2" or pilih == "":
                    break
                else:
                    bicara("Ketik 1 untuk dengar lagi, atau 2 untuk kembali.")
        else:
            bicara("Nomor tidak dikenal. Ketik 1 sampai %d, atau 0 untuk kembali." % len(data))


# ---- Status ----
def buka_status():
    pertama = True
    while True:
        tampilkan_status()
        if pertama:
            if suara_tts.cek_status():
                info_tts = "TTS siap"
            else:
                info_tts = "TTS tidak tersedia"
            if suara_stt.cek_status():
                info_stt = "STT siap"
            else:
                info_stt = "STT tidak tersedia"
            bicara("Status. Koneksi dengan " + nama_lawan + " lewat " + koneksi +
                   ". " + info_tts + ". " + info_stt +
                   ". Ketik 1 cek sinyal, 2 tes suara, 3 cari perangkat, 4 kembali.")
            pertama = False
        pilih = input("Pilih: ").strip()
        if pilih == "1":
            bicara("Hasil cek sinyal: Terhubung dengan " + nama_lawan + " lewat " + koneksi +
                   ". Ketik 2 tes suara, 3 cari perangkat, 4 kembali.")
        elif pilih == "2":
            if suara_tts.cek_status():
                hasil = "Tes suara berhasil. Pembaca pesan aktif."
            else:
                hasil = "TTS tidak tersedia. Suara tidak dapat diputar."
            bicara(hasil + " Ketik 1 cek sinyal, 3 cari perangkat, 4 kembali.")
        elif pilih == "3":
            cari_perangkat()
            bicara("Ketik 1 cek sinyal, 2 tes suara, 4 kembali.")
        elif pilih == "4" or pilih == "":
            return
        else:
            bicara("Ketik 1 cek sinyal, 2 tes suara, 3 cari perangkat, 4 kembali.")


# Tutup antarmuka chat.
def keluar():
    global berjalan
    berjalan = False
    if LAYAR_TTY:
        print("")
    bicara("BRIDGE ditutup. Sampai jumpa.")


# ---- Loop utama ----
def jalankan():
    global berjalan, pilih_pesan
    berjalan = True
    pilih_pesan = len(daftar_pesan) - 1
    if pilih_pesan < 0:
        pilih_pesan = 0
    if len(daftar_pesan) == 0:
        bicara("Ruang chat siap. Belum ada pesan. Tekan Enter atau 1 untuk bicara.")
    else:
        p = daftar_pesan[pilih_pesan]
        bicara("Ruang chat siap. Ada %d pesan. Pesan terpilih %d dari %s: %s. "
               "Gunakan panah atas dan bawah untuk memilih pesan, lalu Enter untuk membalas. "
               "Ketik 1 untuk bicara, 2 riwayat, 3 status, 4 keluar."
               % (len(daftar_pesan), pilih_pesan + 1, p["pengirim"], p["teks"]))
    while berjalan:
        jumlah_awal = len(daftar_pesan)
        tampilkan_chat()
        print("Pilih: ", end="", flush=True)
        tombol = baca_tombol(jumlah_awal)
        if tombol == "baru":
            continue
        elif tombol == "atas":
            geser_pilihan(-1)
        elif tombol == "bawah":
            geser_pilihan(1)
        elif tombol == "enter":
            if len(daftar_pesan) > 0:
                mulai_bicara(pilih_pesan)
            else:
                mulai_bicara()
        elif tombol == "1":
            mulai_bicara()
        elif tombol == "2":
            buka_riwayat()
        elif tombol == "3":
            buka_status()
        elif tombol == "4" or tombol == "esc":
            keluar()
        else:
            bicara("Pilihan tidak dikenal. Ketik 1 sampai 4, atau gunakan panah atas dan bawah.")
    


# Contoh pemakaian langsung dari root: python -m tunanetra.antarmuka_suara
if __name__ == "__main__":
    tambah_pesan("Dimas", "Halo, sudah sampai?", False)
    tambah_pesan("Anda", "Sudah, terima kasih.", True)
    tambah_pesan("Dimas", "Oke, saya turun ke lobi.", False)
    jalankan()

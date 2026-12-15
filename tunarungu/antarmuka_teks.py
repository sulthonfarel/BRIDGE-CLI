# Modul: antarmuka chat teks tunarungu - ketik, balas, riwayat, status.
# Materi acuan: Pertemuan 2-4 (tipe data), 6 (kondisional), 7 (pengulangan),
#               9 (fungsi/prosedur), 10 (array/list), dan 14 (module).
# Techstack: Python stdlib (os, sys, time, msvcrt); memakai reply_tunarungu, riwayat_pesan, status.
import os
import sys
import time

from inti import reply_tunarungu as rt
from inti import riwayat_pesan as rp
from inti import status

if os.name == "nt":
    import msvcrt
else:
    msvcrt = None

LAYAR_TTY = sys.stdout.isatty()

# ---- Pengaturan tampilan ----
LEBAR = 64
BATAS_RIWAYAT = 10
BATAS_LAYAR_PESAN = 6
GARIS = "-" * LEBAR

# ---- Data program ----
nama_saya = "Anda"
nama_lawan = "Lawan"
koneksi = "jaringan lokal"
daftar_pesan_aktif = []
pilih_pesan = 0
draf_pesan = ""
MENUNGGU_TUNANETRA = False
_status_berubah = False
fungsi_scan = None
minta_scan = False
LAWAN_KELUAR = False


# Atur data koneksi dan identitas eksplisit dari main.py sebelum chat dimulai.
def atur_koneksi(nama_baru, lawan_baru, info_koneksi="jaringan lokal", daftar=None):
    global nama_saya, nama_lawan, koneksi, daftar_pesan_aktif, LAWAN_KELUAR, MENUNGGU_TUNANETRA
    if nama_baru:
        nama_saya = nama_baru
    if lawan_baru:
        nama_lawan = lawan_baru
    if info_koneksi:
        koneksi = info_koneksi
    if daftar is not None:
        daftar_pesan_aktif = daftar
    LAWAN_KELUAR = False
    MENUNGGU_TUNANETRA = False

# Cari perangkat lewat modul jaringan, hasilnya ditampilkan sebagai teks.
def cari_perangkat(scan_parameter=None, fungsi_cetak=print):
    scan = scan_parameter if scan_parameter is not None else fungsi_scan
    if scan is None:
        return "Cari perangkat belum tersambung ke modul jaringan."
    fungsi_cetak("Mencari perangkat. Mohon tunggu.")
    try:
        hasil = scan()
    except Exception as error:
        return "Gagal mencari perangkat: " + str(error)
    return "[Scan Perangkat] " + str(hasil)


# Catat status lawan: sedang merekam, sudah selesai, atau keluar.
def atur_status_tunanetra(status):
    global MENUNGGU_TUNANETRA, _status_berubah, LAWAN_KELUAR
    if status == "merekam":
        MENUNGGU_TUNANETRA = True
    elif status == "selesai":
        MENUNGGU_TUNANETRA = False
    elif status == "keluar":
        LAWAN_KELUAR = True
    _status_berubah = True


# Tahan pengiriman saat tunanetra sedang mengirim pesan.
def sedang_menunggu(fungsi_cetak=print):
    if MENUNGGU_TUNANETRA:
        fungsi_cetak("Status   : menunggu tunanetra yang sedang mengirim pesan...")
        return True
    return False


# Ambil identitas cadangan bila atur_koneksi belum dipanggil dari main.py.
def sinkron_identitas(daftar_pesan, fungsi_cek_koneksi=None):
    global nama_saya, nama_lawan
    if fungsi_cek_koneksi is not None and nama_lawan == "Lawan":
        try:
            teks_koneksi = str(fungsi_cek_koneksi())
            awalan = "Terhubung dengan "
            if teks_koneksi.startswith(awalan):
                calon = teks_koneksi[len(awalan):].strip()
                if calon != "":
                    nama_lawan = calon
        except Exception:
            pass

    for item in daftar_pesan:
        if not isinstance(item, dict):
            continue
        pengirim = item.get("pengirim", "")
        if pengirim == "":
            continue
        if item.get("keluar") is True or item.get("arah") == "keluar":
            if nama_saya == "Anda" and pengirim != "Anda":
                nama_saya = pengirim
        else:
            if nama_lawan == "Lawan" and pengirim != "Lawan":
                nama_lawan = pengirim


# Bersihkan layar terminal supaya layar baru mulai dari paling atas.
def bersihkan():
    if LAYAR_TTY:
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")


# Teks rata tengah tanpa method center.
def tengah(teks, lebar=LEBAR):
    sisa = lebar - len(teks)
    if sisa <= 0:
        return teks
    return " " * (sisa // 2) + teks


# Cetak kepala layar bergaya lampiran.
def kepala(judul):
    return ("=" * LEBAR) + "\n" + tengah(judul, LEBAR) + "\n" + ("=" * LEBAR) + "\n"


# Potong teks panjang agar daftar pesan tidak melebar.
def potong(teks, batas):
    teks = str(teks)
    if len(teks) > batas:
        return teks[:batas - 3] + "..."
    return teks


# Bungkus teks panjang ke beberapa baris agar terbaca penuh tanpa terpotong layar.
def rapi(teks, batas=LEBAR - 4):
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


# Cek apakah teks hanya berisi angka 0 sampai 9.
def adalah_angka(teks):
    if teks == "":
        return False
    for huruf in teks:
        if huruf not in "0123456789":
            return False
    return True


# Cari nomor urut pesan yang dibalas berdasarkan atribut balas_no atau pencocokan isi.
def cari_nomor_balasan(daftar_pesan, item_pesan, batas_indeks):
    if not isinstance(item_pesan, dict):
        return 0
    nomor_tersimpan = item_pesan.get("balas_no", 0)
    if isinstance(nomor_tersimpan, int) and nomor_tersimpan > 0:
        return nomor_tersimpan
    teks_target = item_pesan.get("balas", "")
    if teks_target == "":
        return 0
    for idx in range(batas_indeks - 1, -1, -1):
        kandidat = daftar_pesan[idx]
        if isinstance(kandidat, dict) and kandidat.get("teks", "") == teks_target:
            return idx + 1
    return 0


# Baca satu tombol atau baris perintah; kembalikan "baru" bila ada perubahan.
def baca_aksi_menu(jumlah_awal, fungsi_input=input):
    global _status_berubah
    if fungsi_input is input and msvcrt is not None and sys.stdin.isatty():
        while True:
            if jumlah_awal >= 0 and len(daftar_pesan_aktif) != jumlah_awal:
                return "baru"
            if _status_berubah:
                _status_berubah = False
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
                    return "5"
                elif huruf != "":
                    return huruf.lower()
            time.sleep(0.1)
    jawab = rt.baca_input("Pilih: ", fungsi_input)
    if jawab is None:
        return "5"
    return rp.rapikan_teks(jawab)


# Geser kursor pilihan pesan ke atas atau ke bawah.
def geser_pilihan(daftar_pesan, arah):
    global pilih_pesan
    if len(daftar_pesan) == 0:
        return
    pilih_pesan = pilih_pesan + arah
    if pilih_pesan < 0:
        pilih_pesan = 0
    if pilih_pesan >= len(daftar_pesan):
        pilih_pesan = len(daftar_pesan) - 1


# Susun teks daftar menu utama.
def teks_menu():
    teks = "1. Kirim pesan\n"
    teks = teks + "2. Riwayat (baca pesan lengkap)\n"
    teks = teks + "3. Status\n"
    teks = teks + "4. Balas pesan\n"
    teks = teks + "5. Keluar\n"
    teks = teks + "6. Cari pesan\n"
    return teks


# Susun tampilan layar utama ruang chat teks.
def teks_layar(daftar_pesan):
    sinkron_identitas(daftar_pesan)
    jumlah = len(daftar_pesan)

    teks = kepala("RUANG CHAT TEKS") + "\n"
    teks = teks + "Saya     : " + nama_saya + "\n"
    teks = teks + "Lawan    : " + nama_lawan + "\n"
    teks = teks + "Koneksi  : " + koneksi + "\n"
    if MENUNGGU_TUNANETRA:
        teks = teks + "Status   : menunggu tunanetra yang sedang mengirim pesan...\n"
    teks = teks + "\n"
    teks = teks + "Pesan (panah atas/bawah memilih pesan):\n"

    if jumlah == 0:
        teks = teks + "  (Belum ada pesan)\n"
        teks = teks + "Tekan Enter atau 1 untuk mulai mengirim pesan.\n\n"
        return teks

    awal = pilih_pesan - BATAS_LAYAR_PESAN + 1
    if awal < 0:
        awal = 0
    if awal + BATAS_LAYAR_PESAN > jumlah:
        awal = jumlah - BATAS_LAYAR_PESAN
    if awal < 0:
        awal = 0
    akhir = awal + BATAS_LAYAR_PESAN
    if akhir > jumlah:
        akhir = jumlah

    for i in range(awal, akhir):
        p = daftar_pesan[i]
        tanda = ">" if i == pilih_pesan else " "
        if isinstance(p, dict):
            pengirim = p.get("pengirim", nama_saya if p.get("keluar") else nama_lawan)
            isi = p.get("teks", "")
            teks = teks + "%s %2d. %s: %s\n" % (tanda, i + 1, pengirim, potong(isi, LEBAR - 20))
            if p.get("balas", "") != "":
                no_balas = cari_nomor_balasan(daftar_pesan, p, i)
                label_balas = "Membalas pesan " + str(no_balas) if no_balas > 0 else "Membalas"
                teks = teks + "        %s: %s\n" % (label_balas, potong(p["balas"], LEBAR - 26))
        else:
            teks = teks + "%s %s\n" % (tanda, potong(rt.format_pesan(p, i + 1), LEBAR - 4))

    teks = teks + "\n"
    p_pilih = daftar_pesan[pilih_pesan]
    if isinstance(p_pilih, dict):
        pengirim_pilih = p_pilih.get("pengirim", nama_saya if p_pilih.get("keluar") else nama_lawan)
        isi_pilih = p_pilih.get("teks", "")
        teks = teks + "Pesan terpilih: %d. %s: %s\n" % (pilih_pesan + 1, pengirim_pilih, potong(isi_pilih, LEBAR - 22))
    else:
        teks = teks + "Pesan terpilih: %s\n" % potong(rt.format_pesan(p_pilih, pilih_pesan + 1), LEBAR - 18)

    teks = teks + "Tekan Enter untuk membalas pesan terpilih.\n\n"
    return teks


# Render ulang seluruh layar utama di thread utama.
def render_layar_utama(daftar_pesan, fungsi_cetak=print):
    bersihkan()
    fungsi_cetak(teks_layar(daftar_pesan) + teks_menu())


# Callback dari thread penerima di main.py; cukup pastikan pesan tercatat dan kursor pindah ke terbaru.
def tampilkan_pesan(item, nomor=None, fungsi_tts=None, fungsi_cetak=print):
    global pilih_pesan
    if isinstance(item, dict):
        sudah_ada = False
        for p in daftar_pesan_aktif:
            if p is item:
                sudah_ada = True
                break
        if not sudah_ada:
            daftar_pesan_aktif.append(item)
    if len(daftar_pesan_aktif) > 0:
        pilih_pesan = len(daftar_pesan_aktif) - 1


# Tampilkan satu pesan secara penuh agar pesan panjang terbaca utuh.
def tampilkan_detail_pesan(daftar_pesan, indeks, fungsi_input=input, fungsi_cetak=print):
    p = daftar_pesan[indeks]
    nomor = indeks + 1
    while True:
        bersihkan()
        teks = kepala("DETAIL PESAN") + "\n"
        if isinstance(p, dict):
            pengirim = p.get("pengirim", nama_saya if p.get("keluar") else nama_lawan)
            teks = teks + "Nomor    : " + str(nomor) + "\n"
            teks = teks + "Pengirim : " + pengirim + "\n"
            if p.get("balas", "") != "":
                no_balas = cari_nomor_balasan(daftar_pesan, p, indeks)
                label_balas = "Pesan " + str(no_balas) if no_balas > 0 else "Pesan sebelumnya"
                teks = teks + "Membalas : (" + label_balas + ") " + p["balas"] + "\n"
            teks = teks + "\nIsi Pesan Lengkap:\n" + GARIS + "\n"
            for baris in rapi(p.get("teks", ""), LEBAR - 4).split("\n"):
                teks = teks + "  " + baris + "\n"
            teks = teks + GARIS + "\n"
        else:
            teks = teks + rapi(rt.format_pesan(p, nomor), LEBAR - 4) + "\n"

        teks = teks + "\n1. Balas pesan ini\n2. Kembali ke riwayat\n"
        fungsi_cetak(teks)
        pilih = rp.rapikan_teks(rt.baca_input("Pilih: ", fungsi_input))
        if pilih == "1":
            return "balas"
        if pilih == "2" or pilih == "" or pilih == "0":
            return "kembali"


# Tampilkan daftar riwayat pesan dan buka detail penuh berdasarkan nomor pilihan.
def tampilkan_riwayat(daftar_pesan, batas=BATAS_RIWAYAT, fungsi_cetak=print,
                      jeda=True, fungsi_input=input, fungsi_kirim=None):
    data = rp.ambil_riwayat(daftar_pesan, batas)
    if len(data) == 0:
        bersihkan()
        fungsi_cetak(kepala("RIWAYAT PESAN") + "\n  (Riwayat masih kosong)\n\n")
        if jeda:
            rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
        return []

    nomor_awal = len(daftar_pesan) - len(data) + 1
    nomor_akhir = len(daftar_pesan)

    while True:
        bersihkan()
        teks = kepala("RIWAYAT PESAN") + "\n"
        for posisi in range(len(data)):
            p = data[posisi]
            indeks_asli = len(daftar_pesan) - len(data) + posisi
            nomor = indeks_asli + 1
            if isinstance(p, dict):
                pengirim = p.get("pengirim", nama_saya if p.get("keluar") else nama_lawan)
                isi = p.get("teks", "")
                teks = teks + "%2d. %s: %s\n" % (nomor, pengirim, potong(isi, LEBAR - 18))
                if p.get("balas", "") != "":
                    no_balas = cari_nomor_balasan(daftar_pesan, p, indeks_asli)
                    label_balas = "Membalas pesan " + str(no_balas) if no_balas > 0 else "Membalas"
                    teks = teks + "      %s: %s\n" % (label_balas, potong(p["balas"], LEBAR - 24))
            else:
                teks = teks + "  " + potong(rt.format_pesan(p, nomor), LEBAR - 4) + "\n"

        teks = teks + "\n"
        fungsi_cetak(teks)
        if not jeda:
            return data

        prompt = "Ketik nomor pesan (%d-%d) untuk baca penuh, atau 0 kembali: " % (nomor_awal, nomor_akhir)
        jawab = rp.rapikan_teks(rt.baca_input(prompt, fungsi_input))
        if jawab == "" or jawab == "0":
            return data
        if adalah_angka(jawab):
            nomor_pilih = int(jawab)
            if nomor_awal <= nomor_pilih <= nomor_akhir:
                aksi = tampilkan_detail_pesan(daftar_pesan, nomor_pilih - 1, fungsi_input, fungsi_cetak)
                if aksi == "balas":
                    kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak, indeks_balas=nomor_pilih - 1)
                    data = rp.ambil_riwayat(daftar_pesan, batas)
                    nomor_awal = len(daftar_pesan) - len(data) + 1
                    nomor_akhir = len(daftar_pesan)


# Cari pesan lewat kata kunci (linear search), lalu buka detailnya.
def cari_riwayat(daftar_pesan, fungsi_kirim=None, fungsi_input=input, fungsi_cetak=print):
    kata = rp.rapikan_teks(rt.baca_input("Kata yang dicari (kosongkan untuk batal): ", fungsi_input))
    if kata == "":
        return
    catatan = ""
    while True:
        hasil = rp.cari_pesan(daftar_pesan, kata)
        bersihkan()
        teks = kepala("CARI PESAN") + "\n"
        teks = teks + 'Kata kunci : "' + kata + '"\n\n'
        if len(hasil) == 0:
            teks = teks + "  (Tidak ada pesan yang cocok)\n"
            fungsi_cetak(teks)
            rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
            return
        for indeks in hasil:
            p = daftar_pesan[indeks]
            pengirim = p.get("pengirim", nama_saya if p.get("keluar") else nama_lawan)
            teks = teks + "%2d. %s: %s\n" % (indeks + 1, pengirim, potong(p.get("teks", ""), LEBAR - 18))
        teks = teks + "\nDitemukan %d pesan.\n" % len(hasil)
        if catatan != "":
            teks = teks + catatan + "\n"
        fungsi_cetak(teks)

        catatan = ""
        jawab = rp.rapikan_teks(rt.baca_input("Ketik nomor pesan untuk baca penuh, atau 0 kembali: ", fungsi_input))
        if jawab == "" or jawab == "0":
            return
        if adalah_angka(jawab) and (int(jawab) - 1) in hasil:
            nomor = int(jawab)
            aksi = tampilkan_detail_pesan(daftar_pesan, nomor - 1, fungsi_input, fungsi_cetak)
            if aksi == "balas":
                kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak, indeks_balas=nomor - 1)
        else:
            catatan = "Nomor tidak ada di hasil pencarian."


# Kirim pesan baru atau balasan dengan penyimpanan draf bila gagal terkirim.
def kirim_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input,
                fungsi_cetak=print, indeks_balas=-1):
    global pilih_pesan, draf_pesan
    if sedang_menunggu(fungsi_cetak):
        return None
    teks_target = ""
    nomor_target = 0
    if 0 <= indeks_balas < len(daftar_pesan):
        target = daftar_pesan[indeks_balas]
        nomor_target = indeks_balas + 1
        if isinstance(target, dict):
            pengirim_target = target.get("pengirim", nama_lawan)
            teks_target = target.get("teks", "")
            fungsi_cetak("Membalas pesan %d dari %s: %s" % (nomor_target, pengirim_target, potong(teks_target, LEBAR - 26)))
        else:
            teks_target = str(target)
            fungsi_cetak("Membalas pesan %d: %s" % (nomor_target, potong(teks_target, LEBAR - 20)))

    while True:
        if draf_pesan != "":
            fungsi_cetak("Draf tersimpan: " + draf_pesan)
            pilih_draf = rp.rapikan_teks(rt.baca_input("[1] Kirim draf  [2] Ketik baru  [0] Batal: ", fungsi_input))
            if pilih_draf == "0":
                return None
            elif pilih_draf == "1":
                teks = draf_pesan
            else:
                draf_pesan = ""
                continue
        else:
            teks = rt.baca_input("Ketik pesan (kosongkan/Ctrl+C untuk batal): ", fungsi_input)
            if teks is None:
                return None
            teks = rp.rapikan_teks(teks)
            if teks == "":
                return None

        draf_pesan = teks
        if sedang_menunggu(fungsi_cetak):
            fungsi_cetak("Pesan disimpan sebagai draf. Silakan kirim setelah tunanetra selesai.")
            return None
        berhasil, pesan = rt.kirim_lewat_callback(fungsi_kirim, teks, teks_target, "Pesan")
        if not berhasil:
            fungsi_cetak(rapi(pesan, LEBAR - 2))
            coba = rp.rapikan_teks(rt.baca_input("Gagal mengirim. Ketik 1 untuk coba lagi, atau 0 untuk batal: ", fungsi_input))
            if coba == "1":
                continue
            return None

        item = rp.simpan_pesan_keluar(daftar_pesan, teks)
        if item is None:
            fungsi_cetak("Pesan terkirim, tetapi gagal dicatat.")
            rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
            return None

        if isinstance(item, dict):
            if nama_saya != "Anda":
                item["pengirim"] = nama_saya
            if teks_target != "":
                item["balas"] = teks_target
                item["balas_no"] = nomor_target

        draf_pesan = ""
        pilih_pesan = len(daftar_pesan) - 1
        return item


# Pilih nomor pesan dari daftar riwayat yang ditampilkan lalu kirim balasan.
def balas_pesan(daftar_pesan, fungsi_kirim=None, fungsi_input=input, fungsi_cetak=print):
    if sedang_menunggu(fungsi_cetak):
        return None
    data = tampilkan_riwayat(daftar_pesan, BATAS_RIWAYAT, fungsi_cetak, jeda=False)
    if len(data) == 0:
        rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
        return None

    nomor_awal = len(daftar_pesan) - len(data) + 1
    nomor_akhir = len(daftar_pesan)
    prompt = "Ketik nomor pesan (%d-%d) atau 0 batal: " % (nomor_awal, nomor_akhir)
    jawab = rp.rapikan_teks(rt.baca_input(prompt, fungsi_input))
    if jawab == "" or jawab == "0":
        return None

    if not adalah_angka(jawab):
        fungsi_cetak("Nomor pesan tidak valid.")
        rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
        return None

    nomor = int(jawab)
    if nomor < nomor_awal or nomor > nomor_akhir:
        fungsi_cetak("Nomor pesan harus antara %d sampai %d." % (nomor_awal, nomor_akhir))
        rt.baca_input("Tekan Enter untuk kembali...", fungsi_input)
        return None

    return kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak, indeks_balas=nomor - 1)


# Tampilkan layar status koneksi, audio, dan opsi scan ulang perangkat.
def buka_status(fungsi_cek_koneksi=None, fungsi_cek_tts=None, fungsi_cek_stt=None,
                fungsi_scan=None, fungsi_input=input, fungsi_cetak=print):
    global minta_scan
    catatan_aksi = ""
    while True:
        bersihkan()
        hasil = status.ambil_status(fungsi_cek_koneksi, fungsi_cek_tts, fungsi_cek_stt)
        info_status = status.format_status(hasil)

        teks = kepala("STATUS") + "\n"
        teks = teks + "Koneksi  : Terhubung dengan " + nama_lawan + " lewat " + koneksi + "\n"
        for baris in rapi(info_status, LEBAR - 2).split("\n"):
            teks = teks + baris + "\n"

        if catatan_aksi != "":
            teks = teks + "\n"
            for baris in rapi(catatan_aksi, LEBAR - 2).split("\n"):
                teks = teks + baris + "\n"

        teks = teks + "\n"
        teks = teks + "1. Cek sinyal / refresh status\n"
        teks = teks + "2. Scan ulang perangkat\n"
        teks = teks + "3. Kembali\n"
        fungsi_cetak(teks)

        pilih = rt.baca_input("Pilih: ", fungsi_input)
        if pilih is None:
            return
        pilih = rp.rapikan_teks(pilih)

        if rt.sama_salah_satu(pilih, ("1", "cek", "sinyal", "refresh")):
            hasil_baru = status.ambil_status(fungsi_cek_koneksi, fungsi_cek_tts, fungsi_cek_stt)
            catatan_aksi = "[Cek Sinyal] " + status.format_status(hasil_baru)
        elif rt.sama_salah_satu(pilih, ("2", "scan", "cari")):
            minta_scan = True
            return
        elif rt.sama_salah_satu(pilih, ("3", "kembali", "0", "")):
            return
        else:
            catatan_aksi = "Pilihan tidak tersedia. Ketik 1, 2, atau 3."


# Jalankan loop utama antarmuka chat teks tunarungu.
def jalankan_menu(daftar_pesan=None, fungsi_kirim=None, fungsi_cek_koneksi=None,
                  fungsi_cek_tts=None, fungsi_cek_stt=None, fungsi_tts=None,
                  fungsi_input=input, fungsi_cetak=print,
                  batas_riwayat=BATAS_RIWAYAT, fungsi_scan=None):
    global daftar_pesan_aktif, pilih_pesan, minta_scan
    minta_scan = False
    if daftar_pesan is None:
        daftar_pesan = daftar_pesan_aktif
    else:
        daftar_pesan_aktif = daftar_pesan

    if len(daftar_pesan) > 0:
        pilih_pesan = len(daftar_pesan) - 1
    else:
        pilih_pesan = 0

    sinkron_identitas(daftar_pesan, fungsi_cek_koneksi)

    while True:
        jumlah_awal = len(daftar_pesan)
        render_layar_utama(daftar_pesan, fungsi_cetak)

        if fungsi_input is input and msvcrt is not None and sys.stdin.isatty():
            fungsi_cetak("Pilih: ", end="", flush=True)

        # Ditampilkan di bawah menu, sama seperti di layar tunanetra.
        if LAWAN_KELUAR:
            fungsi_cetak("\n[!] Lawan bicara keluar.")

        pilihan = baca_aksi_menu(jumlah_awal, fungsi_input)

        if pilihan == "baru":
            continue
        elif pilihan == "atas":
            geser_pilihan(daftar_pesan, -1)
        elif pilihan == "bawah":
            geser_pilihan(daftar_pesan, 1)
        elif pilihan == "enter":
            if len(daftar_pesan) > 0:
                kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak, indeks_balas=pilih_pesan)
            else:
                kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("1", "kirim")):
            kirim_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("2", "riwayat")):
            tampilkan_riwayat(daftar_pesan, batas_riwayat, fungsi_cetak, jeda=True,
                              fungsi_input=fungsi_input, fungsi_kirim=fungsi_kirim)
        elif rt.sama_salah_satu(pilihan, ("3", "status")):
            buka_status(fungsi_cek_koneksi, fungsi_cek_tts, fungsi_cek_stt,
                        fungsi_scan, fungsi_input, fungsi_cetak)
            if minta_scan:
                break
        elif rt.sama_salah_satu(pilihan, ("4", "balas")):
            balas_pesan(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        elif rt.sama_salah_satu(pilihan, ("5", "keluar", "exit", "x")):
            break
        elif rt.sama_salah_satu(pilihan, ("6", "cari")):
            cari_riwayat(daftar_pesan, fungsi_kirim, fungsi_input, fungsi_cetak)
        else:
            fungsi_cetak("\nPilihan tidak dikenal. Gunakan panah atas/bawah atau ketik 1-6.")
            rt.baca_input("Tekan Enter untuk lanjut...", fungsi_input)

    bersihkan()
    fungsi_cetak("Menu chat ditutup.")


if __name__ == "__main__":
    jalankan_menu()
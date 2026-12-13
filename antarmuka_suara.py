# Modul: tampilan chat suara untuk pengguna tunanetra (bicara, hasil STT, konfirmasi, pesan masuk).
# Techstack: Python stdlib (os, sys, time); memakai modul suara_stt.py dan suara_tts.py
import os
import sys
import time

import suara_stt
import suara_tts

try:
    import msvcrt  # baca tombol langsung tanpa Enter (Windows)
except ImportError:
    msvcrt = None

# Warna layar sesuai desain: biru tua untuk tombol utama (hanya bila terminal menampilkan).
if sys.stdout.isatty():
    if os.name == "nt":
        os.system("")  # aktifkan warna di konsol Windows
    NAVY = "\033[48;2;23;66;82m"  # latar tombol utama
    PUTIH = "\033[1;37m"
    REDUP = "\033[2m"
    HIJAU = "\033[38;2;46;204;113m"
    TEPI = "\033[38;2;90;140;160m"  # garis tepi tombol utama
    RESET = "\033[0m"
else:
    NAVY = PUTIH = REDUP = HIJAU = TEPI = RESET = ""


# True bila terminal bisa menampilkan karakter tersebut.
def mendukung(karakter):
    if os.name == "nt" and sys.stdout.isatty():
        return True  # konsol Windows menulis Unicode langsung
    try:
        karakter.encode(sys.stdout.encoding or "utf-8")
        return True
    except Exception:
        return False


EMOJI = mendukung("💬")
KOTAK = mendukung("│")
BLOK = mendukung("█")

if KOTAK:
    KIRI_ATAS, KANAN_ATAS = "┌", "┐"
    KIRI_BAWAH, KANAN_BAWAH = "└", "┘"
    GARIS_MENDATAR, GARIS_TEGAK = "─", "│"
else:
    KIRI_ATAS, KANAN_ATAS = "+", "+"
    KIRI_BAWAH, KANAN_BAWAH = "+", "+"
    GARIS_MENDATAR, GARIS_TEGAK = "-", "|"

# Ikon layar: (emoji, pengganti bila terminal tidak mendukung emoji).
IKON = {
    "pc": ("💻", "PC"), "online": ("●", "*"), "sinyal": ("📶", "wifi"),
    "pesan": ("💬", "<"), "kirim": ("➤", ">"), "suara": ("🔊", "))"),
    "mic": ("🎤", "mic"), "ulang": ("↻", "R"), "riwayat": ("📜", "="),
    "info": ("ℹ", "i"), "batal": ("✕", "X"), "cari": ("🔍", "?"),
    "pilih": ("▸", ">"), "enter": ("↵", "Enter"),
}

# Array tombol tiap layar: [ikon, label, tombol pintas, nama aksi]
MENU_CHAT = [
    ["mic", "Bicara", "Enter", "bicara"],
    ["riwayat", "Riwayat", "R", "buka_riwayat"],
    ["info", "Status", "S", "buka_status"],
    ["batal", "Keluar", "Esc", "keluar"],
]
MENU_KONFIRMASI = [
    ["kirim", "Kirim", "Enter", "kirim_draf"],
    ["ulang", "Putar ulang", "P", "bacakan_draf"],
    ["mic", "Bicara lagi", "B", "bicara"],
    ["batal", "Batal", "Esc", "batal_draf"],
]
MENU_RIWAYAT = [
    ["mic", "Balas", "Enter", "balas_pesan"],
    ["ulang", "Baca pesan", "P", "baca_riwayat"],
    ["batal", "Kembali", "Esc", "kembali_chat"],
]
MENU_STATUS = [
    ["ulang", "Cek sinyal", "C", "cek_sinyal"],
    ["info", "Tes suara", "T", "tes_suara"],
    ["cari", "Cari perangkat", "F", "cari_perangkat"],
    ["batal", "Kembali", "Esc", "kembali_chat"],
]

# Pilihan tampilan layar, dari yang paling longgar sampai paling hemat ruang.
# Isinya (jarak antar kartu, pemisah baris, petunjuk bawah, tombol kotak) —
# dipakai bila terminal terlalu pendek supaya pesan dan baris suara tidak hilang.
TAMPILAN = [
    (True, True, True, True),
    (True, True, False, True),
    (False, True, True, True),
    (False, True, False, True),
    (False, False, True, True),
    (False, False, False, True),
    (True, True, True, False),
    (True, True, False, False),
    (False, True, True, False),
    (False, True, False, False),
    (False, False, True, False),
    (False, False, False, False),
]


# Ikon yang cocok dengan kemampulan terminal.
def ikon(kunci):
    if EMOJI:
        return IKON[kunci][0]
    return IKON[kunci][1]


# Lebar tampilan teks; emoji dihitung 2 kolom.
def lebar(teks):
    jumlah = 0
    for huruf in teks:
        if huruf in "💻💬🔊🎤📶":
            jumlah = jumlah + 2
        else:
            jumlah = jumlah + 1
    return jumlah


# Potong teks agar muat pada lebar yang tersedia.
def potong(teks, batas):
    hasil = ""
    for huruf in teks:
        if lebar(hasil + huruf) > batas:
            break
        hasil = hasil + huruf
    return hasil


# Ukuran terminal; bila gagal pakai 80 kolom x 30 baris.
def ukuran_terminal():
    try:
        uk = os.get_terminal_size()
        return uk.columns, uk.lines
    except Exception:
        return 80, 30


KOLOM, JUMLAH_BARIS = ukuran_terminal()
LEBAR = min(max(44, KOLOM - 1), 76)

# ---- Data program ----
nama_lawan = "Laptop Dimas"
koneksi = "Wi-Fi"
durasi_rekam = 5
BATAS_RIWAYAT = 10    # jumlah pesan riwayat yang dimuat paling banyak
pesan = []              # array berisi pesan (dictionary)
daftar_riwayat = []     # array pesan pada layar riwayat
layar = "chat"          # layar aktif: chat, rekam, konfirmasi, riwayat, status
draf = ""               # hasil STT yang akan dikirim
pilih_tombol = 0        # tombol yang sedang dipilih pada layar
pilih_pesan = 0         # pesan terpilih pada layar chat
pilih_riwayat = 0       # pesan terpilih pada layar riwayat
balas_ke = -1           # indeks pesan riwayat yang sedang dibalas (-1 = tidak)
teks_suara = ""         # teks terakhir yang dibacakan
berjalan = True
bingkai_lama = ""       # tampilan terakhir, supaya tidak digambar ulang

# ---- Fungsi dari modul lain (diisi main.py bila perlu) ----
fungsi_tts = suara_tts.ucapkan
fungsi_rekam = None
fungsi_stt = None
fungsi_kirim = None
fungsi_riwayat = None
fungsi_cek_sinyal = None
fungsi_cari = None


# Bacakan teks lewat suara (TTS) dan tampilkan pada baris suara.
def bicara(teks):
    global teks_suara
    if not teks:
        return
    teks_suara = teks
    if not sys.stdout.isatty():
        print("[Suara] " + teks)  # tanpa terminal: tulis saja biar kelihatan
    if fungsi_tts:
        try:
            fungsi_tts(teks)
        except Exception as err:
            print("[TTS]", err)


# Rekam suara lalu ubah menjadi teks (STT).
def dengar():
    global layar
    layar = "rekam"
    bicara("Silakan bicara.")  # beri tahu pengguna bahwa waktunya bicara
    tampilkan()
    hasil = ""
    try:
        if fungsi_rekam and fungsi_stt:
            audio = fungsi_rekam(durasi_rekam)
            hasil = (fungsi_stt(audio) or "").strip()
        else:
            hasil = (suara_stt.dengarkan() or "").strip()
    except Exception as err:
        print("[STT]", err)
    if not hasil:
        try:
            hasil = input("Ketik hasil bicara (simulasi): ").strip()
        except EOFError:
            hasil = ""
    return hasil


# Array tombol layar yang sedang aktif.
def menu_sekarang():
    if layar == "konfirmasi":
        return MENU_KONFIRMASI
    if layar == "riwayat":
        return MENU_RIWAYAT
    if layar == "status":
        return MENU_STATUS
    return MENU_CHAT


# Kartu kepala: nama lawan, status daring, dan jenis koneksi.
def baris_kepala():
    dlm = LEBAR - 2
    isi = "  " + ikon("pc") + " " + nama_lawan + "   " + ikon("online") + "   " + ikon("sinyal") + " " + koneksi
    isi = potong(isi, dlm)
    isi = isi + " " * (dlm - lebar(isi))
    isi = isi.replace(ikon("online"), HIJAU + ikon("online") + REDUP, 1)
    # Tiap baris ditutup RESET supaya warna tidak bocor ke baris berikutnya.
    return [
        REDUP + KIRI_ATAS + GARIS_MENDATAR * dlm + KANAN_ATAS + RESET,
        REDUP + GARIS_TEGAK + RESET + isi + REDUP + GARIS_TEGAK + RESET,
        REDUP + KIRI_BAWAH + GARIS_MENDATAR * dlm + KANAN_BAWAH + RESET,
    ]


# Satu kartu tombol; tombol terpilih memakai latar biru tua.
def kartu_tombol(label, tanda, utama):
    dlm = LEBAR - 2
    kiri = "  " + label  # tanpa simbol, sesuai permintaan
    kanan = tanda + " "
    isi = kiri + " " * max(1, dlm - lebar(kiri) - lebar(kanan)) + kanan
    isi = potong(isi, dlm)
    isi = isi + " " * (dlm - lebar(isi))
    if utama:
        tepi = NAVY + TEPI
        isi = NAVY + PUTIH + isi + RESET
    else:
        tepi = REDUP
        isi = isi + RESET
    return [
        tepi + KIRI_ATAS + GARIS_MENDATAR * dlm + KANAN_ATAS + RESET,
        tepi + GARIS_TEGAK + RESET + isi + tepi + GARIS_TEGAK + RESET,
        tepi + KIRI_BAWAH + GARIS_MENDATAR * dlm + KANAN_BAWAH + RESET,
    ]


# Semua kartu tombol layar aktif; jarak antar kartu bisa dimatikan bila terminal
# sempit, dan mode ringkas hanya menggambar baris tengah kartu (1 baris/tombol)
# supaya ruang untuk pesan dan baris suara tidak terpotong.
def baris_menu(jarak=True, kotak=True):
    baris = []
    menu = menu_sekarang()
    for i in range(len(menu)):
        if jarak and i > 0:
            baris.append("")
        kartu = kartu_tombol(menu[i][1], menu[i][2], i == pilih_tombol)
        if kotak:
            baris = baris + kartu
        else:
            baris.append(kartu[1])  # ringkas: hanya baris tengahnya
    return baris


# Ruang baris yang tersedia untuk isi layar (pesan/riwayat/status).
def ruang_isi(tampilan, jumlah_menu, jumlah_suara):
    jarak, pemisah, petunjuk, kotak = tampilan
    if kotak:
        if jarak:
            tinggi_menu = jumlah_menu * 4 - 1  # tiap kartu 3 baris + 1 baris jarak
        else:
            tinggi_menu = jumlah_menu * 3
    else:
        if jarak:
            tinggi_menu = jumlah_menu * 2 - 1  # ringkas: 1 baris + jarak
        else:
            tinggi_menu = jumlah_menu
    tetap = 3 + (3 if pemisah else 0) + jumlah_suara + (1 if petunjuk else 0)
    return JUMLAH_BARIS - tetap - tinggi_menu


# Baris isi layar sesuai mode, dipotong agar tidak membuat layar menumpuk.
def baris_isi(ruang):
    if ruang <= 0:
        return []
    if layar == "konfirmasi":
        isi = []
        if balas_ke >= 0 and balas_ke < len(daftar_riwayat):
            p = daftar_riwayat[balas_ke]
            isi.append(potong("  " + ikon("pilih") + " Balas ke " + p["pengirim"] + ": " + p["teks"], LEBAR))
        isi.append("  " + ikon("pesan") + " " + draf)
    elif layar == "rekam":
        isi = ["  " + ikon("mic") + " Merekam... " + str(durasi_rekam) + " detik. Silakan bicara."]
    elif layar == "riwayat":
        isi = baris_riwayat(ruang)  # jendela bergesar mengikuti pesan terpilih
    elif layar == "status":
        isi = baris_status()[:ruang]
    else:
        isi = baris_pesan(ruang)
    return isi[:ruang]


# Gelembung pesan; pesan terbaru paling bawah, penanda pada pesan terpilih.
def baris_pesan(batas):
    if len(pesan) == 0:
        return ["  (Belum ada pesan)"]
    baris = []
    mulai = max(0, len(pesan) - batas)
    for i in range(mulai, len(pesan)):
        if i == pilih_pesan:
            tanda = ikon("pilih")
        else:
            tanda = " "
        if pesan[i]["keluar"]:
            ikon_kirim = ikon("kirim")
        else:
            ikon_kirim = ikon("pesan")
        waktu = pesan[i]["waktu"]
        kiri = "  " + tanda + " " + ikon_kirim + " " + pesan[i]["teks"]
        sisa = LEBAR - lebar(kiri) - lebar(waktu)
        if sisa >= 3:
            baris.append(kiri + " " * sisa + waktu)
        else:
            baris.append(potong(kiri, LEBAR - lebar(waktu) - 2) + "  " + waktu)
    return baris


# Daftar riwayat dengan penanda pada pesan terpilih (dibatasi ruang layar).
def baris_riwayat(ruang):
    if len(daftar_riwayat) == 0:
        return ["  (Riwayat kosong)"]
    # Geser jendela daftar supaya pesan terpilih selalu terlihat.
    mulai = max(0, min(pilih_riwayat + 1 - ruang, len(daftar_riwayat) - ruang))
    baris = []
    for i in range(mulai, len(daftar_riwayat)):
        if i == pilih_riwayat:
            tanda = ikon("pilih")
        else:
            tanda = " "
        kiri = "  " + tanda + " #" + str(i + 1) + " " + daftar_riwayat[i]["pengirim"] + ": " + daftar_riwayat[i]["teks"]
        baris.append(potong(kiri, LEBAR))
    return baris[:ruang]


# Status koneksi, suara (TTS), dan mikrofon (STT).
def baris_status():
    if suara_tts.cek_status():
        tts = "TTS siap"
    else:
        tts = "TTS tidak tersedia"
    if suara_stt.cek_status():
        stt = "STT siap"
    else:
        stt = "STT tidak tersedia"
    return [
        "  Koneksi : Terhubung dengan " + nama_lawan + " lewat " + koneksi,
        "  Suara     : " + tts,
        "  Mikrofon  : " + stt,
    ]


# Baris suara: teks yang dibacakan beserta bilah suaranya.
def baris_suara():
    if teks_suara == "":
        return []
    if BLOK:
        bilah = "█" * 30
    else:
        bilah = "#" * 30
    teks = potong(teks_suara, LEBAR - 36)
    return ["  " + ikon("suara") + " " + teks + " " + bilah]


# Pilih tampilan yang masih muat di tinggi terminal.
# Urutan prioritas: tombol kotak (sesuai Figma) asal isi layar terbaca,
# lalu tombol ringkas supaya pesan dan baris suara tidak hilang sama sekali.
def pilih_tampilan(menu, suara):
    muat = []  # semua tampilan yang masih muat, dari yang paling longgar
    for coba in TAMPILAN:
        ruang = ruang_isi(coba, len(menu), len(suara))
        if ruang >= 1:
            muat.append((coba, ruang))
    for coba, ruang in muat:  # 1) kotak penuh, isi minimal 2 baris
        if coba[3] and ruang >= 2:
            return coba, suara, ruang
    for coba, ruang in muat:  # 2) ringkas, isi minimal 3 baris
        if not coba[3] and ruang >= 3:
            return coba, suara, ruang
    if muat:  # 3) sisa ruang sangat sedikit: pakai yang paling longgar
        return muat[0][0], suara, muat[0][1]
    if suara:  # 4) terminal sangat pendek: baris suara dikorbankan dulu
        return pilih_tampilan(menu, [])
    return TAMPILAN[-1], [], ruang_isi(TAMPILAN[-1], len(menu), 0)


# Susun seluruh baris layar: kepala, isi, suara, tombol, dan petunjuk.
def susun_layar():
    menu = menu_sekarang()
    tampilan, suara, ruang = pilih_tampilan(menu, baris_suara())
    jarak, pemisah, petunjuk, kotak = tampilan
    baris = baris_kepala()
    if pemisah:
        baris.append("")
    baris = baris + baris_isi(ruang)
    if pemisah:
        baris.append("")
    baris = baris + suara
    if pemisah:
        baris.append("")
    baris = baris + baris_menu(jarak, kotak)
    if petunjuk:
        baris.append("  " + ikon("enter") + " panah atas/bawah memilih tombol")
    return "\n".join(baris)


# Bersihkan layar lama sebelum menggambar ulang.
def bersihkan_layar():
    if os.name == "nt" and not os.environ.get("TERM"):
        os.system("cls")  # cmd / PowerShell
    else:
        print("\033[2J\033[H", end="")  # Git Bash / Linux / macOS memakai ANSI


# Gambar layar; hanya bila tampilan berubah supaya tidak dicetak berulang.
def tampilkan():
    global bingkai_lama
    gambar = susun_layar()
    if gambar == bingkai_lama:
        return
    pertama = bingkai_lama == ""
    bingkai_lama = gambar
    if sys.stdout.isatty():
        bersihkan_layar()  # terminal: selalu hanya satu layar yang terlihat
        print(gambar)
    elif pertama:
        # Tanpa terminal (IDE / output diarahkan ke file): gambar cukup sekali.
        print(gambar)
        print("[Info] Jalankan lewat terminal supaya tampilan bisa diperbarui.")


# Baca satu tombol; di Windows langsung tanpa Enter.
def baca_tombol():
    if msvcrt is not None and sys.stdin.isatty():
        batas = time.time() + 0.2
        while time.time() < batas:
            if msvcrt.kbhit():
                return baca_langsung()
            time.sleep(0.05)
        return ""
    try:
        teks = input("Pilih: ").strip().lower()
    except EOFError:
        return "esc"
    if teks == "" or teks == "enter":
        return "enter"
    if teks == "esc" or teks == "escape":
        return "esc"
    if teks == "up" or teks == "atas":
        return "up"
    if teks == "down" or teks == "bawah":
        return "down"
    return teks


# Baca satu tombol yang ditekan di Windows.
def baca_langsung():
    tombol = msvcrt.getch()
    if tombol == b"\r" or tombol == b"\n":
        return "enter"
    if tombol == b"\x1b":
        return "esc"
    if tombol == b"\x00" or tombol == b"\xe0":
        arah = msvcrt.getch()
        if arah == b"H":
            return "up"
        if arah == b"P":
            return "down"
        return ""
    return tombol.decode("utf-8", errors="ignore").lower()


# Cari nama aksi dari tombol (pencarian linear pada array menu).
def cari_aksi(menu, tombol):
    if tombol == "enter":
        return menu[pilih_tombol][3]
    for i in range(len(menu)):
        if menu[i][2].lower() == tombol.lower():
            return menu[i][3]
    return ""


# Arahkan tombol yang ditekan ke aksi sesuai layar aktif.
def tangani(tombol):
    global pilih_tombol, pilih_pesan, pilih_riwayat
    if layar == "rekam":
        return
    menu = menu_sekarang()
    if tombol == "up" or tombol == "down":
        if tombol == "up":
            langkah = -1
        else:
            langkah = 1
        if layar == "riwayat":
            pilih_riwayat = max(0, min(len(daftar_riwayat) - 1, pilih_riwayat + langkah))
        else:
            pilih_tombol = (pilih_tombol + langkah) % len(menu)
        return
    aksi = cari_aksi(menu, tombol)
    if aksi == "" and layar == "chat" and (tombol == "b" or tombol == "m"):
        aksi = "bicara"
    if aksi != "":
        jalankan_aksi(aksi)


# Jalankan satu aksi (kondisional pada nama aksinya).
def jalankan_aksi(aksi):
    global layar, draf, berjalan, daftar_riwayat, pilih_riwayat, pilih_tombol, balas_ke
    if aksi == "bicara":
        balas_ke = -1  # pesan biasa, bukan balasan
        hasil = dengar()
        if hasil:
            draf = hasil
            layar = "konfirmasi"
            pilih_tombol = 0
            bicara("Hasilnya: " + hasil)
        else:
            layar = "chat"
            bicara("Tidak ada suara terdengar. Coba lagi.")
    elif aksi == "bacakan_draf":
        if draf == "":
            bicara("Belum ada hasil.")
        else:
            bicara(draf)
    elif aksi == "bacakan_pesan":
        bacakan_pesan_aktif()
    elif aksi == "kirim_draf":
        kirim_draf()
    elif aksi == "batal_draf":
        draf = ""
        balas_ke = -1
        layar = "chat"
        pilih_tombol = 0
        bicara("Dibatalkan.")
    elif aksi == "balas_pesan":
        balas_pesan()
    elif aksi == "buka_riwayat":
        buka_riwayat()
    elif aksi == "buka_status":
        layar = "status"
        pilih_tombol = 0
        bicara("Status koneksi " + nama_lawan + " lewat " + koneksi)
    elif aksi == "baca_riwayat":
        baca_riwayat_terpilih()
    elif aksi == "kembali_chat":
        balas_ke = -1
        layar = "chat"
        pilih_tombol = 0
        bicara("Kembali ke chat.")
    elif aksi == "cek_sinyal":
        cek_sinyal()
    elif aksi == "tes_suara":
        bicara("Tes suara berhasil. Pembaca pesan aktif.")
    elif aksi == "cari_perangkat":
        cari_perangkat()
    elif aksi == "keluar":
        berjalan = False


# Kirim draf lewat fungsi jaringan lalu simpan sebagai pesan keluar.
def kirim_draf():
    global draf, layar, pilih_pesan, pilih_tombol, balas_ke
    berhasil = True
    if fungsi_kirim:
        try:
            berhasil = fungsi_kirim(draf, "") == True
        except Exception as err:
            print("[Kirim]", err)
            berhasil = False
    if not berhasil:
        bicara("Gagal mengirim pesan.")
        return
    baru = {"pengirim": "Anda", "teks": draf, "waktu": time.strftime("%H:%M"), "keluar": True}
    membalas = balas_ke >= 0 and balas_ke < len(daftar_riwayat)
    if membalas:
        baru["balas"] = daftar_riwayat[balas_ke]["pengirim"]  # catat pesan yang dibalas
    pesan.append(baru)
    pilih_pesan = len(pesan) - 1
    draf = ""
    balas_ke = -1
    layar = "chat"
    pilih_tombol = 0
    if membalas:
        bicara("Balasan terkirim.")
    else:
        bicara("Pesan terkirim.")


# Bacakan pesan yang sedang dipilih pada layar chat.
def bacakan_pesan_aktif():
    if len(pesan) == 0:
        bicara("Belum ada pesan.")
        return
    p = pesan[pilih_pesan]
    if p["keluar"]:
        awalan = "Pesan keluar"
    else:
        awalan = "Pesan dari " + p["pengirim"]
    bicara(awalan + ": " + p["teks"])


# Urutkan array pesan berdasarkan waktu (bubble sort).
def urutkan_waktu(array):
    for i in range(len(array)):
        for j in range(len(array) - 1 - i):
            if array[j]["waktu"] > array[j + 1]["waktu"]:
                array[j], array[j + 1] = array[j + 1], array[j]
    return array


# Ambil riwayat dari modul lain (atau pakai pesan), urutkan, lalu tampilkan.
# Riwayat dibatasi BATAS_RIWAYAT (10) pesan terakhir supaya tidak menumpuk.
def buka_riwayat():
    global daftar_riwayat, pilih_riwayat, layar, pilih_tombol, balas_ke
    data = []
    if fungsi_riwayat:
        try:
            data = fungsi_riwayat(BATAS_RIWAYAT)
        except Exception as err:
            print("[Riwayat]", err)
    if not isinstance(data, list) or len(data) == 0:
        data = pesan[-BATAS_RIWAYAT:]
    daftar_riwayat = urutkan_waktu(list(data))
    if len(daftar_riwayat) > BATAS_RIWAYAT:  # saring: hanya 10 pesan terakhir
        daftar_riwayat = daftar_riwayat[-BATAS_RIWAYAT:]
    balas_ke = -1
    pilih_riwayat = max(0, len(daftar_riwayat) - 1)
    layar = "riwayat"
    pilih_tombol = 0
    baca_riwayat_terpilih()


# Bacakan pesan riwayat yang sedang dipilih.
def baca_riwayat_terpilih():
    if len(daftar_riwayat) == 0:
        bicara("Riwayat masih kosong.")
        return
    p = daftar_riwayat[pilih_riwayat]
    bicara(p["pengirim"] + " berkata: " + p["teks"])


# Rekam balasan untuk pesan terpilih pada layar riwayat.
def balas_pesan():
    global balas_ke, layar, draf, pilih_tombol
    if len(daftar_riwayat) == 0:
        bicara("Riwayat masih kosong.")
        return
    balas_ke = pilih_riwayat
    hasil = dengar()
    if hasil:
        draf = hasil
        layar = "konfirmasi"
        pilih_tombol = 0
        bicara("Membalas " + daftar_riwayat[balas_ke]["pengirim"] + ": " + hasil)
    else:
        layar = "riwayat"
        pilih_tombol = 0
        bicara("Tidak ada suara terdengar. Coba lagi.")


# Minta fungsi jaringan memeriksa sinyal lalu bacakan hasilnya.
def cek_sinyal():
    if fungsi_cek_sinyal:
        try:
            hasil = fungsi_cek_sinyal()
        except Exception as err:
            hasil = "Gagal cek sinyal: " + str(err)
    else:
        hasil = "Terhubung dengan " + nama_lawan + " lewat " + koneksi
    bicara("Hasil cek sinyal: " + hasil)


# Cari perangkat di jaringan lokal lalu umumkan hasilnya.
def cari_perangkat():
    bicara("Mencari perangkat di jaringan lokal...")
    if not fungsi_cari:
        bicara("Pencarian perangkat dipegang modul jaringan.")
        return
    try:
        daftar = fungsi_cari()
    except Exception as err:
        bicara("Gagal mencari perangkat: " + str(err))
        return
    if daftar:
        bicara("Ditemukan: " + ", ".join(str(x) for x in daftar))
    else:
        bicara("Tidak ada perangkat ditemukan.")


# Simpan pesan masuk lalu bacakan lewat suara (dipanggil main.py).
def terima_pesan(pengirim, teks, waktu=""):
    global pilih_pesan
    if not waktu:
        waktu = time.strftime("%H:%M")
    pesan.append({"pengirim": pengirim, "teks": teks, "waktu": waktu, "keluar": False})
    pilih_pesan = len(pesan) - 1
    bicara("Pesan baru dari " + pengirim + ": " + teks)


# Loop utama: gambar layar, baca tombol, lalu jalankan aksinya.
def jalankan():
    global berjalan
    bicara("Chat siap. Enter bicara, R riwayat, S status, Esc keluar.")
    while berjalan:
        tampilkan()
        tombol = baca_tombol()
        if tombol != "":
            tangani(tombol)
    print("BRIDGE ditutup.")


if __name__ == "__main__":
    pesan = [
        {"pengirim": "Laptop Dimas", "teks": "Halo, sudah sampai?", "waktu": "14:05", "keluar": False},
        {"pengirim": "Anda", "teks": "Sudah, terima kasih.", "waktu": "14:05", "keluar": True},
        {"pengirim": "Laptop Dimas", "teks": "Oke, saya turun.", "waktu": "14:12", "keluar": False},
    ]
    pilih_pesan = len(pesan) - 1
    jalankan()

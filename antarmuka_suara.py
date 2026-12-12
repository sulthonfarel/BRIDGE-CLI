# Modul: tampilan chat suara untuk pengguna tunanetra (bicara, hasil STT, konfirmasi, pesan masuk).
# Techstack: Python stdlib (sys, os, time, threading, shutil, unicodedata, select, ctypes); memakai suara_stt.py dan suara_tts.py
import os
import select
import shutil
import sys
import threading
import time
import unicodedata

import suara_stt
import suara_tts

termios = tty = None
if sys.platform.startswith("win"):
    import msvcrt
else:
    msvcrt = None
    try:
        import termios
        import tty
    except ImportError:
        pass


# Nyalakan warna ANSI di konsol Windows 10 ke atas.
def _aktifkan_ansi():
    if os.name != "nt":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        tangan = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(tangan, ctypes.byref(mode)):
            kernel32.SetConsoleMode(tangan, mode.value | 0x0004)
    except Exception:
        pass


# True bila terminal ini bisa menampilkan karakter tersebut.
def _boleh(karakter):
    enc = (sys.stdout.encoding or "utf-8").lower()
    if "utf" in enc:
        return True
    if sys.stdout.isatty() and os.name == "nt":
        return True  # konsol Windows menulis Unicode langsung
    try:
        karakter.encode(enc)
        return True
    except (UnicodeEncodeError, LookupError):
        return False


LAYAR_PENUH = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
if LAYAR_PENUH:
    _aktifkan_ansi()
    NAVY = "\033[48;2;23;66;82m"  # biru tua tombol utama (sesuai desain)
    PUTIH = "\033[1;37m"
    REDUP = "\033[2m"
    HIJAU = "\033[38;2;46;204;113m"
    WARNATEPI = "\033[38;2;90;140;160m"
    RESET = "\033[0m"
else:
    NAVY = PUTIH = REDUP = HIJAU = WARNATEPI = RESET = ""

EMOJI = _boleh("💬")
BLOK = _boleh("█")
if _boleh("│"):  # bingkai kartu memakai garis kotak bila terminal mendukung
    KIRI_ATAS, KANAN_ATAS, KIRI_BAWAH, KANAN_BAWAH, GARIS_MENYAMPUR, GARIS_TEGAK = "┌", "┐", "└", "┘", "─", "│"
else:
    KIRI_ATAS, KANAN_ATAS, KIRI_BAWAH, KANAN_BAWAH, GARIS_MENYAMPUR, GARIS_TEGAK = "+", "+", "+", "+", "-", "|"

IKON = {
    "pc": ("💻", "PC"), "online": ("●", "*"), "sinyal": ("📶", "wifi"),
    "pesan": ("💬", ">"), "kirim": ("➤", ">"), "suara": ("🔊", "))"),
    "mic": ("🎤", "mic"), "ulang": ("↻", "R"), "riwayat": ("📜", "="),
    "info": ("ℹ", "i"), "batal": ("✕", "X"), "cari": ("🔍", "?"),
    "pilih": ("▸", ">"), "enter": ("↵", "Enter"),
}

# Daftar tombol tiap layar: (ikon, label, tombol pintas, nama aksi).
MENU_CHAT = [
    ("mic", "Bicara", "Enter", "bicara"),
    ("ulang", "Putar ulang", "P", "bacakan_akhir"),
    ("riwayat", "Riwayat", "R", "buka_riwayat"),
    ("info", "Status", "S", "buka_status"),
    ("batal", "Keluar", "Esc", "keluar"),
]
MENU_KONFIRMASI = [
    ("kirim", "Kirim", "Enter", "kirim_draf"),
    ("ulang", "Putar ulang", "P", "putar_draf"),
    ("mic", "Bicara lagi", "B", "rekam_ulang"),
    ("batal", "Batal", "Esc", "batal_draf"),
]
MENU_RIWAYAT = [
    ("ulang", "Baca pesan", "Enter", "baca_riwayat"),
    ("batal", "Kembali", "Esc", "kembali_chat"),
]
MENU_STATUS = [
    ("ulang", "Cek sinyal", "C", "cek_sinyal"),
    ("info", "Tes suara", "T", "tes_suara"),
    ("cari", "Cari perangkat", "F", "cari_perangkat"),
    ("batal", "Kembali", "Esc", "kembali_chat"),
]


# Ikon sesuai kemampulan terminal (emoji atau pengganti ASCII).
def ikon(kunci):
    emoji, ascii_ = IKON[kunci]
    return emoji if EMOJI else ascii_


# Lebar tampilan teks (emoji dihitung 2 kolom).
def _panjang(teks):
    total = 0
    for ch in teks:
        total += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return total


# Potong teks agar tidak melebihi lebar maksimum.
def _potong(teks, maks):
    hasil = ""
    for ch in teks:
        if _panjang(hasil + ch) > maks:
            break
        hasil += ch
    return hasil


class AntarmukaSuara:
    """Layar chat suara: pesan masuk, rekam STT, konfirmasi kirim, dan pembaca TTS."""

    # Menyiapkan data perangkat, daftar pesan, dan fungsi dari modul lain (injeksi).
    def __init__(
        self,
        nama_lawan="Laptop Dimas",
        koneksi="Wi-Fi",
        durasi_rekam=5,
        pesan_awal=None,
        fungsi_rekam=None,
        fungsi_stt=None,
        fungsi_tts=None,
        fungsi_kirim=None,
        fungsi_riwayat=None,
        fungsi_cek_sinyal=None,
        fungsi_cari=None,
        bersihkan_layar=True,
    ):
        self.nama_lawan = nama_lawan
        self.koneksi = koneksi
        self.durasi_rekam = durasi_rekam
        self.pesan = list(pesan_awal or [])
        self.index_aktif = len(self.pesan) - 1 if self.pesan else 0
        self.berjalan = True

        self.fungsi_rekam = fungsi_rekam
        self.fungsi_stt = fungsi_stt
        self.fungsi_tts = suara_tts.ucapkan if fungsi_tts is None else fungsi_tts
        self.fungsi_kirim = fungsi_kirim
        self.fungsi_riwayat = fungsi_riwayat
        self.fungsi_cek_sinyal = fungsi_cek_sinyal
        self.fungsi_cari = fungsi_cari
        self.bersihkan_layar = bersihkan_layar and LAYAR_PENUH

        self._kunci = threading.Lock()
        self._layar = "chat"
        self._pilih_menu = 0
        self._pilih_pesan = max(0, len(self.pesan) - 1)
        self._draf = ""
        self._riwayat = []
        self._status_rekam = durasi_rekam
        self._info_sinyal = f"Terhubung dengan {nama_lawan} lewat {koneksi}"
        self._bicara_teks = ""
        self._bicara_mulai = 0.0
        self._bicara_durasi = 0.0
        self._bicara_selesai = True
        self._bingkai_selesai = None
        self._pertama = True
        ukuran = shutil.get_terminal_size((80, 30))
        self.lebar = min(max(44, ukuran.columns - 1), 76)
        self.tinggi = max(20, ukuran.lines)

    # Bacaakan teks lewat TTS; progresnya tampil sebagai bilah suara di layar.
    def bicara(self, teks, tunggu=False):
        if not teks:
            return
        with self._kunci:
            self._bicara_teks = teks
            self._bicara_mulai = time.time()
            self._bicara_durasi = max(1.5, min(12.0, len(teks) / 14.0))
            self._bicara_selesai = False
            benang = threading.Thread(target=self._jalankan_tts, args=(teks,), daemon=True)
            benang.start()
        if tunggu:
            benang.join(self._bicara_durasi + 5)
        if not self.bersihkan_layar:
            print(f"[Suara] {teks}")

    # Jalankan fungsi TTS lalu tandai bila suara sudah selesai.
    def _jalankan_tts(self, teks):
        try:
            if self.fungsi_tts:
                self.fungsi_tts(teks)
        except Exception as err:
            print(f"[Info TTS] {err}")
        with self._kunci:
            self._bicara_selesai = True

    # Baca satu tombol tanpa perlu Enter; timeout dikembalikan sebagai string kosong.
    def ambil_tombol(self, info="Pilih: ", timeout=None):
        if msvcrt is not None and sys.stdin.isatty():
            if timeout is None:
                return self._baca_windows()
            batas = time.time() + timeout
            while time.time() < batas:
                if msvcrt.kbhit():
                    return self._baca_windows()
                time.sleep(0.05)
            return ""
        if termios is not None and sys.stdin.isatty():
            return self._baca_posix(timeout)
        try:
            teks = input(info).strip().lower()
        except EOFError:
            return "esc"
        if teks in ("", "enter"):
            return "enter"
        if teks in ("esc", "escape"):
            return "esc"
        if teks in ("w", "up", "atas"):
            return "up"
        if teks in ("s", "down", "bawah"):
            return "down"
        return teks

    # Baca satu tombol langsung di Windows (msvcrt).
    def _baca_windows(self):
        ch = msvcrt.getch()
        if ch in (b"\r", b"\n"):
            return "enter"
        if ch == b"\x1b":
            return "esc"
        if ch in (b"\x00", b"\xe0"):
            arah = msvcrt.getch()
            return {"H": "up", "P": "down"}.get(arah.decode("latin-1"), "")
        return ch.decode("utf-8", errors="ignore").lower()

    # Baca satu tombol langsung di Linux/macOS (termios + select untuk timeout).
    def _baca_posix(self, timeout):
        if timeout is not None:
            siap, _, _ = select.select([sys.stdin], [], [], timeout)
            if not siap:
                return ""
        fd = sys.stdin.fileno()
        lama = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch in ("\r", "\n"):
                return "enter"
            if ch == "\x1b":
                lanjut, _, _ = select.select([sys.stdin], [], [], 0.02)
                if not lanjut:
                    return "esc"
                sekuens = sys.stdin.read(2)
                if sekuens == "[A":
                    return "up"
                if sekuens == "[B":
                    return "down"
                return "esc"
            return ch.lower()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, lama)

    # Simpan pesan masuk lalu bacakan lewat suara.
    def terima_pesan(self, pengirim, teks, waktu=""):
        if not waktu:
            waktu = time.strftime("%H:%M")
        with self._kunci:
            self.pesan.append({"pengirim": pengirim, "teks": teks, "waktu": waktu, "keluar": False})
            self.index_aktif = len(self.pesan) - 1
            self._pilih_pesan = len(self.pesan) - 1
        self.tampilkan()
        self.bicara(f"Pesan baru dari {pengirim}: {teks}")

    # Daftar tombol layar yang sedang aktif.
    def _menu(self):
        if self._layar == "konfirmasi":
            return MENU_KONFIRMASI
        if self._layar == "riwayat":
            return MENU_RIWAYAT
        if self._layar == "status":
            return MENU_STATUS
        return MENU_CHAT

    # Ganti layar lalu kembalikan pilihan ke urutan pertama.
    def _set_layar(self, nama):
        self._layar = nama
        self._pilih_menu = 0

    # Kartu kepala: nama lawan, status daring, dan jenis koneksi.
    def _baris_kepala(self):
        dlm = self.lebar - 2
        polos = f"  {ikon('pc')} {self.nama_lawan}   {ikon('online')}   {ikon('sinyal')} {self.koneksi}"
        isi = _potong(polos, dlm) + " " * max(0, dlm - _panjang(_potong(polos, dlm)))
        isi = isi.replace(ikon("online"), f"{HIJAU}{ikon('online')}{REDUP}", 1)
        return [
            f"{REDUP}{KIRI_ATAS}{GARIS_MENYAMPUR * dlm}{KANAN_ATAS}{RESET}",
            f"{REDUP}{GARIS_TEGAK}{RESET}{isi}{REDUP}{GARIS_TEGAK}{RESET}",
            f"{REDUP}{KIRI_BAWAH}{GARIS_MENYAMPUR * dlm}{KANAN_BAWAH}{RESET}",
        ]

    # Satu tombol kartu; tombol terpilih memakai latar biru tua seperti desain.
    def _tombol(self, kunci, label, tanda, utama):
        dlm = self.lebar - 2
        kiri = f"  {ikon(kunci)}  {label}"
        kanan = f"{tanda} "
        ruang = (dlm - 2) - _panjang(kiri) - _panjang(kanan)
        isi = _potong(kiri + " " * max(1, ruang) + kanan, dlm - 2)
        isi += " " * max(0, (dlm - 2) - _panjang(isi))
        if utama:
            tepi = NAVY + WARNATEPI
            isi_warna = NAVY + PUTIH + isi + RESET
        else:
            tepi = REDUP
            isi_warna = isi + RESET
        return [
            f"{tepi}{KIRI_ATAS}{GARIS_MENYAMPUR * dlm}{KANAN_ATAS}{RESET}",
            f"{tepi}{GARIS_TEGAK}{RESET}{isi_warna}{tepi}{GARIS_TEGAK}{RESET}",
            f"{tepi}{KIRI_BAWAH}{GARIS_MENYAMPUR * dlm}{KANAN_BAWAH}{RESET}",
        ]

    # Tumpukan tombol layar aktif, tombol terpilih di urutan pertama bergaris terang.
    def _tumpukan_menu(self):
        baris = []
        for i, (kunci, label, tanda, _) in enumerate(self._menu()):
            if i:
                baris.append("")
            baris += self._tombol(kunci, label, tanda, utama=(i == self._pilih_menu))
        return baris

    # Gelembung pesan, pesan terbaru paling bawah, penanda pada pesan terakhir.
    def _baris_pesan(self):
        if not self.pesan:
            return ["  (Belum ada pesan)"]
        ambil = self.pesan[-self._batas:]
        mulai = len(self.pesan) - len(ambil)
        baris = []
        for i, p in enumerate(ambil):
            asli = mulai + i
            tanda = ikon("pilih") if asli == self.index_aktif else " "
            ikon_k = "kirim" if p.get("keluar") else "pesan"
            waktu = p.get("waktu", "")
            kiri = f"  {tanda} {ikon(ikon_k)} {p.get('teks', '')}"
            sisa = self.lebar - _panjang(kiri) - _panjang(waktu)
            if sisa >= 3:
                baris.append(kiri + " " * sisa + waktu)
            else:
                baris.append(_potong(kiri, max(10, self.lebar - _panjang(waktu) - 2)) + "  " + waktu)
        return baris

    # Daftar riwayat dengan penanda pada pesan terpilih.
    def _baris_riwayat(self):
        if not self._riwayat:
            return ["  (Riwayat kosong)"]
        baris = []
        for i, p in enumerate(self._riwayat):
            tanda = ikon("pilih") if i == self._pilih_pesan else " "
            kiri = f"  {tanda} #{i + 1} {p.get('pengirim', '')}: {p.get('teks', '')}"
            baris.append(_potong(kiri, self.lebar))
        return baris

    # Status koneksi, suara (TTS), dan mikrofon (STT).
    def _baris_status(self):
        tts = "TTS siap" if suara_tts.cek_status() else "TTS tidak tersedia"
        stt = "STT siap" if suara_stt.cek_status() else "STT tidak tersedia"
        return [
            f"  Koneksi : {self._info_sinyal}",
            f"  Suara     : {tts}",
            f"  Mikrofon  : {stt}",
        ]

    # Baris isi layar sesuai mode yang sedang aktif.
    def _baris_isi(self):
        if self._layar == "konfirmasi":
            return [f"  {ikon('pesan')} {self._draf}"]
        if self._layar == "rekam":
            return [f"  {ikon('mic')} Merekam... {self._status_rekam} detik lagi. Silakan bicara."]
        if self._layar == "riwayat":
            return self._baris_riwayat()
        if self._layar == "status":
            return self._baris_status()
        return self._baris_pesan()

    # Bilah progres ucapan; None bila sedang tidak bersuara.
    def _progres_bicara(self):
        if not self._bicara_mulai:
            return None
        progres = min(1.0, (time.time() - self._bicara_mulai) / self._bicara_durasi)
        if not self.bersihkan_layar:
            return 1.0  # mode tanpa layar penuh: bilah dicetak sekali lalu menghilang
        if progres >= 1.0 and self._bicara_selesai:
            self._bicara_mulai = 0.0
            return None
        return progres

    # Gambar bilah progres suara.
    def _bilah(self, progres):
        panjang = min(40, self.lebar - 14)
        penuh = int(panjang * progres)
        if BLOK:
            return "█" * penuh + "░" * (panjang - penuh)
        return "#" * penuh + "." * (panjang - penuh)

    # True bila teks ucapan sudah terlihat di layar sehingga tidak perlu diulang.
    def _sudah_tampil(self, teks):
        if not teks:
            return False
        kandidat = [self._draf]
        if self.pesan:
            kandidat.append(self.pesan[-1].get("teks", ""))
        return any(k and (k in teks or teks in k) for k in kandidat)

    # Baris suara: teks yang dibacakan beserta bilah progresnya.
    def _baris_suara(self, progres):
        if progres is None:
            return []
        bilah = self._bilah(progres)
        if self._sudah_tampil(self._bicara_teks):
            return [f"  {ikon('suara')} {bilah}"]
        teks = _potong(self._bicara_teks, max(8, self.lebar - _panjang(bilah) - 8))
        return [f"  {ikon('suara')} {teks} {bilah}"]

    # Susun seluruh baris layar: kepala, isi, suara, tombol, dan petunjuk.
    def _susun(self):
        kepala = self._baris_kepala()
        menu = self._tumpukan_menu()
        self._batas = max(1, min(8, self.tinggi - len(menu) - 12))
        isi = self._baris_isi()
        suara = self._baris_suara(self._progres_bicara())
        if self._layar == "riwayat":
            petunjuk = "panah atas/bawah memilih pesan"
        else:
            petunjuk = "panah atas/bawah memilih tombol"
        baris = kepala + [""] + isi + [""] + suara + [""] + menu
        baris.append(f"{REDUP}  {ikon('enter')} {petunjuk}{RESET}")
        return baris

    # Gambar ulang layar; dilewati bila tidak ada perubahan.
    def tampilkan(self, paksa=False):
        with self._kunci:
            gambar = "\n".join(self._susun())
            if gambar == self._bingkai_selesai and not paksa:
                return
            self._bingkai_selesai = gambar
            if self.bersihkan_layar:
                awal = "\033[2J\033[H" if self._pertama else "\033[H"
                sys.stdout.write(awal + gambar + "\n\033[J")
                sys.stdout.flush()
                self._pertama = False
            else:
                print(gambar)

    # Loop utama: gambar layar, baca tombol, lalu jalankan aksinya.
    def jalankan(self):
        self.tampilkan(paksa=True)
        self.bicara("Chat siap. Enter bicara, P putar ulang, R riwayat, S status, Esc keluar.")
        while self.berjalan:
            tombol = self.ambil_tombol(timeout=0.15)
            if tombol:
                self._tangani(tombol)
            self.tampilkan()
        self.bicara("BRIDGE ditutup.", tunggu=True)
        print("BRIDGE ditutup.")

    # Arahkan tombol yang ditekan ke aksi sesuai layar yang sedang aktif.
    def _tangani(self, tombol):
        if self._layar == "rekam":
            return
        menu = self._menu()
        if tombol in ("up", "down"):
            langkah = -1 if tombol == "up" else 1
            if self._layar == "riwayat":
                self._pilih_pesan = max(0, min(len(self._riwayat) - 1, self._pilih_pesan + langkah))
            else:
                self._pilih_menu = (self._pilih_menu + langkah) % len(menu)
            return
        aksi = self._cari_aksi(menu, tombol)
        if aksi is None and self._layar == "chat" and tombol in ("b", "m"):
            aksi = "bicara"  # pintasan lama: B/M untuk bicara
        if aksi:
            self._aksi(aksi)

    # Cari aksi dari tombol: Enter memakai pilihan, huruf sesuai pintasan tombol.
    def _cari_aksi(self, menu, tombol):
        if tombol == "enter":
            return menu[self._pilih_menu][3]
        for _, _, tanda, aksi in menu:
            if tanda.lower() == tombol.lower():
                return aksi
        return None

    # Jalankan satu aksi tombol.
    def _aksi(self, aksi):
        if aksi == "bicara":
            hasil = self._rekam_stt()
            if hasil:
                self._draf = hasil
                self._set_layar("konfirmasi")
                self.bicara(f"Hasilnya: {hasil}")
            else:
                self.bicara("Tidak ada suara terdengar. Coba lagi.")
        elif aksi == "rekam_ulang":
            hasil = self._rekam_stt()
            if hasil:
                self._draf = hasil
                self._set_layar("konfirmasi")
                self.bicara(f"Hasilnya: {hasil}")
            else:
                self.bicara("Tidak ada suara terdengar.")
        elif aksi == "putar_draf":
            self.bicara(self._draf or "Belum ada hasil.")
        elif aksi == "kirim_draf":
            self._kirim_draf()
        elif aksi == "batal_draf":
            self._draf = ""
            self._set_layar("chat")
            self.bicara("Dibatalkan.")
        elif aksi == "bacakan_akhir":
            self.bacakan_pesan_aktif()
        elif aksi == "buka_riwayat":
            self.buka_riwayat()
        elif aksi == "buka_status":
            self._set_layar("status")
            self.bicara(self._baris_status()[0].strip())
        elif aksi == "baca_riwayat":
            self.baca_riwayat_terpilih()
        elif aksi == "kembali_chat":
            self._set_layar("chat")
            self.bicara("Kembali ke chat.")
        elif aksi == "cek_sinyal":
            self.cek_sinyal()
        elif aksi == "tes_suara":
            self.bicara("Tes suara berhasil. Pembaca pesan aktif.")
        elif aksi == "cari_perangkat":
            self.cari_perangkat()
        elif aksi == "keluar":
            self.berjalan = False

    # Rekam beberapa detik lalu ubah suara menjadi teks (STT).
    def _rekam_stt(self):
        lama = self._layar
        self._set_layar("rekam")
        self._status_rekam = self.durasi_rekam
        self.tampilkan(paksa=True)
        selesai = threading.Event()

        def hitung():
            for sisa in range(self.durasi_rekam, 0, -1):
                if selesai.is_set():
                    return
                self._status_rekam = sisa
                self.tampilkan()
                time.sleep(1)

        threading.Thread(target=hitung, daemon=True).start()
        audio, hasil = None, ""
        try:
            if self.fungsi_rekam and self.fungsi_stt:
                try:
                    audio = self.fungsi_rekam(self.durasi_rekam)
                except Exception as err:
                    print(f"[Info Rekam] {err}")
                if audio is not None:
                    try:
                        hasil = (self.fungsi_stt(audio) or "").strip()
                    except Exception as err:
                        print(f"[Info STT] {err}")
            else:
                hasil = (suara_stt.dengarkan() or "").strip()
        finally:
            selesai.set()
        self._set_layar(lama)
        if not hasil:
            try:
                hasil = input("Ketik hasil bicara (simulasi): ").strip()
            except EOFError:
                hasil = ""
        return hasil

    # Kirim draf lewat fungsi jaringan lalu catat sebagai pesan keluar.
    def _kirim_draf(self):
        teks = self._draf
        berhasil = True
        if self.fungsi_kirim:
            try:
                berhasil = bool(self.fungsi_kirim(teks, ""))
            except Exception as err:
                print(f"[Info Kirim] {err}")
                berhasil = False
        if not berhasil:
            self.bicara("Gagal mengirim pesan.")
            return
        with self._kunci:
            self.pesan.append({"pengirim": "Anda", "teks": teks, "waktu": time.strftime("%H:%M"), "keluar": True})
            self.index_aktif = len(self.pesan) - 1
        self._draf = ""
        self._set_layar("chat")
        self.bicara("Pesan terkirim.")

    # Bacakan pesan yang sedang dipilih di layar chat.
    def bacakan_pesan_aktif(self):
        if not self.pesan:
            self.bicara("Belum ada pesan.")
            return
        p = self.pesan[self.index_aktif]
        awalan = "Pesan keluar" if p.get("keluar") else f"Pesan dari {p.get('pengirim', self.nama_lawan)}"
        self.bicara(f"{awalan}: {p.get('teks', '')}")

    # Buka layar riwayat (enam pesan terakhir) lalu bacakan yang terbaru.
    def buka_riwayat(self):
        data = []
        if self.fungsi_riwayat:
            try:
                hasil = self.fungsi_riwayat(6)
                if isinstance(hasil, list):
                    data = hasil[-6:]
            except Exception as err:
                print(f"[Info Riwayat] {err}")
        if not data:
            data = self.pesan[-6:]
        with self._kunci:
            self._riwayat = data
            self._pilih_pesan = max(0, len(data) - 1)
        self._set_layar("riwayat")
        self.baca_riwayat_terpilih()

    # Bacakan pesan riwayat yang sedang dipilih.
    def baca_riwayat_terpilih(self):
        if not self._riwayat:
            self.bicara("Riwayat masih kosong.")
            return
        p = self._riwayat[self._pilih_pesan]
        self.bicara(f"{p.get('pengirim', 'Pengguna')} berkata: {p.get('teks', '')}")

    # Minta fungsi jaringan memeriksa sinyal lalu bacakan hasilnya.
    def cek_sinyal(self):
        if self.fungsi_cek_sinyal:
            try:
                self._info_sinyal = self.fungsi_cek_sinyal()
            except Exception as err:
                self._info_sinyal = f"Gagal cek sinyal: {err}"
        self.bicara(f"Hasil cek sinyal: {self._info_sinyal}")

    # Cari ulang perangkat di jaringan lokal lalu umumkan hasilnya lewat suara.
    def cari_perangkat(self):
        self.bicara("Mencari perangkat di jaringan lokal...")
        if not self.fungsi_cari:
            self.bicara("Pencarian perangkat dipegang modul jaringan.")
            return []
        try:
            hasil = self.fungsi_cari()
        except Exception as err:
            self.bicara(f"Gagal mencari perangkat: {err}")
            return []
        daftar = hasil if isinstance(hasil, list) else ([hasil] if hasil else [])
        if daftar:
            self.bicara("Ditemukan: " + ", ".join(str(x) for x in daftar))
        else:
            self.bicara("Tidak ada perangkat ditemukan.")
        return daftar


if __name__ == "__main__":
    contoh = [
        {"pengirim": "Laptop Dimas", "teks": "Halo, sudah sampai?", "waktu": "14:05", "keluar": False},
        {"pengirim": "Anda", "teks": "Sudah, terima kasih.", "waktu": "14:05", "keluar": True},
        {"pengirim": "Laptop Dimas", "teks": "Oke, saya turun.", "waktu": "14:12", "keluar": False},
    ]
    AntarmukaSuara(pesan_awal=contoh).jalankan()

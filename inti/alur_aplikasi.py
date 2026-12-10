# Modul: alur aplikasi: pilih peran, scan perangkat, konfirmasi lanjutkan atau scan ulang, lalu chat.
# Techstack: Python stdlib (queue, sys, threading, time, uuid); memakai koneksi/penemuan_perangkat.py dan koneksi/sambungan_tcp.py

import queue
import sys
import threading
import time
import uuid

from koneksi import penemuan_perangkat, sambungan_tcp

PERAN = ("tunanetra", "tunarungu")
JEDA_ABAIKAN = 10  # detik: perangkat yang ditolak tidak dihubungi lagi selama ini
CARI, KONFIRMASI, CHAT = "cari", "konfirmasi", "chat"


# Bersihkan teks dari jaringan: buang karakter kontrol dan potong.
def bersihkan(teks, batas=500):
    return "".join(c for c in str(teks) if c.isprintable())[:batas]


class AlurAplikasi:
    # pilih_peran() mengembalikan "tunanetra"/"tunarungu"; buat_antarmuka(peran) mengembalikan antarmuka peran itu.
    def __init__(self, nama, port, pilih_peran, buat_antarmuka):
        self.nama = bersihkan(nama, 30) or "Pengguna"
        self.port = port
        self.pilih_peran = pilih_peran
        self.buat_antarmuka = buat_antarmuka
        self.id_saya = uuid.uuid4().hex[:8]
        self.antrean = queue.Queue()          # semua kejadian masuk lewat sini
        self.mencari = threading.Event()      # menyala = sedang scan
        self.state = CARI
        self.peran = self.ui = None
        self.sock = self.ip = self.nama_lawan = self.peran_lawan = None
        self.saya_lanjut = self.lawan_lanjut = False
        self.abaikan = {}                     # ip -> waktu sampai kapan diabaikan
        self.nomor = 0

    # Jalankan seluruh alur: pilih peran, scan, konfirmasi, chat, sampai pengguna keluar.
    def jalankan(self):
        self.peran = self.pilih_peran()
        if self.peran not in PERAN:
            raise ValueError(f"peran harus salah satu dari {PERAN}")
        self.ui = self.buat_antarmuka(self.peran)
        try:
            srv = sambungan_tcp.buka_server(self.port)
        except OSError as e:
            sys.exit(f"[!] Port {self.port} tidak bisa dipakai: {e}")
        sambungan_tcp.terima_sambungan(srv, self.antrean)
        penemuan_perangkat.mulai(self.nama, self.id_saya, self.port, self.mencari, self.antrean)
        self.ui.mulai(self.antrean)
        self._mulai_scan()
        try:
            while True:
                try:
                    ev = self.antrean.get(timeout=0.5)
                except queue.Empty:
                    continue
                if self._tangani(ev) == "keluar":
                    break
        except KeyboardInterrupt:
            pass
        self._tutup_sambungan()

    # Arahkan satu kejadian dari antrean ke penanganannya.
    def _tangani(self, ev):
        jenis = ev[0]
        if jenis == "fatal":
            sys.exit("[!] " + ev[1])
        elif jenis == "found":
            self._saat_ditemukan(*ev[1:])
        elif jenis == "incoming":
            self._saat_masuk(ev[1], ev[2])
        elif jenis == "net" and ev[1] is self.sock:
            self._saat_pesan(ev[2])
        elif jenis == "closed" and ev[1] is self.sock:
            self._saat_putus()
        elif jenis == "in":
            return self._saat_masukan(ev[1], ev[2] if len(ev) > 2 else "teks")

    # Mulai scan: nyalakan siaran dan pendengaran, beri tahu antarmuka.
    def _mulai_scan(self):
        self.state = CARI
        self.mencari.set()
        self.ui.mencari()

    # Tutup koneksi aktif kalau ada.
    def _tutup_sambungan(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass

    # Kembali ke scan; pesan=None berarti diam-diam (tanpa memberi tahu pengguna).
    def _cari_lagi(self, pesan, abaikan_peer=True, galat=False):
        self._tutup_sambungan()
        if abaikan_peer and self.ip:
            self.abaikan[self.ip] = time.time() + JEDA_ABAIKAN
        self.sock = self.ip = self.nama_lawan = self.peran_lawan = None
        self.saya_lanjut = self.lawan_lanjut = False
        self.state = CARI
        self.mencari.set()
        if pesan is not None:
            (self.ui.error if galat else self.ui.info)(pesan)
            self.ui.mencari()

    # Perangkat lain terdengar: hanya ID lebih kecil yang menyambung, agar tidak ada dua koneksi.
    def _saat_ditemukan(self, pid, nama, ip, port):
        if self.state != CARI or self.abaikan.get(ip, 0) > time.time():
            return
        if not (self.id_saya < pid):
            return
        sock = sambungan_tcp.hubungi(ip, port)
        if sock:
            self._sambung(sock, ip)

    # Ada yang menyambung ke kita: terima kalau sedang scan.
    def _saat_masuk(self, sock, ip):
        if self.state != CARI or self.abaikan.get(ip, 0) > time.time():
            sock.close()
        else:
            self._sambung(sock, ip)

    # Koneksi terbentuk: berhenti scan, mulai baca, kirim perkenalan berisi nama dan peran.
    def _sambung(self, sock, ip):
        self.mencari.clear()
        self.sock, self.ip = sock, ip
        self.state = KONFIRMASI
        sambungan_tcp.baca(sock, self.antrean)
        try:
            sambungan_tcp.kirim(sock, {"type": "hello", "name": self.nama, "peran": self.peran})
        except OSError:
            self._cari_lagi("Gagal berjabat tangan.", galat=True)

    # Tangani pesan dari lawan: perkenalan, lanjut, batal, atau chat.
    def _saat_pesan(self, m):
        tipe = m.get("type")
        if tipe == "hello" and self.state == KONFIRMASI and not self.nama_lawan:
            peran = bersihkan(m.get("peran", ""), 20)
            if peran not in PERAN or peran == self.peran:
                return self._cari_lagi(None)   # peran sama atau tidak dikenal: abaikan
            self.nama_lawan = bersihkan(m.get("name", "Lawan"), 30) or "Lawan"
            self.peran_lawan = peran
            self.ui.terhubung(self.nama_lawan, self.ip, peran)
        elif tipe == "lanjut" and self.state == KONFIRMASI and self.nama_lawan:
            self.lawan_lanjut = True
            if self.saya_lanjut:
                self._mulai_chat()
            else:
                self.ui.info(f"{self.nama_lawan} siap melanjutkan.")
        elif tipe == "batal" and self.state == KONFIRMASI and self.nama_lawan:
            self._cari_lagi(f"{self.nama_lawan} memilih scan ulang.")
        elif tipe == "msg" and self.state == CHAT:
            m["text"] = bersihkan(m.get("text", ""))
            m["time"] = bersihkan(m.get("time", ""), 8)
            self.ui.pesan_masuk(self.nama_lawan, m)

    # Koneksi putus: kembali ke scan.
    def _saat_putus(self):
        if self.state == CHAT:
            self._cari_lagi("Koneksi terputus.", abaikan_peer=False, galat=True)
        elif self.state == KONFIRMASI:
            self._cari_lagi("Koneksi terputus sebelum dilanjutkan.", galat=True)

    # Kedua sisi sudah Lanjutkan: masuk ke menu chat sesuai peran.
    def _mulai_chat(self):
        self.state = CHAT
        self.ui.chat_dimulai(self.nama_lawan)

    # Masukan pengguna: "l" lanjutkan, "s" scan ulang, "/keluar", selain itu pesan chat.
    def _saat_masukan(self, teks, sumber):
        if teks == "/keluar":
            return "keluar"
        try:
            if self.state == CARI:
                if teks:
                    self.ui.info("Masih mencari perangkat.")
            elif self.state == KONFIRMASI and self.nama_lawan:
                pilihan = teks.lower()
                if pilihan == "l":
                    self.saya_lanjut = True
                    sambungan_tcp.kirim(self.sock, {"type": "lanjut"})
                    if self.lawan_lanjut:
                        self._mulai_chat()
                    else:
                        self.ui.info(f"Menunggu {self.nama_lawan} melanjutkan.")
                elif pilihan == "s":
                    sambungan_tcp.kirim(self.sock, {"type": "batal"})
                    self._cari_lagi("Scan ulang.")
                elif teks:
                    self.ui.info("Pilih L untuk lanjutkan atau S untuk scan ulang.")
            elif self.state == CHAT and teks:
                self.nomor += 1
                pesan = {"type": "msg", "id": self.nomor, "text": teks[:500],
                         "time": time.strftime("%H:%M:%S"), "reply_to": None, "source": sumber}
                sambungan_tcp.kirim(self.sock, pesan)
                self.ui.pesan_keluar(pesan)
        except OSError:
            self._cari_lagi("Gagal mengirim, koneksi terputus.", abaikan_peer=False, galat=True)
# Modul: antarmuka tunanetra minimal: keluaran suara (TTS) dan masukan suara (STT), dikendalikan tombol keyboard.
# Techstack: Python stdlib (sys, threading); memakai suara/text_to_speech.py, suara/speech_to_text.py, dan tunanetra/konfirmasi_suara.py

import sys
import threading

from suara import speech_to_text, text_to_speech
from tunanetra import konfirmasi_suara


class AntarmukaSuara:
    def __init__(self):
        self.fase = "cari"          # cari -> konfirmasi -> chat -> tinjau (memeriksa hasil STT)
        self.draf = ""              # hasil STT yang menunggu dikirim
        self.pesan_terakhir = ""

    # Mulai baca tombol keyboard dan siapkan model STT, keduanya di thread latar.
    def mulai(self, antrean):
        threading.Thread(target=self._siapkan_stt, daemon=True).start()
        threading.Thread(target=self._baca_tombol, args=(antrean,), daemon=True).start()

    # Muat model STT lebih awal agar tombol bicara pertama tidak lama; kegagalan dilaporkan saat dipakai.
    def _siapkan_stt(self):
        try:
            speech_to_text.siapkan()
        except Exception:
            pass

    # Tombol: L/S saat konfirmasi; M bicara, S dengar ulang pesan terakhir, Q keluar saat chat.
    def _baca_tombol(self, antrean):
        for baris in sys.stdin:
            k = baris.strip().lower()
            if k == "/keluar":
                antrean.put(("in", "/keluar"))
            elif self.fase == "konfirmasi" and k in ("l", "s"):
                antrean.put(("in", k))
            elif self.fase == "chat":
                if k == "m":
                    self._bicara(antrean)
                elif k == "s":
                    self._bilang(self.pesan_terakhir or "Belum ada pesan.")
                elif k == "q":
                    antrean.put(("in", "/keluar"))
            elif self.fase == "tinjau":
                self._tinjau(k, antrean)
        antrean.put(("in", "/keluar"))

    # Rekam suara pengguna, ubah jadi teks (STT), lalu kirim ke antrean sebagai pesan bersumber suara.
    def _bicara(self, antrean):
        self._bilang("Silakan bicara.")
        text_to_speech.tunggu_selesai()
        teks = speech_to_text.dengarkan()
        if teks:
            self.draf = teks
            self.fase = "tinjau"
            konfirmasi_suara.bacakan_draf(teks, self._bilang)
        else:
            self._bilang("Suara tidak terbaca. Coba lagi.")

    # Tangani pilihan setelah hasil STT dibacakan: Enter kirim, M rekam ulang, B batal (tidak diumumkan).
    def _tinjau(self, k, antrean):
        aksi = konfirmasi_suara.tafsirkan(k)
        if aksi == "kirim":
            self.fase = "chat"
            antrean.put(("in", self.draf, "suara"))
        elif aksi == "ulang":
            self.fase = "chat"
            self._bicara(antrean)
        elif aksi == "batal":
            self.fase = "chat"
            self._bilang("Dibatalkan.")
        else:
            self._bilang(konfirmasi_suara.PETUNJUK)

    # Bacakan teks (TTS) dan tampilkan juga di layar.
    def _bilang(self, teks):
        print(teks)
        text_to_speech.ucapkan(teks)

    # Beri tahu bahwa sedang scan.
    def mencari(self):
        self.fase = "cari"
        self._bilang("Mencari perangkat.")

    # Bacakan perangkat yang terhubung dan pilihan Lanjutkan atau Scan ulang.
    def terhubung(self, nama, ip, peran_lawan):
        self.fase = "konfirmasi"
        self._bilang(f"Terhubung dengan {nama}, {peran_lawan}. Ketik L untuk lanjut, S untuk cari ulang, lalu Enter.")

    # Bacakan petunjuk tombol chat.
    def chat_dimulai(self, nama):
        self.fase = "chat"
        self._bilang(f"Percakapan dimulai. Ketik M untuk bicara, S untuk dengar pesan terakhir, Q untuk keluar, lalu Enter.")

    # Bacakan pesan dari lawan dan simpan untuk didengar ulang.
    def pesan_masuk(self, nama, pesan):
        self.pesan_terakhir = f"{nama} berkata: {pesan['text']}"
        self._bilang(self.pesan_terakhir)

    # Konfirmasi lewat suara bahwa pesan terkirim.
    def pesan_keluar(self, pesan):
        self._bilang("Terkirim.")

    # Bacakan pemberitahuan biasa.
    def info(self, teks):
        self._bilang(teks)

    # Bacakan pemberitahuan kesalahan.
    def error(self, teks):
        self._bilang("Perhatian. " + teks)

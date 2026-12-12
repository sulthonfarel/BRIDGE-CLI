import sys
import time

# Membaca tombol langsung tanpa perlu tekan Enter (jika terminal mendukung)
if sys.platform.startswith("win"):
    import msvcrt
else:
    msvcrt = None
    try:
        import termios
        import tty
    except ImportError:
        termios = None
        tty = None


class ChatSuaraWA:
    """Antarmuka chat CLI simpel ala WhatsApp berbasis suara untuk tunanetra."""

    # Menyiapkan data perangkat, durasi rekam (5 detik), dan fungsi dari modul lain
    def __init__(
        self,
        nama_lawan="Laptop Dimas",
        koneksi="Wi-Fi",
        durasi_rekam=5,
        fungsi_rekam=None,
        fungsi_stt=None,
        fungsi_tts=None,
        fungsi_kirim=None,
        fungsi_riwayat=None,
        fungsi_cek_sinyal=None,
        fungsi_cari=None,
    ):
        self.nama_lawan = nama_lawan
        self.koneksi = koneksi
        self.durasi_rekam = durasi_rekam

        self.fungsi_rekam = fungsi_rekam
        self.fungsi_stt = fungsi_stt
        self.fungsi_tts = fungsi_tts
        self.fungsi_kirim = fungsi_kirim
        self.fungsi_riwayat = fungsi_riwayat
        self.fungsi_cek_sinyal = fungsi_cek_sinyal
        self.fungsi_cari = fungsi_cari

        # Contoh pesan awal ala chat WA
        self.pesan = [
            {"pengirim": nama_lawan, "teks": "Halo, sudah sampai?", "waktu": "14:05", "keluar": False},
            {"pengirim": "Anda", "teks": "Sudah, terima kasih.", "waktu": "14:05", "keluar": True},
            {"pengirim": nama_lawan, "teks": "Oke, kita bertemu jam 3.", "waktu": "14:06", "keluar": False},
            {"pengirim": "Anda", "teks": "Baik.", "waktu": "14:07", "keluar": True},
            {"pengirim": nama_lawan, "teks": "Saya di lobi.", "waktu": "14:12", "keluar": False},
        ]
        self.index_aktif = len(self.pesan) - 1 if self.pesan else 0

    # Membacakan teks ke suara (TTS) dan mencetaknya secara singkat di layar
    def bicara(self, teks):
        print(f"[Suara] {teks}")
        if self.fungsi_tts:
            try:
                self.fungsi_tts(teks)
            except Exception as err:
                print(f"[Info TTS] {err}")

    # Membaca input tombol cepat (angka/huruf/panah) dengan fallback ke input()
    def ambil_tombol(self, info="Tombol: "):
        if msvcrt is not None and sys.stdin.isatty():
            ch = msvcrt.getch()
            if ch == b"\r":
                return "enter"
            if ch == b"\x1b":
                return "esc"
            if ch in (b"\x00", b"\xe0"):
                arah = msvcrt.getch()
                if arah == b"H":
                    return "up"
                if arah == b"P":
                    return "down"
                return ""
            return ch.decode("utf-8", errors="ignore").lower()

        if termios is not None and tty is not None and sys.stdin.isatty():
            fd = sys.stdin.fileno()
            lama = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                ch = sys.stdin.read(1)
                if ch in ("\r", "\n"):
                    return "enter"
                if ch == "\x1b":
                    if sys.stdin.readable():
                        seq = sys.stdin.read(2)
                        if seq == "[A":
                            return "up"
                        if seq == "[B":
                            return "down"
                    return "esc"
                return ch.lower()
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, lama)

        teks = input(info).strip().lower()
        if teks in ("", "enter"):
            return "enter"
        if teks in ("esc", "escape"):
            return "esc"
        if teks in ("w", "up"):
            return "up"
        if teks in ("s", "down"):
            return "down"
        return teks

    # Menambah pesan baru dari lawan bicara dan langsung membacakannya
    def terima_pesan(self, pengirim, teks, waktu=""):
        if not waktu:
            waktu = time.strftime("%H:%M")
        self.pesan.append({"pengirim": pengirim, "teks": teks, "waktu": waktu, "keluar": False})
        self.index_aktif = len(self.pesan) - 1
        self.bicara(f"Pesan baru dari {pengirim}: {teks}. Tekan 1 untuk membalas.")

    # Menampilkan daftar chat simpel ala WhatsApp di terminal
    def tampilkan_layar_chat(self):
        print(f"\n=== {self.nama_lawan} ({self.koneksi}) ===")
        if not self.pesan:
            print("(Belum ada pesan)")
        else:
            for i, p in enumerate(self.pesan):
                tanda = "->" if i == self.index_aktif else "  "
                if p["keluar"]:
                    print(f"{tanda}           Anda ({p['waktu']}): {p['teks']}")
                else:
                    print(f"{tanda} {p['pengirim']} ({p['waktu']}): {p['teks']}")
        print("-------------------------------------------")
        print("1: Balas pesan | 2: Putar ulang | 3: Bicara | 4: Lainnya | 0: Keluar")

    # Membacakan pesan aktif saat ini beserta opsi tombolnya
    def bacakan_pesan_aktif(self, sertakan_panduan=True):
        if not self.pesan:
            self.bicara("Belum ada pesan. Tekan 3 untuk bicara, atau 4 untuk menu lainnya.")
            return
        p = self.pesan[self.index_aktif]
        kalimat = f"Pesan dari {p['pengirim']}: {p['teks']}."
        if sertakan_panduan:
            kalimat += " Tekan 1 untuk balas, 2 putar ulang, 3 bicara baru, 4 lainnya."
        self.bicara(kalimat)

    # Merekam suara selama 5 detik lalu mengubahnya menjadi teks (STT)
    def rekam_5_detik_stt(self):
        self.bicara(f"Merekam {self.durasi_rekam} detik. Silakan bicara.")
        audio = None

        if self.fungsi_rekam:
            try:
                audio = self.fungsi_rekam(self.durasi_rekam)
            except Exception as err:
                print(f"[Info Rekam] {err}")
        else:
            for sisa in range(self.durasi_rekam, 0, -1):
                print(f"\rMerekam... {sisa} detik", end="", flush=True)
                time.sleep(1)
            print("\rSelesai merekam.          ")

        hasil_teks = ""
        if self.fungsi_stt and audio is not None:
            try:
                hasil_teks = (self.fungsi_stt(audio) or "").strip()
            except Exception as err:
                print(f"[Info STT] {err}")

        if not hasil_teks:
            hasil_teks = input("Ketik hasil STT (simulasi): ").strip() or "Oke, saya mengerti."

        self.bicara(f"Terbaca: {hasil_teks}.")
        return hasil_teks

    # Menjalankan alur rekam 5 detik, bacakan hasil STT, lalu konfirmasi kirim/ulang/batal
    def kirim_dengan_suara(self, balas_dari=None):
        teks = self.rekam_5_detik_stt()

        while True:
            print(f"\n[Konfirmasi] \"{teks}\"")
            print("1: Kirim | 2: Putar ulang | 3: Bicara lagi | 0: Batal")
            self.bicara(
                f"Hasilnya: {teks}. Tekan 1 untuk kirim, 2 putar ulang, 3 bicara lagi, 0 batal."
            )
            tombol = self.ambil_tombol("Pilih (1/2/3/0): ")

            if tombol in ("1", "enter"):
                berhasil = True
                if self.fungsi_kirim:
                    berhasil = bool(self.fungsi_kirim(teks, balas_dari))

                if berhasil:
                    teks_final = f"(Balas {balas_dari}) {teks}" if balas_dari else teks
                    waktu = time.strftime("%H:%M")
                    self.pesan.append({"pengirim": "Anda", "teks": teks_final, "waktu": waktu, "keluar": True})
                    self.index_aktif = len(self.pesan) - 1
                    self.bicara("Pesan terkirim.")
                else:
                    self.bicara("Gagal mengirim pesan.")
                return

            elif tombol == "2":
                self.bicara(f"Putar ulang: {teks}")

            elif tombol == "3":
                teks = self.rekam_5_detik_stt()

            elif tombol in ("0", "esc"):
                self.bicara("Dibatalkan.")
                return

    # Membacakan dan menjalankan menu Lainnya (1: Riwayat, 2: Status, 3: Cari, 0: Kembali)
    def menu_lainnya(self):
        while True:
            print("\n--- Menu Lainnya ---")
            print("1: Riwayat | 2: Status | 3: Cari perangkat | 0: Kembali")
            self.bicara("Menu lainnya: 1 riwayat, 2 status, 3 cari perangkat, 0 kembali.")
            tombol = self.ambil_tombol("Pilih (1/2/3/0): ")

            if tombol == "1":
                self.buka_riwayat()
            elif tombol == "2":
                if self.buka_status() == "cari":
                    return "cari"
            elif tombol == "3":
                return "cari"
            elif tombol in ("0", "esc"):
                self.bicara("Kembali ke chat.")
                return "kembali"

    # Membacakan maksimal 6 pesan terakhir dari riwayat dan memungkinkan membalasnya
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

        if not data:
            self.bicara("Riwayat masih kosong. Tekan 0 untuk kembali.")
            self.ambil_tombol("Tekan 0 untuk kembali: ")
            return

        idx = len(data) - 1
        self.bicara(f"Riwayat {len(data)} pesan terakhir.")

        while True:
            item = data[idx]
            pengirim = item.get("pengirim", "Pengguna")
            teks = item.get("teks", "")
            print(f"\n[Riwayat {idx + 1}/{len(data)}] {pengirim}: {teks}")
            print("1: Balas pesan ini | 2: Baca ulang | W/S: Pilih pesan | 0: Kembali")
            self.bicara(f"Pesan {idx + 1} dari {pengirim}: {teks}. 1 balas, 2 baca ulang, 0 kembali.")

            tombol = self.ambil_tombol("Pilih (1/2/W/S/0): ")
            if tombol == "1":
                self.kirim_dengan_suara(balas_dari=teks)
                return
            elif tombol == "2":
                self.bicara(f"{pengirim} berkata: {teks}")
            elif tombol == "up":
                idx = max(0, idx - 1)
            elif tombol == "down":
                idx = min(len(data) - 1, idx + 1)
            elif tombol in ("0", "esc"):
                return

    # Membacakan status koneksi, suara (TTS), dan mikrofon (STT) serta opsi cek/cari/kembali
    def buka_status(self):
        while True:
            info_sinyal = f"Terhubung dengan {self.nama_lawan} lewat {self.koneksi}"
            print("\n--- Status ---")
            print(f"Koneksi : {info_sinyal}")
            print("Suara   : TTS siap")
            print("Mikrofon: STT siap")
            print("1: Cek sinyal | 2: Tes suara | 3: Cari perangkat | 0: Kembali")
            self.bicara(
                f"Status: {info_sinyal}, suara dan mikrofon siap. "
                "Tekan 1 cek sinyal, 2 tes suara, 3 cari perangkat, 0 kembali."
            )

            tombol = self.ambil_tombol("Pilih (1/2/3/0): ")
            if tombol == "1":
                if self.fungsi_cek_sinyal:
                    try:
                        info_sinyal = self.fungsi_cek_sinyal()
                    except Exception as err:
                        info_sinyal = f"Gagal cek sinyal: {err}"
                self.bicara(f"Hasil cek sinyal: {info_sinyal}")
            elif tombol == "2":
                self.bicara("Tes suara berhasil. Pembaca pesan aktif.")
            elif tombol == "3":
                return "cari"
            elif tombol in ("0", "esc"):
                return "kembali"

    # Mencari ulang perangkat di jaringan lokal lalu mengumumkan hasilnya lewat suara
    def cari_perangkat(self):
        self.bicara("Mencari perangkat di jaringan lokal...")
        ditemukan = []
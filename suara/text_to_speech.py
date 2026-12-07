# Modul: teks menjadi suara (TTS), offline.
# Techstack: pyttsx3 (suara bawaan sistem operasi), Python stdlib (queue, threading)

import queue
import threading

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

_antre = queue.Queue()
_kunci = threading.Lock()
_pekerja = None
_rusak = False


# Bacakan teks tanpa memblokir; kalau TTS tidak tersedia, teks hanya dicetak.
def ucapkan(teks):
    global _pekerja
    if pyttsx3 is None or _rusak:
        print(f"[TTS tidak tersedia] {teks}")
        return
    with _kunci:
        if _pekerja is None:
            _pekerja = threading.Thread(target=_loop, daemon=True)
            _pekerja.start()
    _antre.put(teks)


# Tunggu sampai semua antrean ucapan selesai dibacakan.
def tunggu_selesai():
    if pyttsx3 is not None and not _rusak:
        _antre.join()


# Cek apakah suara dari mesin TTS berbahasa Indonesia.
def _suara_indonesia(suara):
    info = f"{suara.id} {suara.name}".lower()
    if "indonesia" in info or "andika" in info:
        return True
    for bahasa in getattr(suara, "languages", None) or []:
        kode = bahasa.decode("utf-8", "ignore") if isinstance(bahasa, bytes) else str(bahasa)
        huruf = "".join(c for c in kode if c.isalpha()).lower()
        if huruf.startswith("id"):
            return True
    return False


# Thread pekerja: buat mesin TTS lalu bacakan teks dari antrean satu per satu.
def _loop():
    global _rusak
    try:
        mesin = pyttsx3.init()
    except Exception as e:
        _rusak = True
        print(f"[TTS] gagal dimulai: {e}")
        return
    terpilih = False
    for suara in mesin.getProperty("voices"):
        if _suara_indonesia(suara):
            mesin.setProperty("voice", suara.id)
            terpilih = True
            break
    if not terpilih:
        print("[TTS] suara bahasa Indonesia tidak ditemukan, memakai suara bawaan (lihat README)")
    mesin.setProperty("rate", 160)
    while True:
        teks = _antre.get()
        try:
            mesin.say(teks)
            mesin.runAndWait()
        except Exception as e:
            print(f"[TTS] gagal membacakan: {e}")
        _antre.task_done()


if __name__ == "__main__":
    import sys
    ucapkan(" ".join(sys.argv[1:]) or "Halo, ini tes suara BRIDGE.")
    tunggu_selesai()

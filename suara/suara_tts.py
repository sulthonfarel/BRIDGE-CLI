# Modul: teks menjadi suara (TTS), offline.
# Techstack: pyttsx3

import threading

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

# Kunci agar dua ucapan tidak berbunyi bersamaan.
_kunci = threading.Lock()


# Cek apakah mesin TTS tersedia.
def cek_status():
    return pyttsx3 is not None


# Cari dan pasang suara bahasa Indonesia jika tersedia.
def _pasang_suara(mesin):
    for suara in mesin.getProperty("voices"):
        info = f"{suara.id} {suara.name}".lower()
        if "indonesia" in info or "id-id" in info or "andika" in info or "gadis" in info:
            mesin.setProperty("voice", suara.id)
            return


# Putar satu teks menggunakan suara bawaan sistem.
def _bicara_latar(teks):
    if pyttsx3 is None:
        print(f"[Suara tidak tersedia] {teks}")
        return
    try:
        with _kunci:
            mesin = pyttsx3.init()
            _pasang_suara(mesin)
            mesin.setProperty("rate", 160)
            mesin.setProperty("volume", 1.0)
            mesin.say(teks)
            mesin.runAndWait()
            mesin.stop()
    except Exception as e:
        print(f"[Gagal membacakan suara]: {e}")


# Bacakan teks sampai selesai sebelum mikrofon merekam.
def ucapkan_tunggu(teks):
    if not teks:
        return
    _bicara_latar(teks)


# Bacakan teks di latar belakang agar aplikasi tetap bisa dipakai.
def ucapkan(teks):
    if not teks:
        return
    if pyttsx3 is None:
        print(f"[Suara tidak tersedia] {teks}")
        return
    threading.Thread(target=_bicara_latar, args=(teks,), daemon=True).start()

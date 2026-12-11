import threading

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


def cek_status():
    return pyttsx3 is not None


def _bicara_latar(teks):
    try:
        mesin = pyttsx3.init()
        for suara in mesin.getProperty("voices"):
            info = f"{suara.id} {suara.name}".lower()
            if "indonesia" in info or "andika" in info or "gadis" in info:
                mesin.setProperty("voice", suara.id)
                break
        mesin.setProperty("rate", 160)
        mesin.say(teks)
        mesin.runAndWait()
        mesin.stop()
    except Exception as e:
        print(f"[Gagal membacakan suara]: {e}")


def ucapkan(teks):
    if not teks:
        return
    if pyttsx3 is None:
        print(f"[Suara tidak tersedia] {teks}")
        return
    # Jalankan di thread terpisah agar tidak memblokir proses scan
    threading.Thread(target=_bicara_latar, args=(teks,), daemon=True).start()
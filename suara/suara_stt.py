# Modul: suara menjadi teks (STT), offline.
# Techstack: faster-whisper, sounddevice, numpy

SAMPLE_RATE = 16000
MODEL = "medium"
_model = None


# Cek apakah pustaka STT sudah terpasang.
def cek_status():
    try:
        import faster_whisper
        import sounddevice
        import numpy
        return True
    except ImportError:
        return False


# Muat model Whisper sekali saja saat pertama kali dipakai.
def siapkan():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    return _model


# Rekam dari mikrofon sampai hening atau batas maksimum.
def _rekam(maks_detik=15, hening_detik=1.2, ambang=0.01, tunggu_bicara=5):
    import numpy as np
    import sounddevice as sd

    blok = int(SAMPLE_RATE * 0.1)
    potongan = []
    bicara = False
    hening = 0.0

    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32", blocksize=blok) as aliran:
        for i in range(int(maks_detik * 10)):
            data, _ = aliran.read(blok)
            potongan.append(data[:, 0].copy())
            keras = float(np.sqrt(np.mean(data ** 2)))
            if keras > ambang:
                bicara = True
                hening = 0.0
            elif bicara:
                hening += 0.1
                if hening >= hening_detik:
                    break
            elif i >= tunggu_bicara * 10:
                break
    return np.concatenate(potongan) if bicara else None


# Rekam suara pengguna lalu ubah menjadi teks bahasa Indonesia.
def dengarkan():
    try:
        audio = _rekam()
        if audio is None:
            print("[STT] Tidak ada suara terdengar.")
            return None
        segmen, _ = siapkan().transcribe(
            audio,
            language="id",
            beam_size=1,
            vad_filter=True,
        )
        teks = " ".join(s.text.strip() for s in segmen).strip()
        return teks or None
    except ImportError as e:
        print(f"[STT] Pustaka belum terpasang: {e.name}")
    except Exception as e:
        print(f"[STT] Gagal memproses suara: {e}")
    return None
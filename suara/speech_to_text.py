# Modul: suara menjadi teks (STT), offline.
# Techstack: faster-whisper (model Whisper), sounddevice, numpy

SAMPLE_RATE = 16000
MODEL = "small"
_model = None


# Muat model Whisper sekali saja; unduhan model pertama kali butuh internet.
def siapkan():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    return _model


# Rekam dari mikrofon sampai hening atau batas waktu; kembalikan audio mono 16 kHz atau None.
def _rekam(maks_detik=15, hening_detik=1.2, ambang=0.01, tunggu_bicara=5):
    import numpy as np
    import sounddevice as sd
    blok = int(SAMPLE_RATE * 0.1)
    potongan = []
    bicara = False
    hening = 0.0
    with sd.InputStream(samplerate=SAMPLE_RATE, channels=1, dtype="float32", blocksize=blok) as aliran:
        for i in range(int(maks_detik * 10)):
            data, _tumpah = aliran.read(blok)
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


# Rekam suara pengguna lalu kembalikan teksnya; None kalau gagal atau tidak ada suara.
def dengarkan():
    try:
        audio = _rekam()
        if audio is None:
            print("[STT] tidak ada suara terdengar")
            return None
        segmen, _info = siapkan().transcribe(audio, language="id", beam_size=1, vad_filter=True)
        teks = " ".join(s.text.strip() for s in segmen).strip()
        return teks or None
    except ImportError as e:
        print(f"[STT] pustaka belum terpasang: {e.name} (lihat README)")
    except Exception as e:
        print(f"[STT] gagal: {e}")
    return None


if __name__ == "__main__":
    print("Bicara sekarang ...")
    print("Hasil:", dengarkan())

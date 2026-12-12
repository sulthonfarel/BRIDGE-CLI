"""Status koneksi, TTS, dan STT melalui callback.

Materi: Pertemuan 2-4, 6, 9, 14.
"""
import riwayat_pesan as rp

BELUM_TERSEDIA = "belum tersedia"


def _teks_status(nilai):
    if nilai is None:
        return BELUM_TERSEDIA
    teks = rp.rapikan_teks(str(nilai))
    if teks == "":
        return BELUM_TERSEDIA
    return teks


def _periksa(fungsi, jenis):
    if not rp.bisa_dipanggil(fungsi):
        return BELUM_TERSEDIA
    hasil = fungsi()
    if type(hasil) == str:
        return _teks_status(hasil)
    if hasil is True:
        if jenis == "koneksi":
            return "terhubung"
        return "tersedia"
    if hasil is False:
        if jenis == "koneksi":
            return "terputus"
        return "tidak tersedia"
    return BELUM_TERSEDIA


def status_koneksi(fungsi_cek=None):
    return _periksa(fungsi_cek, "koneksi")


def status_tts(fungsi_cek=None):
    return _periksa(fungsi_cek, "tts")


def status_stt(fungsi_cek=None):
    return _periksa(fungsi_cek, "stt")


def periksa_status(fungsi_koneksi=None, fungsi_tts=None, fungsi_stt=None):
    return {
        "koneksi": status_koneksi(fungsi_koneksi),
        "tts": status_tts(fungsi_tts),
        "stt": status_stt(fungsi_stt),
    }


ambil_status = periksa_status


def format_status(hasil):
    koneksi = BELUM_TERSEDIA
    tts = BELUM_TERSEDIA
    stt = BELUM_TERSEDIA
    if type(hasil) == dict:
        if "koneksi" in hasil:
            koneksi = _teks_status(hasil["koneksi"])
        if "tts" in hasil:
            tts = _teks_status(hasil["tts"])
        if "stt" in hasil:
            stt = _teks_status(hasil["stt"])
    return "Koneksi: " + koneksi + ". TTS: " + tts + ". STT: " + stt + "."


# Modul: menyimpan dan memuat riwayat pesan dalam file JSON Lines.
# Techstack: Python stdlib (json, os, threading)

import json
import os
from threading import Lock


FILE_RIWAYAT = os.path.join(
    os.path.dirname(__file__),
    "riwayat_pesan.jsonl"
)

_KUNCI_FILE = Lock()


# Simpan pesan bersama arah dan nama pengirim.
def simpan(pesan, arah, nama):
    if arah != "masuk" and arah != "keluar":
        raise ValueError("arah harus 'masuk' atau 'keluar'")

    catatan = pesan.copy()
    catatan["arah"] = arah
    catatan["nama"] = nama

    # Menentukan jenis pesan
    if catatan.get("id_balasan"):
        catatan["jenis_pesan"] = "balasan"
    else:
        catatan["jenis_pesan"] = "biasa"

    with _KUNCI_FILE:
        with open(FILE_RIWAYAT, "a", encoding="utf-8") as file:
            file.write(
                json.dumps(catatan, ensure_ascii=False) + "\n"
            )


# Muat pesan terbaru, urut dari yang paling lama ke yang paling baru.
def muat(batas=50):
    catatan = []

    if batas <= 0:
        return catatan

    with _KUNCI_FILE:
        try:
            with open(FILE_RIWAYAT, "r", encoding="utf-8") as file:
                for baris in file:
                    try:
                        catatan.append(json.loads(baris))
                    except json.JSONDecodeError:
                        pass

        except FileNotFoundError:
            return []

    return catatan[-batas:]

import config


def simpan(waktu, pengirim, isi, info_balasan=""):
    file = open(config.FILE_RIWAYAT, "a", encoding=config.ENC)
    if info_balasan != "":
        file.write(f"[{waktu}] {pengirim} (Membalas: {info_balasan}): {isi}\n")
    else:
        file.write(f"[{waktu}] {pengirim}: {isi}\n")
    file.close()


def baca_semua():
    try:
        file = open(config.FILE_RIWAYAT, "r", encoding=config.ENC)
        isi = file.read()
        file.close()
        return isi
    except FileNotFoundError:
        return ""
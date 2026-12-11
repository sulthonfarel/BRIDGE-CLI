# Modul: tampilan status dan notifikasi visual teks tunarungu di terminal (Python stdlib saja).
from tunarungu.antarmuka_teks import bersihkan_layar


# Tampilkan halaman Status di layar bersih (seperti pindah window).
def tampilkan_status(info_status):
    bersihkan_layar()
    perangkat = info_status.get("device", "Perangkat Lawan")
    status_jaringan = info_status.get("network_status", "Terhubung")
    jenis_jaringan = info_status.get("network_type", "Wi-Fi")
    status_suara = info_status.get("speech_status", "Siap")
    jenis_suara = info_status.get("speech_mode", "Suara ke teks")

    print("  +------------------------------------------------+")
    print("  |                 STATUS SISTEM                  |")
    print("  +------------------------------------------------+")
    print(f"  | Perangkat  : {perangkat:<33} |")
    print(f"  | Jaringan   : {status_jaringan} ({jenis_jaringan})" + " " * max(1, 31 - len(status_jaringan) - len(jenis_jaringan)) + "|")
    print(f"  | Suara/Teks : {status_suara} ({jenis_suara})" + " " * max(1, 31 - len(status_suara) - len(jenis_suara)) + "|")
    print("  +------------------------------------------------+")
    print("  [0] Kembali ke chat")
    print("  ------------------------------------------------")


def notif_pesan_masuk(pengirim, pesan):
    waktu = pesan.get("time", "-")
    isi = pesan.get("text", "")
    balas_ke = pesan.get("reply_to")

    print("")
    print(f"  *** PESAN BARU [{waktu}] dari {pengirim} ***")
    if balas_ke is not None:
        print(f"  `-- Membalas pesan #{balas_ke}")
    print(f"  {isi}")


def notif_status(judul, status):
    print(f"  [{judul}] {status}")


def notif_peringatan(teks):
    print(f"  [!] {teks}")
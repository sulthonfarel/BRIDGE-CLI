# Modul: titik masuk program: pilih peran, scan perangkat, konfirmasi, lalu chat.
# Techstack: Python stdlib (argparse, socket)

import argparse
import socket

import config
from inti.alur_aplikasi import AlurAplikasi
from inti.pilih_peran import pilih_peran
from tunanetra.antarmuka_suara import AntarmukaSuara
from tunarungu.antarmuka_teks import AntarmukaTeks


# Buat antarmuka sesuai peran yang dipilih.
def buat_antarmuka(peran):
    return AntarmukaSuara() if peran == "tunanetra" else AntarmukaTeks()


# Baca argumen lalu jalankan alur aplikasi.
def main():
    p = argparse.ArgumentParser(description="BRIDGE - komunikasi tunarungu dan tunanetra lewat LAN")
    p.add_argument("--nama", default=socket.gethostname())
    p.add_argument("--port", type=int, default=config.PORT_TCP)
    p.add_argument("--peran", choices=["tunanetra", "tunarungu"], help="lewati layar pilih peran")
    a = p.parse_args()
    AlurAplikasi(a.nama, a.port, lambda: a.peran or pilih_peran(), buat_antarmuka).jalankan()
    print("\nBRIDGE ditutup.")


if __name__ == "__main__":
    main()

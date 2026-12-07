# Modul: titik masuk program: temukan perangkat, sambung, tukar satu pesan tes.
# Techstack: Python stdlib (argparse, queue, socket, threading, uuid)

import argparse
import queue
import socket
import sys
import threading
import uuid

import config
from koneksi import penemuan_perangkat, pesan_tes, sambungan_tcp
from util.alamat_ip import ip_lokal


# Temukan perangkat lain, sambung, tukar satu pesan tes, lalu selesai.
def main():
    p = argparse.ArgumentParser(description="BRIDGE - tes koneksi dua komputer di LAN")
    p.add_argument("--nama", default=socket.gethostname())
    p.add_argument("--port", type=int, default=config.PORT_TCP)
    a = p.parse_args()

    id_saya = uuid.uuid4().hex[:8]
    antrean = queue.Queue()
    aktif = threading.Event()
    aktif.set()

    try:
        srv = sambungan_tcp.buka_server(a.port)
    except OSError as e:
        sys.exit(f"[!] Port {a.port} tidak bisa dipakai: {e}")
    sambungan_tcp.terima_sambungan(srv, antrean)
    penemuan_perangkat.mulai(a.nama, id_saya, a.port, aktif, antrean)

    print(f"{a.nama} ({ip_lokal()}) mencari perangkat BRIDGE ... (Ctrl+C untuk batal)")
    sock = None
    try:
        while True:
            try:
                ev = antrean.get(timeout=0.5)
            except queue.Empty:
                continue
            if ev[0] == "fatal":
                sys.exit("[!] " + ev[1])
            elif ev[0] == "found" and sock is None and id_saya < ev[1]:
                s = sambungan_tcp.hubungi(ev[3], ev[4])
                if s:
                    sock = s
            elif ev[0] == "incoming":
                if sock is None:
                    sock = ev[1]
                else:
                    ev[1].close()
            elif ev[0] == "net" and ev[1] is sock and pesan_tes.adalah_pesan_tes(ev[2]):
                print("Pesan tes diterima:", pesan_tes.teks_pesan_tes(ev[2]))
                print("Koneksi berhasil.")
                break
            elif ev[0] == "closed" and ev[1] is sock:
                print("[!] Koneksi terputus sebelum pesan tes diterima.")
                break
            if sock is not None and aktif.is_set():
                aktif.clear()
                print("Terhubung. Mengirim pesan tes ...")
                sambungan_tcp.baca(sock, antrean)
                pesan_tes.kirim_pesan_tes(sock, a.nama)
    except KeyboardInterrupt:
        print("\nDibatalkan.")
    if sock:
        sock.close()


if __name__ == "__main__":
    main()

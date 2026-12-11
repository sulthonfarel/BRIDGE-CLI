# Modul: buka, terima, kirim, dan baca koneksi TCP.
# Techstack: Python stdlib (socket, json, threading)

import json
import socket
import threading

import config


# Buka port TCP agar perangkat lain bisa menyambung ke kita.
def buka_server(port):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", port))
    srv.listen(2)
    return srv


# Terima sambungan masuk di thread latar belakang, laporkan sebagai ("incoming", sock, ip).
def terima_sambungan(srv, antrean):
    def loop():
        while True:
            try:
                sock, addr = srv.accept()
            except OSError:
                return
            antrean.put(("incoming", sock, addr[0]))

    threading.Thread(target=loop, daemon=True).start()


# Sambung ke perangkat lain; kembalikan socket, atau None kalau gagal.
def hubungi(ip, port):
    try:
        sock = socket.create_connection((ip, port), timeout=3)
        sock.settimeout(None)
        return sock
    except OSError:
        return None


# Kirim satu dict sebagai satu baris JSON.
def kirim(sock, obj):
    teks_json = json.dumps(obj, ensure_ascii=False) + "\n"
    sock.sendall(teks_json.encode(config.ENC))


# Ubah satu baris byte menjadi dict lalu kirim ke antrean jika valid.
def proses_baris(baris, sock, antrean):
    try:
        obj = json.loads(baris.decode(config.ENC))
    except ValueError:
        return
    if type(obj) is dict:
        antrean.put(("net", sock, obj))


# Baca terus dari socket, laporkan ("net", sock, dict) per pesan dan ("closed", sock) saat putus.
def baca(sock, antrean):
    def loop():
        buf = b""
        try:
            while True:
                potongan = sock.recv(4096)
                if not potongan:
                    break
                buf = buf + potongan
                if b"\n" not in buf and len(buf) > config.MAX_BARIS:
                    break
                while b"\n" in buf:
                    baris, buf = buf.split(b"\n", 1)
                    proses_baris(baris, sock, antrean)
        except OSError:
            pass
        antrean.put(("closed", sock))

    threading.Thread(target=loop, daemon=True).start()
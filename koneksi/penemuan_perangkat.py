# Modul: saling menemukan perangkat lewat UDP broadcast.
# Techstack: Python stdlib (socket, json, threading, time)

import json
import socket
import threading
import time

import config
from util.alamat_ip import ip_lokal


# Siarkan keberadaan kita ke jaringan tiap 1 detik selama `aktif` menyala.
def umumkan(nama, id_saya, port_tcp, aktif):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    paket = json.dumps({"app": "BRIDGE", "id": id_saya, "name": nama, "port": port_tcp}).encode(config.ENC)
    while True:
        if aktif.is_set():
            target = {"255.255.255.255", "127.255.255.255"}
            ip = ip_lokal()
            if ip.count(".") == 3:
                target.add(ip.rsplit(".", 1)[0] + ".255")
            for t in target:
                try:
                    s.sendto(paket, (t, config.PORT_UDP))
                except OSError:
                    pass
        time.sleep(1)


# Dengarkan siaran perangkat lain lalu laporkan ke antrean sebagai ("found", id, nama, ip, port).
def dengarkan(id_saya, aktif, antrean):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if hasattr(socket, "SO_REUSEPORT"):
        try:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
        except OSError:
            pass
    try:
        s.bind(("", config.PORT_UDP))
    except OSError as e:
        antrean.put(("fatal", f"Port UDP {config.PORT_UDP} tidak bisa dipakai: {e}"))
        return
    while True:
        data, (ip, _) = s.recvfrom(1024)
        if not aktif.is_set():
            continue
        try:
            m = json.loads(data.decode(config.ENC))
            if m.get("app") != "BRIDGE" or m.get("id") == id_saya:
                continue
            nama = "".join(c for c in str(m.get("name", "?")) if c.isprintable())[:30]
            antrean.put(("found", str(m["id"]), nama, ip, int(m["port"])))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue


# Jalankan umumkan dan dengarkan di thread latar belakang.
def mulai(nama, id_saya, port_tcp, aktif, antrean):
    threading.Thread(target=umumkan, args=(nama, id_saya, port_tcp, aktif), daemon=True).start()
    threading.Thread(target=dengarkan, args=(id_saya, aktif, antrean), daemon=True).start()

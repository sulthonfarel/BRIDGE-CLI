# Modul: saling menemukan perangkat lewat UDP broadcast.
# Techstack: Python stdlib (socket, json, threading, time)

import json
import socket
import threading
import time

import config
from util.alamat_ip import ip_lokal


# Siapkan daftar alamat broadcast yang akan dikirimi paket.
def daftar_target_broadcast():
    target = ["255.255.255.255", "127.255.255.255"]
    ip = ip_lokal()
    bagian_ip = ip.split(".")
    if len(bagian_ip) == 4:
        subnet_broadcast = f"{bagian_ip[0]}.{bagian_ip[1]}.{bagian_ip[2]}.255"
        if subnet_broadcast not in target:
            target.append(subnet_broadcast)
    return target


# Siarkan keberadaan kita ke jaringan tiap 1 detik selama `aktif` menyala.
def umumkan(nama, id_saya, port_tcp, aktif):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    data_paket = {"app": "BRIDGE", "id": id_saya, "name": nama, "port": port_tcp}
    paket = json.dumps(data_paket).encode(config.ENC)

    while True:
        if aktif.is_set():
            for t in daftar_target_broadcast():
                try:
                    s.sendto(paket, (t, config.PORT_UDP))
                except OSError:
                    pass
        time.sleep(1)


# Bersihkan karakter nama agar aman dan maksimal 30 karakter.
def rapikan_nama(nilai_nama):
    teks = str(nilai_nama)
    hasil = ""
    for karakter in teks:
        if karakter.isprintable():
            hasil = hasil + karakter
    return hasil[:30]


# Dengarkan siaran perangkat lain lalu laporkan ke antrean sebagai ("found", id, nama, ip, port).
def dengarkan(id_saya, aktif, antrean):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("", config.PORT_UDP))
    except OSError as e:
        antrean.put(("fatal", f"Port UDP {config.PORT_UDP} tidak bisa dipakai: {e}"))
        return

    while True:
        data, alamat = s.recvfrom(1024)
        ip = alamat[0]
        if not aktif.is_set():
            continue
        try:
            pesan = json.loads(data.decode(config.ENC))
            if pesan.get("app") != "BRIDGE" or pesan.get("id") == id_saya:
                continue
            nama = rapikan_nama(pesan.get("name", "?"))
            antrean.put(("found", str(pesan["id"]), nama, ip, int(pesan["port"])))
        except Exception:
            continue


# Jalankan umumkan dan dengarkan di thread latar belakang.
def mulai(nama, id_saya, port_tcp, aktif, antrean):
    threading.Thread(target=umumkan, args=(nama, id_saya, port_tcp, aktif), daemon=True).start()
    threading.Thread(target=dengarkan, args=(id_saya, aktif, antrean), daemon=True).start()
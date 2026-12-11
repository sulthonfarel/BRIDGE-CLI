# Alat cek jaringan. Jalankan di DUA laptop:
#   laptop A: python cek_jaringan.py kirim
#   laptop B: python cek_jaringan.py terima
# lalu tukar (A terima, B kirim). Kalau salah satu arah tidak tembus,
# berarti firewall/Wi-Fi memblokir UDP port 5051 di laptop penerima.
import socket
import sys
import time
import config
import alamat_ip

mode = sys.argv[1] if len(sys.argv) > 1 else ""
print("IP laptop ini:", alamat_ip.ip_lokal())

if mode == "kirim":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    tujuan = alamat_ip.ip_lokal().rsplit(".", 1)[0] + ".255"
    while True:
        s.sendto(b"TES", (tujuan, config.PORT_UDP))
        print("Mengirim TES ke", tujuan)
        time.sleep(1)
elif mode == "terima":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", config.PORT_UDP))
    print("Menunggu paket di port", config.PORT_UDP, "...")
    while True:
        data, alamat = s.recvfrom(1024)
        print("DITERIMA dari", alamat[0], ":", data)
else:
    print("Pakai: python cek_jaringan.py kirim   atau   python cek_jaringan.py terima")

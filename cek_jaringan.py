import socket
import time
import config
import alamat_ip

print("IP laptop ini:", alamat_ip.ip_lokal())
mode = input("Pilih mode [1] Kirim  [2] Terima : ").strip()

if mode == "1":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    tujuan = alamat_ip.ip_lokal().rsplit(".", 1)[0] + ".255"
    while True:
        s.sendto(b"TES", (tujuan, config.PORT_UDP))
        print("Mengirim TES ke", tujuan)
        time.sleep(1)

elif mode == "2":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", config.PORT_UDP))
    print("Menunggu paket di port", config.PORT_UDP, "...")
    while True:
        data, alamat = s.recvfrom(1024)
        print("DITERIMA dari", alamat[0], ":", data)

else:
    print("Pilihan tidak valid.")
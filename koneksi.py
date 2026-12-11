import json
import random
import socket
import threading
import time
import config
import alamat_ip
import suara_tts

BATAS_TUNGGU = 30  # detik menunggu lawan menekan L sebelum kembali memindai


def kosongkan_antrean(penerima):
    # Buang paket lama yang menumpuk, supaya "Scan ulang" benar-benar baru.
    penerima.setblocking(False)
    try:
        while True:
            penerima.recvfrom(1024)
    except BlockingIOError:
        pass
    penerima.setblocking(True)


def sambung_ke(ip_lawan):
    # Coba sambung berkali-kali, karena lawan mungkin belum menekan L.
    batas = time.time() + BATAS_TUNGGU
    while time.time() < batas:
        try:
            sock = socket.create_connection((ip_lawan, config.PORT_TCP), timeout=3)
            sock.settimeout(None)  # timeout 3 detik hanya untuk menyambung, bukan untuk membaca
            return sock
        except OSError:
            time.sleep(0.5)
    return None


def tunggu_dari(srv):
    # Tunggu lawan menyambung ke kita (maksimal BATAS_TUNGGU detik).
    srv.settimeout(BATAS_TUNGGU)
    try:
        sock, _ = srv.accept()
        sock.settimeout(None)
        return sock
    except socket.timeout:
        return None
    finally:
        srv.close()


def cari_dan_sambung(nama_saya, peran):
    id_saya = str(random.randint(1000, 9999))
    sedang_cari = True  # tetap True sampai TCP benar-benar tersambung

    def siarkan():
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        pesan = f"BRIDGE|{id_saya}|{nama_saya}".encode(config.ENC)

        # Hitung alamat broadcast Wi-Fi dari IP lokal (contoh: 192.168.1.255)
        ip_saya = alamat_ip.ip_lokal()
        broadcast_wifi = ip_saya.rsplit(".", 1)[0] + ".255"
        daftar_tujuan = [broadcast_wifi, "255.255.255.255"]

        while sedang_cari:
            for ip in daftar_tujuan:
                try:
                    udp.sendto(pesan, (ip, config.PORT_UDP))
                except OSError:
                    pass
            time.sleep(0.5)
        udp.close()

    penerima = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    penerima.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    penerima.bind(("0.0.0.0", config.PORT_UDP))

    threading.Thread(target=siarkan, daemon=True).start()

    while True:
        print(f"\nMemindai perangkat BRIDGE di jaringan Wi-Fi (IP Anda: {alamat_ip.ip_lokal()})...")

        while True:
            data, (ip_lawan, _) = penerima.recvfrom(1024)
            teks = data.decode(config.ENC, errors="ignore")
            bagian = teks.split("|")
            if len(bagian) == 3 and bagian[0] == "BRIDGE" and bagian[1] != id_saya:
                id_lawan, nama_lawan = bagian[1], bagian[2]
                break

        if peran == "tunanetra":
            suara_tts.ucapkan(f"Perangkat {nama_lawan} ditemukan. Tekan L lalu Enter untuk menghubungkan.")

        pilih = input(f"Ditemukan: {nama_lawan} ({ip_lawan}). Ketik [L] Hubungkan / [S] Scan ulang: ").strip().lower()
        if pilih == "s":
            kosongkan_antrean(penerima)
            continue

        # PENTING: siaran TIDAK dihentikan di sini, supaya lawan yang
        # lebih lambat tetap bisa menemukan kita.
        print(f"Menunggu {nama_lawan} menekan L ...")
        if id_saya < id_lawan:
            sock = sambung_ke(ip_lawan)
        else:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("0.0.0.0", config.PORT_TCP))
            srv.listen(1)
            sock = tunggu_dari(srv)

        if sock is None:
            print(f"{nama_lawan} belum menghubungkan. Memindai ulang...")
            kosongkan_antrean(penerima)
            continue

        sedang_cari = False  # baru sekarang aman berhenti menyiarkan
        penerima.close()
        return sock, nama_lawan


def kirim_paket(koneksi, data_dict):
    teks_json = json.dumps(data_dict, ensure_ascii=False) + "\n"
    koneksi.sendall(teks_json.encode(config.ENC))


def baca_paket(file_koneksi):
    baris = file_koneksi.readline()
    if not baris:
        return None
    return json.loads(baris.strip())

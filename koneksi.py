import json
import random
import socket
import threading
import time
import config
import alamat_ip
from suara import suara_tts

BATAS_WAKTU = 30  # detik maksimal untuk mencari perangkat dan menunggu tombol L


# Mencoba menyambung ke IP lawan (diulang sampai 30 detik jika lawan belum menekan L).
def sambung_ke(ip_lawan):
    batas = time.time() + BATAS_WAKTU
    while time.time() < batas:
        try:
            sock = socket.create_connection((ip_lawan, config.PORT_TCP), timeout=3)
            sock.settimeout(None)  # kembalikan ke mode normal agar chat tidak putus saat diam
            return sock
        except OSError:
            time.sleep(0.5)
    return None


# Membuka server dan menunggu lawan menyambung (maksimal 30 detik).
def tunggu_dari(srv):
    srv.settimeout(BATAS_WAKTU)
    try:
        sock, _ = srv.accept()
        sock.settimeout(None)
        return sock
    except socket.timeout:
        return None
    finally:
        srv.close()


def cari_dan_sambung(nama_saya, peran):
    id_saya = str(random.randint(1000, 9999))  # ID acak 4 digit sesuai slide
    sedang_cari = True

    # Tahap 1: Siarkan keberadaan laptop ini tiap 0,5 detik lewat UDP
    def siarkan():
        udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        udp.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        pesan = f"BRIDGE|{id_saya}|{nama_saya}".encode(config.ENC)

        ip_saya = alamat_ip.ip_lokal()
        broadcast_wifi = ip_saya.rsplit(".", 1)[0] + ".255"
        tujuan = [broadcast_wifi, "255.255.255.255"]

        while sedang_cari:
            for ip in tujuan:
                try:
                    udp.sendto(pesan, (ip, config.PORT_UDP))
                except OSError:
                    pass
            time.sleep(0.5)
        udp.close()

    penerima = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    penerima.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    penerima.bind(("0.0.0.0", config.PORT_UDP))
    penerima.settimeout(1.0)  # cek setiap 1 detik agar bisa menghitung batas 30 detik

    threading.Thread(target=siarkan, daemon=True).start()

    while True:
        print(f"\nMemindai perangkat BRIDGE selama {BATAS_WAKTU} detik (IP Anda: {alamat_ip.ip_lokal()})...")

        batas_scan = time.time() + BATAS_WAKTU
        ketemu = False

        # Dengarkan port 5051 sampai ketemu lawan ATAU waktu 30 detik habis
        while time.time() < batas_scan:
            try:
                data, (ip_lawan, _) = penerima.recvfrom(1024)
            except socket.timeout:
                continue  # belum ada sinyal masuk, cek lagi apakah waktu 30 detik sudah habis

            teks = data.decode(config.ENC, errors="ignore")
            bagian = teks.split("|")
            if len(bagian) == 3 and bagian[0] == "BRIDGE" and bagian[1] != id_saya:
                id_lawan, nama_lawan = bagian[1], bagian[2]
                ketemu = True
                break

        # Jika 30 detik lewat dan tidak ada perangkat ditemukan
        if not ketemu:
            pesan_gagal = "Perangkat tidak ditemukan. Tekan Enter untuk scan ulang."
            print(f"[!] {pesan_gagal}")
            if peran == "tunanetra":
                suara_tts.ucapkan(pesan_gagal)
            input()
            continue

        if peran == "tunanetra":
            suara_tts.ucapkan(f"Perangkat {nama_lawan} ditemukan. Tekan L untuk hubungkan.")

        pilih = input(f"Ditemukan: {nama_lawan} ({ip_lawan}). Ketik [L] Hubungkan / [S] Scan ulang: ").strip().lower()
        if pilih == "s":
            continue

        # Tahap 2: Buka koneksi TCP (ID kecil menyambung, ID besar jadi server)
        print(f"Menunggu {nama_lawan} menekan L...")
        if id_saya < id_lawan:
            sock = sambung_ke(ip_lawan)
        else:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("0.0.0.0", config.PORT_TCP))
            srv.listen(1)
            sock = tunggu_dari(srv)

        if sock is None:
            print(f"{nama_lawan} belum terhubung. Memindai ulang...")
            continue

        sedang_cari = False  # Hentikan siaran UDP setelah TCP berhasil nyambung
        penerima.close()
        return sock, nama_lawan


# Ubah dictionary menjadi teks JSON satu baris lalu kirim.
def kirim_paket(koneksi, data_dict):
    teks_json = json.dumps(data_dict, ensure_ascii=False) + "\n"
    try:
        koneksi.sendall(teks_json.encode(config.ENC))
        return True
    except OSError:
        return False


# Baca satu baris dari koneksi lalu ubah kembali menjadi dictionary.
def baca_paket(file_koneksi):
    try:
        baris = file_koneksi.readline()
        if not baris:
            return None
        return json.loads(baris)
    except (OSError, ValueError):
        return None
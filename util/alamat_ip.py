# Modul: mencari IP komputer ini di jaringan.
# Techstack: Python stdlib (socket)

import socket


# Cari IP komputer ini di jaringan tanpa mengirim paket apa pun.
def ip_lokal():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

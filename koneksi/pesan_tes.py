# Modul: satu pesan tes untuk memastikan koneksi hidup.
# Techstack: tidak ada tambahan (memakai koneksi/sambungan_tcp.py)

from koneksi import sambungan_tcp

JENIS = "tes"


# Buat satu pesan tes berisi nama pengirim.
def buat_pesan_tes(nama):
    return {"type": JENIS, "from": nama, "text": f"tes koneksi dari {nama}"}


# Kirim pesan tes lewat socket yang sudah tersambung.
def kirim_pesan_tes(sock, nama):
    sambungan_tcp.kirim(sock, buat_pesan_tes(nama))


# Cek apakah dict dari jaringan adalah pesan tes.
def adalah_pesan_tes(obj):
    return obj.get("type") == JENIS


# Ambil teks pesan tes yang aman ditampilkan.
def teks_pesan_tes(obj):
    return "".join(c for c in str(obj.get("text", "")) if c.isprintable())[:200]

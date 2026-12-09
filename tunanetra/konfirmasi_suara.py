# Modul: konfirmasi sebelum pesan suara dikirim: bacakan ulang hasil STT, Enter untuk kirim, M untuk ulang.
# Techstack: tidak ada (hanya teks dan pemetaan pilihan)

PETUNJUK = "Enter untuk kirim, M untuk ulang."
PILIHAN = {"": "kirim", "m": "ulang", "b": "batal"}


# Bacakan ulang hasil STT lewat fungsi `bilang` agar pengguna bisa memeriksanya sebelum dikirim.
def bacakan_draf(teks, bilang):
    bilang(f"Pesan Anda: {teks}. {PETUNJUK}")


# Ubah masukan menjadi aksi (kirim, ulang, batal); None jika tidak dikenal. Enter kosong berarti kirim.
def tafsirkan(tombol):
    return PILIHAN.get(tombol.strip().lower())

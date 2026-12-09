# Modul: layar pilih peran (tunanetra atau tunarungu) di awal aplikasi.
# Techstack: Python stdlib; memakai suara/text_to_speech.py agar pilihan juga terdengar

import sys

from suara import text_to_speech


# Tanya peran lewat teks dan suara; ulangi sampai jawabannya 1 atau 2.
def pilih_peran():
    pertanyaan = "Pilih peran Anda. Tekan 1 lalu Enter untuk tunanetra, 2 lalu Enter untuk tunarungu."
    while True:
        print("\nPilih peran:\n  [1] Tunanetra\n  [2] Tunarungu")
        text_to_speech.ucapkan(pertanyaan)
        try:
            jawab = input("> ").strip()
        except EOFError:
            sys.exit(0)
        if jawab == "1":
            return "tunanetra"
        if jawab == "2":
            return "tunarungu"

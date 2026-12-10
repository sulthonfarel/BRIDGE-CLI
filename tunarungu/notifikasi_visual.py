# Modul: tampilan status dan notifikasi teks tunarungu di terminal (tanpa library eksternal).
# Techstack: Python stdlib saja


# Tampilkan detail status saat perintah /status dipanggil.
# Referensi materi: fungsi/prosedur (def), tipe data dictionary (.get()), f-string.
def tampilkan_status(info_status):
    perangkat = info_status.get("device", "Perangkat Lawan")
    status_jaringan = info_status.get("network_status", "Terhubung")
    jenis_jaringan = info_status.get("network_type", "Wi-Fi")
    status_suara = info_status.get("speech_status", "Siap")
    jenis_suara = info_status.get("speech_mode", "Suara ke teks")

    print("\n--- STATUS ---")
    print(f"Perangkat  : {perangkat}")
    print(f"Jaringan   : {status_jaringan} ({jenis_jaringan})")
    print(f"Suara/Teks : {status_suara} ({jenis_suara})")


# Tampilkan notifikasi singkat saat ada pesan baru masuk.
# Referensi materi: tipe data dictionary (.get()), kondisional if, f-string.
def notif_pesan_masuk(pengirim, pesan):
    waktu = pesan.get("time", "-")
    isi = pesan.get("text", "")
    balas_ke = pesan.get("reply_to")

    info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""
    print(f"[{waktu}] {pengirim}{info_balas}: {isi}")


# Tampilkan status singkat.
# Referensi materi: fungsi/prosedur (def), f-string, fungsi print().
def notif_status(judul, status):
    print(f"[{judul}] {status}")


# Tampilkan pesan peringatan atau kesalahan.
# Referensi materi: fungsi/prosedur (def), f-string, fungsi print().
def notif_peringatan(teks):
    print(f"[!] {teks}")
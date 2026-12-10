# Modul: pencatatan dan tampilan riwayat pesan (maksimal 6 pesan terakhir) untuk tunarungu.
# Techstack: Python stdlib saja


# Tambah catatan pesan ke list riwayat (default maksimal 6 pesan terakhir).
# Referensi materi: tipe data list (.append(), slicing, len()), dictionary, kondisional if.
def tambah_riwayat(riwayat, pengirim, pesan, arah="masuk", batas=6):
    catatan = {
        "time": pesan.get("time", "-"),
        "sender": pengirim,
        "text": pesan.get("text", ""),
        "direction": arah,
        "status": pesan.get("status", "Diterima" if arah == "masuk" else "Terkirim"),
        "reply_to": pesan.get("reply_to"),
    }
    riwayat.append(catatan)

    if batas is not None and batas > 0 and len(riwayat) > batas:
        del riwayat[:-batas]

    return riwayat


# Tampilkan daftar riwayat pesan saat perintah /riwayat dipanggil.
# Referensi materi: kondisional if-else, perulangan for dengan range() & len(), f-string.
def tampilkan_riwayat(riwayat, nama_lawan="Perangkat Lawan", batas=6):
    if batas is not None and batas > 0 and len(riwayat) > batas:
        data_tampil = riwayat[-batas:]
    else:
        data_tampil = riwayat

    jumlah = len(data_tampil)
    print(f"\n--- RIWAYAT ({nama_lawan}, {jumlah} pesan terakhir) ---")

    if jumlah == 0:
        print("Masih kosong.")
        return

    for i in range(jumlah):
        item = data_tampil[i]
        nomor = i + 1
        arah = item.get("direction", "masuk")
        waktu = item.get("time", "-")
        pengirim = item.get("sender", "-")
        isi = item.get("text", "")
        balas_ke = item.get("reply_to")

        label_pengirim = "Anda" if arah == "keluar" else pengirim
        info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""
        print(f"#{nomor} [{waktu}] {label_pengirim}{info_balas}: {isi}")
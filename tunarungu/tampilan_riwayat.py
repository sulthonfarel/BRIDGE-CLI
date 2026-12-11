# Modul: pencatatan dan tampilan riwayat pesan (maksimal 6 pesan terakhir) untuk tunarungu.
from tunarungu.antarmuka_teks import bersihkan_layar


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


# Tampilkan halaman Riwayat di layar bersih (seperti pindah window).
def tampilkan_riwayat(riwayat, nama_lawan="Perangkat Lawan", batas=6):
    bersihkan_layar()
    if batas is not None and batas > 0 and len(riwayat) > batas:
        data_tampil = riwayat[-batas:]
    else:
        data_tampil = riwayat

    jumlah = len(data_tampil)
    print("  ================================================")
    print(f"   RIWAYAT CHAT  |  {nama_lawan} ({jumlah} pesan terakhir)")
    print("  ================================================")

    if jumlah == 0:
        print("   Belum ada pesan tersimpan.")
    else:
        for i in range(jumlah):
            item = data_tampil[i]
            nomor = i + 1
            arah = item.get("direction", "masuk")
            waktu = item.get("time", "-")
            pengirim = item.get("sender", "-")
            isi = item.get("text", "")
            balas_ke = item.get("reply_to")

            tanda_arah = "->" if arah == "keluar" else "<-"
            label_pengirim = "Anda" if arah == "keluar" else pengirim
            info_balas = f" (balas #{balas_ke})" if balas_ke is not None else ""

            print(f"   #{nomor} {tanda_arah} [{waktu}] {label_pengirim}{info_balas}")
            print(f"       {isi}")

    print("  ------------------------------------------------")
    print("  [0] Kembali ke chat   |   /balas <no> <teks>")
    print("  ------------------------------------------------")
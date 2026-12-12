"""Riwayat pesan di memori. Materi: Pertemuan 2-4, 6, 7, 9, 14."""
import time

def _spasi(huruf): return huruf == ' ' or huruf == '\t' or huruf == '\n' or (huruf == '\r')

def rapikan_teks(teks):
    if type(teks) != str: return ''
    awal = 0
    akhir = len(teks) - 1
    while awal <= akhir and _spasi(teks[awal]): awal = awal + 1
    while akhir >= awal and _spasi(teks[akhir]): akhir = akhir - 1
    hasil = ''
    while awal <= akhir: hasil = hasil + teks[awal]; awal = awal + 1
    return hasil

def bisa_dipanggil(fungsi): tipe = type(fungsi); return tipe == type(bisa_dipanggil) or tipe == type(print)

def buat_item_pesan(pengirim, teks, keluar=False, waktu=None, balas=None):
    pengirim = rapikan_teks(pengirim)
    teks = rapikan_teks(teks)
    if pengirim == '' or teks == '': return None
    waktu = rapikan_teks(str(waktu))
    if waktu == '': waktu = time.strftime('%H:%M')
    item = {'pengirim': pengirim, 'teks': teks, 'waktu': waktu, 'keluar': bool(keluar)}
    if balas is not None:
        balas = rapikan_teks(str(balas))
        if balas != '': item['balas'] = balas
    return item

def tambah_pesan(daftar, pengirim, teks, keluar=False, waktu=None, balas=None):
    if type(daftar) != list: return None
    item = buat_item_pesan(pengirim, teks, keluar, waktu, balas)
    if item is None: return None
    daftar.append(item)
    return item

def simpan_pesan_masuk(daftar, pengirim, teks, waktu=None, balas=None): return tambah_pesan(daftar, pengirim, teks, False, waktu, balas)

def simpan_pesan_keluar(daftar, teks, waktu=None, balas=None, pengirim='Anda'): return tambah_pesan(daftar, pengirim, teks, True, waktu, balas)

def ambil_riwayat(daftar, batas=10):
    if type(daftar) != list or type(batas) != int or batas <= 0: return []
    if batas > len(daftar): batas = len(daftar)
    hasil = []
    posisi = len(daftar) - batas
    while posisi < len(daftar): hasil.append(daftar[posisi]); posisi = posisi + 1
    return hasil

def baca_pesan(daftar, indeks):
    if type(daftar) != list or type(indeks) != int or len(daftar) == 0: return None
    if indeks < 0: indeks = len(daftar) + indeks
    if indeks < 0 or indeks >= len(daftar): return None
    return daftar[indeks]

def jumlah_pesan(daftar):
    if type(daftar) != list: return 0
    return len(daftar)
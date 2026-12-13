"""Riwayat pesan di memori dan penyimpanan JSON Lines. Materi: Pertemuan 2-4, 6, 7, 9, 14."""
import json
import time
from threading import Lock

import config

_KUNCI_FILE = Lock()


def _spasi(huruf):
    return huruf == ' ' or huruf == '\t' or huruf == '\n' or huruf == '\r'


# Buang spasi di awal dan akhir teks.
def rapikan_teks(teks):
    if type(teks) != str:
        return ''
    awal = 0
    akhir = len(teks) - 1
    while awal <= akhir and _spasi(teks[awal]):
        awal = awal + 1
    while akhir >= awal and _spasi(teks[akhir]):
        akhir = akhir - 1
    hasil = ''
    while awal <= akhir:
        hasil = hasil + teks[awal]
        awal = awal + 1
    return hasil


# Periksa apakah nilai boleh dipanggil sebagai fungsi.
def bisa_dipanggil(fungsi):
    tipe = type(fungsi)
    return tipe == type(bisa_dipanggil) or tipe == type(print)


# Buat satu item pesan yang seragam untuk kedua antarmuka.
def buat_item_pesan(pengirim, teks, keluar=False, waktu=None, balas=None):
    pengirim = rapikan_teks(pengirim)
    teks = rapikan_teks(teks)
    if pengirim == '' or teks == '':
        return None
    if waktu is None:
        waktu = ''
    else:
        waktu = rapikan_teks(str(waktu))
    if waktu == '':
        waktu = time.strftime('%H:%M')
    item = {'pengirim': pengirim, 'teks': teks, 'waktu': waktu, 'keluar': bool(keluar)}
    if balas is not None:
        balas = rapikan_teks(str(balas))
        if balas != '':
            item['balas'] = balas
    return item


# Tambahkan satu item pesan ke daftar di memori.
def tambah_pesan(daftar, pengirim, teks, keluar=False, waktu=None, balas=None):
    if type(daftar) != list:
        return None
    item = buat_item_pesan(pengirim, teks, keluar, waktu, balas)
    if item is None:
        return None
    daftar.append(item)
    return item


# Simpan pesan masuk ke daftar di memori.
def simpan_pesan_masuk(daftar, pengirim, teks, waktu=None, balas=None):
    return tambah_pesan(daftar, pengirim, teks, False, waktu, balas)


# Simpan pesan keluar ke daftar di memori.
def simpan_pesan_keluar(daftar, teks, waktu=None, balas=None, pengirim='Anda'):
    return tambah_pesan(daftar, pengirim, teks, True, waktu, balas)


# Ambil sejumlah pesan terakhir dari daftar di memori.
def ambil_riwayat(daftar, batas=10):
    if type(daftar) != list or type(batas) != int or batas <= 0:
        return []
    if batas > len(daftar):
        batas = len(daftar)
    hasil = []
    posisi = len(daftar) - batas
    while posisi < len(daftar):
        hasil.append(daftar[posisi])
        posisi = posisi + 1
    return hasil


# Baca satu item pesan berdasarkan indeks.
def baca_pesan(daftar, indeks):
    if type(daftar) != list or type(indeks) != int or len(daftar) == 0:
        return None
    if indeks < 0:
        indeks = len(daftar) + indeks
    if indeks < 0 or indeks >= len(daftar):
        return None
    return daftar[indeks]


# Hitung jumlah pesan yang sudah tercatat.
def jumlah_pesan(daftar):
    if type(daftar) != list:
        return 0
    return len(daftar)


# Simpan satu pesan ke file JSON Lines beserta arah dan nama lawan bicara.
def simpan(pesan, arah, nama):
    if type(pesan) != dict:
        return False
    if arah != 'masuk' and arah != 'keluar':
        return False
    catatan = pesan.copy()
    catatan['arah'] = arah
    catatan['nama'] = nama
    _KUNCI_FILE.acquire()
    try:
        with open(config.FILE_RIWAYAT, 'a', encoding=config.ENC) as file:
            file.write(json.dumps(catatan, ensure_ascii=False) + '\n')
    except OSError:
        return False
    finally:
        _KUNCI_FILE.release()
    return True


# Muat sejumlah pesan terakhir dari file JSON Lines, urut lama ke baru.
def muat(batas=50):
    if type(batas) != int or batas <= 0:
        return []
    catatan = []
    _KUNCI_FILE.acquire()
    try:
        try:
            with open(config.FILE_RIWAYAT, 'r', encoding=config.ENC) as file:
                for baris in file:
                    try:
                        catatan.append(json.loads(baris))
                    except ValueError:
                        pass
        except FileNotFoundError:
            catatan = []
    finally:
        _KUNCI_FILE.release()
    if len(catatan) > batas:
        catatan = catatan[len(catatan) - batas:]
    return catatan

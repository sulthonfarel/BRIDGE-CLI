# Modul: method yang wajib dimiliki tiap antarmuka.
# Techstack: Python stdlib (abc)
from abc import ABC, abstractmethod


class KontrakAntarmuka(ABC):
    # Mulai membaca masukan pengguna dan mengirimkannya ke antrean.
    @abstractmethod
    def mulai(self, antrean):
        pass

    # Tampilkan bahwa pencarian perangkat dimulai.
    @abstractmethod
    def mencari(self):
        pass

    # Tampilkan informasi perangkat yang terhubung.
    @abstractmethod
    def terhubung(self, nama, ip, peran_lawan):
        pass

    # Tampilkan bahwa chat sudah dimulai.
    @abstractmethod
    def chat_dimulai(self, nama):
        pass

    @abstractmethod
    def pesan_masuk(self, nama, pesan):
        pass

    # Tampilkan pesan yang dikirim.
    @abstractmethod
    def pesan_keluar(self, pesan):
        pass

    # Tampilkan informasi biasa.
    @abstractmethod
    def info(self, teks):
        pass

    # Tampilkan informasi kesalahan.
    @abstractmethod
    def error(self, teks):
        pass

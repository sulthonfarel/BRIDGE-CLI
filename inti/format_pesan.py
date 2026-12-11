# Modul: membuat dan memeriksa format pesan BRIDGE.
# Techstack: Python stdlib (time)
import time


# Buat pesan chat dengan waktu saat ini.
def buat_pesan(id, text, source="teks", reply_to=None):
    if not isinstance(text, str):
        raise TypeError("text harus berupa string")

    pesan = {
        "type": "msg",
        "id": id,
        "text": text[:500],
        "time": time.strftime("%H:%M:%S"),
        "reply_to": reply_to,
        "source": source,
    }
    if not validasi(pesan):
        raise ValueError("data pesan tidak valid")
    return pesan


# Periksa pesan chat atau pesan untuk alur koneksi.
def validasi(obj):
    if not isinstance(obj, dict):
        return False

    tipe = obj.get("type")
    if tipe == "hello":
        return (
            isinstance(obj.get("name"), str)
            and obj.get("peran") in ["tunanetra", "tunarungu"]
        )
    if tipe == "lanjut" or tipe == "batal":
        return True
    if tipe != "msg":
        return False

    field_wajib = ["id", "text", "time", "reply_to", "source"]
    for field in field_wajib:
        if field not in obj:
            return False

    if isinstance(obj["id"], bool) or not isinstance(obj["id"], int) or obj["id"] < 0:
        return False
    if not isinstance(obj["text"], str) or len(obj["text"]) > 500:
        return False
    if not obj["text"].isprintable() and obj["text"] != "":
        return False
    if obj["reply_to"] is not None:
        if isinstance(obj["reply_to"], bool) or not isinstance(obj["reply_to"], int):
            return False
    if obj["source"] not in ["teks", "suara"]:
        return False

    waktu = obj["time"].split(":")
    if len(waktu) != 3:
        return False
    if not all(bagian.isdigit() for bagian in waktu):
        return False
    jam, menit, detik = [int(bagian) for bagian in waktu]
    if jam < 0 or jam > 23 or menit < 0 or menit > 59 or detik < 0 or detik > 59:
        return False

    return True
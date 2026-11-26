"""Açık Türkçe SMS veri setini (TurkishSMSCollection) orijinal kaynağından indirir.

Veri seti bu repoya kopyalanmaz; her çalıştırmada kaynağından indirilir.
Kaynak: Karasoy, O. & Ballı, S. - TurkishSMSCollection
https://github.com/onrkrsy/TurkishSMS-Collection

Kullanım:
    python src/download_data.py
"""
from pathlib import Path
import hashlib
import urllib.request

URL = "https://raw.githubusercontent.com/onrkrsy/TurkishSMS-Collection/main/TurkishSMSCollection.csv"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "TurkishSMSCollection.csv"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        print(f"Zaten var: {OUT}")
    else:
        print(f"İndiriliyor: {URL}")
        urllib.request.urlretrieve(URL, OUT)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"Kaydedildi: {OUT} ({OUT.stat().st_size} bayt)")
    print(f"SHA-256: {digest}")


if __name__ == "__main__":
    main()

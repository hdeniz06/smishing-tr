"""SMS metinlerindeki kişisel verileri etiketlerle değiştirir.

Kurallar (docs/veri_toplama_rehberi.md ile aynı):
  - Telefon numaraları          -> <TEL>
  - IBAN                        -> <IBAN>
  - 11 haneli T.C. kimlik no    -> <TCKN>
  - Kart numarası (13-19 hane, 2-6 ile başlayan) -> <KART>  (MERSIS no korunur)
  - E-posta adresi              -> <EPOSTA>
  - 16 haneli MERSIS no         -> <MERSIS> (şirket kimliği; kişisel veri değildir, ancak tek tip hâle getirilir)
  - Bağlantılar: alan adı korunur, yol kısmı <YOL> olur
      (alan adı dolandırıcılık için önemli bir ipucudur)
  - Takip / sipariş / doğrulama kodu gibi uzun harf-rakam dizileri -> <KOD>
  - Kişi adları otomatik yakalanamaz; toplayan kişi elle <AD> yazmalıdır.

Kullanım:
    python src/anonymize.py girdi.csv cikti.csv   # 'text' sütunu anonimleştirilir
    python src/anonymize.py --test                # örnekler üzerinde dener
"""
from __future__ import annotations

import re
import sys

import pandas as pd

URL_RE = re.compile(r"(?i)\b((?:https?://)?(?:www\.)?(?:[a-z0-9-]+\.)+[a-z]{2,})(/[^\s]*)?")
EMAIL_RE = re.compile(r"(?i)\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
IBAN_RE = re.compile(r"(?i)\bTR\s?\d{2}(?:\s?\d{4}){5}\s?\d{2}\b")
CARD_RE = re.compile(r"\b[2-6](?:[ -]?\d){12,18}\b")  # kart no 2-6 ile başlar; 0 ile başlayan MERSIS no etkilenmez
TCKN_RE = re.compile(r"\b[1-9]\d{10}\b")
PHONE_RE = re.compile(r"(?:(?:\+|00)90[\s-]?)?\(?0?\s?[2-58]\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b|\b444[\s-]?\d[\s-]?\d{3}\b")
MERSIS_RE = re.compile(r"\b0\d{15}\b")  # 16 haneli MERSIS no (ticari SMS'lerde zorunlu)
CODE_RE = re.compile(r"\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{8,}\b")


def _url_sub(match: re.Match) -> str:
    domain, path = match.group(1), match.group(2)
    if "@" in match.group(0):
        return match.group(0)
    return domain + ("/<YOL>" if path and len(path) > 1 else "")


def anonymize(text: str) -> str:
    if not isinstance(text, str):
        return text
    t = EMAIL_RE.sub("<EPOSTA>", text)
    t = IBAN_RE.sub("<IBAN>", t)
    t = URL_RE.sub(_url_sub, t)
    t = MERSIS_RE.sub("<MERSIS>", t)
    t = CARD_RE.sub(lambda m: "<KART>" if len(re.sub(r"\D", "", m.group(0))) >= 13 else m.group(0), t)
    t = TCKN_RE.sub("<TCKN>", t)
    t = PHONE_RE.sub("<TEL>", t)
    t = CODE_RE.sub("<KOD>", t)
    return t


EXAMPLES = [
    "Sayin musterimiz, kargonuz adres eksikligi nedeniyle bekletilmektedir. 24 saat icinde guncelleyin: https://ptt-kargo-tr.com/takip?id=AB12CD34EF",
    "e-Devlet: Adiniza 2.450 TL icra dosyasi acilmistir. Itiraz icin hemen arayin 0532 123 45 67",
    "Hesabiniz bloke edildi. Kartiniz 4543 1234 5678 9012 icin dogrulama yapin bit.ly/3xYz9 IBAN TR12 0006 1000 0000 1234 5678 90",
    "Aksam 8de bulusalim mi? ali@example.com adresine attim dosyayi",
]


def main(argv: list[str]) -> None:
    if len(argv) == 2 and argv[1] == "--test":
        for e in EXAMPLES:
            print("ÖNCE :", e)
            print("SONRA:", anonymize(e))
            print()
        return
    if len(argv) != 3:
        print(__doc__)
        sys.exit(1)
    df = pd.read_csv(argv[1])
    df["text"] = df["text"].map(anonymize)
    df.to_csv(argv[2], index=False)
    print(f"{len(df)} mesaj anonimleştirildi -> {argv[2]}")


if __name__ == "__main__":
    main(sys.argv)

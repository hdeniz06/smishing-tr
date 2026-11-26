"""iOS uygulamasındaki açıklama kurallarının (ios/Shared/SuspicionReasons.swift) Python karşılığı.

Python deneylerinde uygulamadaki karar kuralının (model + kurallar) başarısını ölçmek için kullanılır.
Swift dosyası değişirse bu dosya da güncellenmelidir.
"""
from __future__ import annotations

import re

SHORT_LINK_HOSTS = ["bit.ly", "bitly.com", "tinyurl.com", "t.co", "cutt.ly", "goo.gl", "is.gd", "shorturl.at", "rb.gy",
                    "t.ly", "s.id", "tiny.cc", "ow.ly", "kisa.link"]
IMPERSONATED_BRANDS = ["ptt", "yurtiçi", "yurtici", "aras", "mng", "sürat", "surat", "e-devlet", "edevlet", "türkiye.gov",
                       "turkiye.gov", "gib", "sgk", "icra", "emniyet", "jandarma", "gümrük", "gumruk", "turkcell",
                       "vodafone", "türk telekom", "ziraat", "garanti", "akbank", "yapı kredi", "yapikredi", "iş bankası",
                       "isbank", "halkbank", "vakıfbank", "vakifbank", "enpara", "papara", "trendyol", "hepsiburada"]
OFFICIAL_DOMAINS = ["turkiye.gov.tr", "ptt.gov.tr", "gib.gov.tr", "sgk.gov.tr", "yurticikargo.com", "araskargo.com.tr",
                    "mngkargo.com.tr", "ziraatbank.com.tr", "garantibbva.com.tr", "akbank.com", "yapikredi.com.tr",
                    "isbank.com.tr", "trendyol.com", "hepsiburada.com"]
URGENCY = ["acil", "hemen", "son gün", "son gun", "24 saat", "askıya", "askiya", "bloke", "kapatılacak", "kapatilacak",
           "iptal edilecek", "yasal işlem", "yasal islem", "ceza", "haciz"]
CREDENTIAL = ["şifre", "sifre", "doğrulama kodu", "dogrulama kodu", "kart bilgi", "cvv", "t.c. kimlik", "tc kimlik",
              "kimlik numara", "hesap bilgi"]
REWARD = ["kazandınız", "kazandiniz", "ödül", "odul", "hediye", "bonus", "iade", "ücretsiz", "ucretsiz", "çekiliş", "cekilis"]
DOMAIN_RE = re.compile(r"(?:https?://)?(?:www\.)?((?:[a-z0-9-]+\.)+[a-z]{2,})(?:/\S*)?")


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def analyze(message: str) -> list[tuple[str, str]]:
    """(kural_id, 'strong'|'weak') listesi döndürür."""
    t = tr_lower(message)
    domains = DOMAIN_RE.findall(t)
    out = []
    if any(d == h or d.endswith("." + h) for d in domains for h in SHORT_LINK_HOSTS):
        out.append(("shortlink", "strong"))
    brand = next((b for b in IMPERSONATED_BRANDS if re.search(r"(?<!\w)" + re.escape(b) + r"(?!\w)", t)), None)
    unofficial = [d for d in domains if not any(d.endswith(o) for o in OFFICIAL_DOMAINS)]
    if brand and unofficial:
        out.append(("impersonation", "strong"))
    if any(w in t for w in CREDENTIAL):
        out.append(("credential", "strong"))
    if any(w in t for w in URGENCY):
        out.append(("urgency", "weak"))
    if any(w in t for w in REWARD):
        out.append(("reward", "weak"))
    if domains and not out:
        out.append(("link", "weak"))
    return out


def decide(model_label: str, reasons: list[tuple[str, str]]) -> str:
    """Swift'teki SmishingDetector.decide ile aynı: 'fraud' | 'promotion' | 'legit'."""
    strong = sum(1 for _, s in reasons if s == "strong")
    if model_label == "dolandirici":
        return "fraud"
    if model_label in ("spam", "reklam"):
        return "fraud" if strong else "promotion"
    return "fraud" if strong >= 2 else "legit"

"""Veri setinin içerik profilini çıkarır: spam mesajları ne tür mesajlar?

Amaç: açık veri setindeki "spam" sınıfının güncel dolandırıcılık (smishing)
mesajlarını ne ölçüde temsil ettiğini sayısal olarak göstermek.

Kullanım:
    python src/analyze_dataset.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"

PATTERNS = {
    "baglanti_iceren": r"(?i)(?:https?://|www\.|\b[a-z0-9-]+\.(?:com|net|org|tr|co|ly|me|info|link|site|xyz)\b)",
    "kisaltilmis_baglanti": r"(?i)\b(?:bit\.ly|tinyurl|t\.co|cutt\.ly|goo\.gl|is\.gd|shorturl|rb\.gy|t\.ly)\b",
    "dolandiricilik_kelimesi": r"(?i)(?:kargo|icra|e-?devlet|bloke|askıya|askiya|gümrük|gumruk|ceza|doğrula|dogrula|şifre|sifre|kimlik|hesabınız|hesabiniz)",
    "odul_para_kelimesi": r"(?i)(?:kazandınız|kazandiniz|ödül|odul|hediye|bonus|iade|para kazan)",
    "reklam_kelimesi": r"(?i)(?:indirim|kampanya|fırsat|firsat|%\s?\d|\d\s?%|abone|ret yaz|iptal icin|iptal için|sms ile)",
}


def profile(texts: pd.Series) -> dict:
    out = {"n": int(len(texts)), "ortalama_karakter": round(float(texts.str.len().mean()), 1)}
    for k, p in PATTERNS.items():
        out[f"{k}_oran"] = round(float(texts.str.contains(p, regex=True).mean()), 4)
    return out


def main() -> None:
    df = pd.concat([pd.read_csv(DATA / f"public_{p}.csv") for p in ("train", "val", "test")])
    res = {"veri": "TurkishSMSCollection (tekrarlar ayıklanmış)",
           "siniflar": {lab: profile(df[df.label == lab].text) for lab in sorted(df.label.unique())},
           "not": "Oranlar basit kelime/kalıp eşleşmesiyle hesaplanmıştır; yaklaşık bir profildir."}
    # Basit kontrol: sadece mesaj uzunluğuna bakan bir eşik ne kadar başarılı?
    tr = pd.read_csv(DATA / "public_train.csv"); te = pd.read_csv(DATA / "public_test.csv")
    best = max(range(10, 400, 2), key=lambda th: ((tr.text.str.len() > th) == (tr.label == "spam")).mean())
    acc = ((te.text.str.len() > best) == (te.label == "spam")).mean()
    res["sadece_uzunluk_esigi"] = {"esik_karakter": best, "test_dogruluk": round(float(acc), 4),
                                   "aciklama": "Eşik eğitim kümesinde seçildi; mesaj > eşik ise spam denir."}
    team = DATA / "team_all.csv"
    if team.exists():
        t = pd.read_csv(team)
        res["ekip_verisi"] = {lab: profile(t[t.label == lab].text) for lab in sorted(t.label.unique())}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dataset_profile.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

"""Veriyi temizler, tekrarları ayıklar ve eğitim / doğrulama / test olarak böler.

1) Açık veri seti (TurkishSMSCollection): iki sınıf -> spam / normal
2) Ekip tarafından toplanan veri (data/team_collected/*.csv, varsa):
   üç sınıf -> dolandirici / reklam / normal  (anonimleştirilerek okunur)

Bölme: %70 eğitim, %15 doğrulama, %15 test (katmanlı, seed=42).
Tekrar eden mesajlar bölmeden ÖNCE ayıklanır; aynı mesajın hem eğitimde hem
testte bulunması (veri sızıntısı) böylece engellenir.

Kullanım:
    python src/prepare_data.py
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from anonymize import anonymize

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "TurkishSMSCollection.csv"
TEAM_DIR = ROOT / "data" / "team_collected"
OUT = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
SEED = 42
TEAM_LABELS = {"dolandirici", "reklam", "normal"}


def norm_key(text: str) -> str:
    """Tekrar tespiti için: küçük harf, boşlukları sadeleştir, aksanları kaldır."""
    t = unicodedata.normalize("NFKD", text.replace("İ", "i").replace("I", "ı").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", t).strip()


def dedupe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    df["text"] = df["text"].astype(str).str.strip()
    df = df[df["text"].str.len() > 0]
    n0 = len(df)
    df["_k"] = df["text"].map(norm_key)
    conflicts = df.groupby("_k")["label"].nunique()
    conflict_keys = set(conflicts[conflicts > 1].index)
    n_conflict = int(df["_k"].isin(conflict_keys).sum())
    df = df[~df["_k"].isin(conflict_keys)]           # farklı etiketli kopyalar: çıkar
    df = df.drop_duplicates("_k").drop(columns="_k")  # aynı etiketli kopyalar: tekini tut
    return df.reset_index(drop=True), {
        "rows_before": n0,
        "removed_conflicting_label_rows": n_conflict,
        "rows_after": len(df),
    }


def split(df: pd.DataFrame, name: str) -> dict:
    train, rest = train_test_split(df, test_size=0.30, stratify=df["label"], random_state=SEED)
    val, test = train_test_split(rest, test_size=0.50, stratify=rest["label"], random_state=SEED)
    for part, d in (("train", train), ("val", val), ("test", test)):
        d.to_csv(OUT / f"{name}_{part}.csv", index=False)
    return {p: d["label"].value_counts().to_dict() for p, d in (("train", train), ("val", val), ("test", test))}


def load_public() -> pd.DataFrame:
    df = pd.read_csv(RAW, sep=";", on_bad_lines="skip")
    df = df.dropna(subset=["Message", "GroupText"])
    df = df.rename(columns={"Message": "text"})
    df["label"] = df["GroupText"].str.strip().str.lower().map({"spam": "spam", "normal": "normal"})
    return df.dropna(subset=["label"])[["text", "label"]]


def load_team() -> pd.DataFrame | None:
    files = sorted(TEAM_DIR.glob("*.csv"))
    if not files:
        return None
    parts = []
    for f in files:
        d = pd.read_csv(f)
        d.columns = [c.strip().lower() for c in d.columns]
        d["label"] = d["label"].astype(str).str.strip().str.lower()
        bad = d[~d["label"].isin(TEAM_LABELS)]
        if len(bad):
            print(f"UYARI {f.name}: geçersiz etiketli {len(bad)} satır atlandı: {sorted(bad['label'].unique())}")
        d = d[d["label"].isin(TEAM_LABELS)]
        d = d[~d["text"].astype(str).str.startswith("ORNEK - SILIN")]  # şablondaki uydurma örnekler
        d["text"] = d["text"].map(anonymize)
        d["source_file"] = f.name
        parts.append(d[["text", "label", "source_file"]])
    return pd.concat(parts, ignore_index=True)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    stats: dict = {"seed": SEED, "split": "70/15/15 stratified"}

    pub, s = dedupe(load_public())
    stats["public"] = {**s, "label_counts": pub["label"].value_counts().to_dict(), "splits": split(pub, "public")}
    print("Açık veri seti:", json.dumps(stats["public"], ensure_ascii=False))

    team = load_team()
    if team is not None and len(team):
        team, s = dedupe(team)
        team.to_csv(OUT / "team_all.csv", index=False)
        counts = team["label"].value_counts().to_dict()
        stats["team"] = {**s, "label_counts": counts}
        if min(counts.values()) >= 10 and len(counts) == 3:
            stats["team"]["splits"] = split(team, "team")
        else:
            stats["team"]["splits"] = "bölünmedi (her sınıfta en az 10 mesaj gerekli)"
        print("Ekip verisi:", json.dumps(stats["team"], ensure_ascii=False))
    else:
        stats["team"] = "henüz yok"
        print("Ekip verisi henüz yok (data/team_collected/*.csv).")

    (RESULTS / "data_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"İstatistikler: {RESULTS / 'data_stats.json'}")


if __name__ == "__main__":
    main()

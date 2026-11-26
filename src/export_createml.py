"""Apple Create ML ile iPhone modeli eğitmek için CSV dosyaları üretir.

Çıktılar (data/processed/ altında, repoya girmez):
  createml_binary_train.csv / createml_binary_test.csv   -> açık veri, spam / normal
  createml_three_train.csv  / createml_three_test.csv    -> ekip verisi varsa, 3 sınıf

Eğitim+doğrulama kümeleri birleştirilip "train" dosyasına yazılır; Create ML
kendi doğrulama ayrımını içeride yapar. Test kümesi Python deneyleriyle AYNIDIR,
böylece iPhone modelinin sonucu taban modellerle doğrudan karşılaştırılabilir.

Kullanım:
    python src/export_createml.py
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"


def export(prefix: str, out_name: str) -> None:
    train = pd.concat([pd.read_csv(DATA / f"{prefix}_{p}.csv") for p in ("train", "val")])
    test = pd.read_csv(DATA / f"{prefix}_test.csv")
    train[["text", "label"]].to_csv(DATA / f"createml_{out_name}_train.csv", index=False)
    test[["text", "label"]].to_csv(DATA / f"createml_{out_name}_test.csv", index=False)
    print(f"{out_name}: eğitim {len(train)}, test {len(test)} -> {DATA}/createml_{out_name}_*.csv")


if __name__ == "__main__":
    export("public", "binary")
    if (DATA / "team_train.csv").exists():
        export("team", "three")
    else:
        print("Ekip verisi yok; yalnızca 2 sınıflı dosyalar üretildi.")

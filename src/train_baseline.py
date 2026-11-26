"""Klasik makine öğrenmesi taban modelleri: eğitim, ayar ve değerlendirme.

Deney 1 (açık veri, 2 sınıf: spam / normal):
  - MNB   : kelime TF-IDF + Multinomial Naive Bayes
  - LR    : kelime + karakter n-gram TF-IDF + Lojistik Regresyon
  - SVM   : kelime + karakter n-gram TF-IDF + Doğrusal SVM
  Hiperparametre doğrulama kümesinde seçilir, sonuç test kümesinde raporlanır.
  En iyi model için eğitim+doğrulama üzerinde 5 katlı çapraz doğrulama yapılır.

Deney 2 (alanlar arası genelleme, ekip verisi varsa):
  Açık veride eğitilen en iyi model, ekibin topladığı GÜNCEL mesajlarda test edilir:
  dolandırıcılık mesajlarının kaçını "spam" olarak yakalıyor?

Deney 3 (3 sınıf, ekip verisi yeterliyse): dolandirici / reklam / normal.

Çıktılar results/ klasörüne yazılır.

Kullanım:
    python src/train_baseline.py
"""
from __future__ import annotations

import io
import json
import time
from pathlib import Path

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline, make_union
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
MODELS = ROOT / "models"
SEED = 42


def features():
    return make_union(
        TfidfVectorizer(analyzer="word", ngram_range=(1, 2), sublinear_tf=True, min_df=1, lowercase=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True, min_df=2, lowercase=True),
    )


CANDIDATES = {
    "MNB": [(f"alpha={a}", lambda a=a: make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True), MultinomialNB(alpha=a))) for a in (0.01, 0.1, 0.5, 1.0)],
    "LR": [(f"C={c}", lambda c=c: make_pipeline(
        features(), LogisticRegression(C=c, max_iter=2000, random_state=SEED))) for c in (1, 5, 10, 50)],
    "SVM": [(f"C={c}", lambda c=c: make_pipeline(
        features(), LinearSVC(C=c, random_state=SEED))) for c in (0.1, 0.5, 1, 5)],
}


def load(name: str, part: str) -> pd.DataFrame:
    return pd.read_csv(DATA / f"{name}_{part}.csv")


def model_size_kb(model) -> float:
    buf = io.BytesIO()
    joblib.dump(model, buf, compress=3)
    return round(buf.tell() / 1024, 1)


def latency_ms(model, texts: list[str], n: int = 300) -> float:
    """Tek tek mesaj sınıflandırma süresinin medyanı (ms), bu bilgisayarın CPU'sunda."""
    sample = texts[:n]
    for t in sample[:20]:
        model.predict([t])  # ısınma
    times = []
    for t in sample:
        s = time.perf_counter()
        model.predict([t])
        times.append((time.perf_counter() - s) * 1000)
    return round(float(np.median(times)), 3)


def evaluate(model, X, y, labels) -> dict:
    pred = model.predict(X)
    rep = classification_report(y, pred, labels=labels, output_dict=True, zero_division=0, digits=4)
    return {
        "accuracy": round(accuracy_score(y, pred), 4),
        "macro_f1": round(f1_score(y, pred, labels=labels, average="macro", zero_division=0), 4),
        "per_class": {l: {k: round(rep[l][k], 4) for k in ("precision", "recall", "f1-score", "support")} for l in labels},
        "confusion_matrix": {"labels": labels, "matrix": confusion_matrix(y, pred, labels=labels).tolist()},
    }


def plot_cm(model, X, y, labels, title, path):
    fig, ax = plt.subplots(figsize=(4.2, 3.6), dpi=160)
    ConfusionMatrixDisplay.from_predictions(y, model.predict(X), labels=labels, cmap="Blues", ax=ax, colorbar=False)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("Tahmin"); ax.set_ylabel("Gerçek")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def experiment1() -> tuple[dict, object]:
    tr, va, te = (load("public", p) for p in ("train", "val", "test"))
    labels = ["spam", "normal"]
    out = {"dataset": "TurkishSMSCollection (tekrarlar ayıklanmış)", "labels": labels,
           "n_train": len(tr), "n_val": len(va), "n_test": len(te), "models": {}}
    best_name, best_f1, best_model = None, -1.0, None
    for name, grid in CANDIDATES.items():
        tuning = []
        for tag, build in grid:
            m = build().fit(tr.text, tr.label)
            f1 = f1_score(va.label, m.predict(va.text), average="macro")
            tuning.append((f1, tag, build))
        tuning.sort(key=lambda x: -x[0])
        val_f1, tag, build = tuning[0]
        t0 = time.perf_counter(); m = build().fit(tr.text, tr.label); train_s = time.perf_counter() - t0
        res = evaluate(m, te.text, te.label, labels)
        res.update({"selected_hyperparam": tag, "val_macro_f1": round(val_f1, 4),
                    "val_grid": {t: round(f, 4) for f, t, _ in tuning},
                    "train_time_s": round(train_s, 2), "latency_ms_median_cpu": latency_ms(m, te.text.tolist()),
                    "model_size_kb": model_size_kb(m)})
        out["models"][name] = res
        print(f"{name:4s} {tag:10s} val-F1={val_f1:.4f} test-macroF1={res['macro_f1']:.4f} "
              f"acc={res['accuracy']:.4f} lat={res['latency_ms_median_cpu']}ms size={res['model_size_kb']}KB")
        if val_f1 > best_f1:
            best_name, best_f1, best_model, best_build = name, val_f1, m, build

    trva = pd.concat([tr, va])
    cv = cross_val_score(best_build(), trva.text, trva.label, scoring="f1_macro",
                         cv=StratifiedKFold(5, shuffle=True, random_state=SEED))
    out["best_model"] = best_name
    out["best_model_cv5_macro_f1"] = {"mean": round(cv.mean(), 4), "std": round(cv.std(), 4),
                                      "folds": [round(x, 4) for x in cv]}
    plot_cm(best_model, te.text, te.label, labels, f"Deney 1 – {best_name} (test)",
            RESULTS / "exp1_confusion_matrix.png")
    pred = best_model.predict(te.text)
    err = te.assign(pred=pred)[te.label != pred]
    err.to_csv(RESULTS / "exp1_errors.csv", index=False)
    out["n_test_errors_best"] = int(len(err))
    MODELS.mkdir(exist_ok=True)
    joblib.dump(best_model, MODELS / f"exp1_{best_name.lower()}.joblib")
    return out, best_model


def experiment2(model) -> dict | None:
    p = DATA / "team_all.csv"
    if not p.exists():
        return None
    from rules import analyze, decide
    team = pd.read_csv(p)
    pred = model.predict(team.text)
    hyb = np.array([decide(l, analyze(t)) for l, t in zip(pred, team.text)])
    res = {"n": len(team)}
    for lab in ("dolandirici", "reklam", "normal"):
        mask = (team.label == lab).values
        if mask.sum():
            res[f"{lab}_n"] = int(mask.sum())
            res[f"{lab}_flagged_as_spam_rate"] = round(float((pred[mask] == "spam").mean()), 4)
            res[f"{lab}_hybrid"] = {c: round(float((hyb[mask] == c).mean()), 4) for c in ("fraud", "promotion", "legit")}
    team.assign(pred=pred, hybrid=hyb).to_csv(RESULTS / "exp2_predictions.csv", index=False)
    return res


def experiment3() -> dict | None:
    """Ekip verisi, 3 sınıf. Veri küçükse (< 200) tek bölme yerine tekrarlı 5 katlı çapraz doğrulama."""
    p = DATA / "team_all.csv"
    if not p.exists():
        return None
    from sklearn.model_selection import RepeatedStratifiedKFold
    team = pd.read_csv(p)
    labels = ["dolandirici", "reklam", "normal"]
    counts = team.label.value_counts()
    if len(counts) < 3 or counts.min() < 5:
        return None
    out = {"n": len(team), "label_counts": counts.to_dict(),
           "protocol": "5 katlı tabakalı çapraz doğrulama, 10 tekrar (seed=42); ayarlar Deney 1'de seçilenler",
           "models": {}}
    metrics = None
    chosen = json.loads((RESULTS / "baseline_metrics.json").read_text())["exp1"]["models"] \
        if (RESULTS / "baseline_metrics.json").exists() else {}
    for name in ("MNB", "LR", "SVM"):
        tag = chosen.get(name, {}).get("selected_hyperparam") or CANDIDATES[name][0][0]
        build = dict(CANDIDATES[name])[tag]
        rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEED)
        f1s, recs, cm = [], [], np.zeros((3, 3), dtype=int)
        per_class = {l: {"precision": [], "recall": [], "f1-score": []} for l in labels}
        for tr_idx, te_idx in rskf.split(team.text, team.label):
            m = build().fit(team.text.iloc[tr_idx], team.label.iloc[tr_idx])
            y, pr = team.label.iloc[te_idx], m.predict(team.text.iloc[te_idx])
            f1s.append(f1_score(y, pr, labels=labels, average="macro", zero_division=0))
            rep = classification_report(y, pr, labels=labels, output_dict=True, zero_division=0)
            for l in labels:
                for k in per_class[l]:
                    per_class[l][k].append(rep[l][k])
            cm += confusion_matrix(y, pr, labels=labels)
        out["models"][name] = {
            "hyperparam": tag,
            "macro_f1_mean": round(float(np.mean(f1s)), 4), "macro_f1_std": round(float(np.std(f1s)), 4),
            "per_class_mean": {l: {k: round(float(np.mean(v)), 4) for k, v in d.items()} for l, d in per_class.items()},
            "confusion_matrix_summed": {"labels": labels, "matrix": cm.tolist()},
        }
    return out


def to_markdown(r: dict) -> str:
    e1 = r["exp1"]
    lines = ["# Taban model sonuçları", "",
             f"Veri: {e1['dataset']} — eğitim {e1['n_train']}, doğrulama {e1['n_val']}, test {e1['n_test']} mesaj.", "",
             "## Deney 1 – Açık veri seti, 2 sınıf (spam / normal), test kümesi", "",
             "| Model | Seçilen ayar | Doğruluk | Makro F1 | Spam P | Spam R | Spam F1 | Gecikme (ms, CPU) | Boyut (KB) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for n, m in e1["models"].items():
        s = m["per_class"]["spam"]
        lines.append(f"| {n} | {m['selected_hyperparam']} | {m['accuracy']:.4f} | {m['macro_f1']:.4f} | "
                     f"{s['precision']:.4f} | {s['recall']:.4f} | {s['f1-score']:.4f} | "
                     f"{m['latency_ms_median_cpu']} | {m['model_size_kb']} |")
    cv = e1["best_model_cv5_macro_f1"]
    lines += ["", f"En iyi model (doğrulama kümesine göre): **{e1['best_model']}**. "
              f"5 katlı çapraz doğrulama makro F1: {cv['mean']:.4f} ± {cv['std']:.4f}. "
              f"Test kümesindeki hata sayısı: {e1['n_test_errors_best']}.", ""]
    if r.get("exp2"):
        lines += ["## Deney 2 – Açık veride eğitilen modelin ekip verisindeki başarısı", "",
                  "```json", json.dumps(r["exp2"], ensure_ascii=False, indent=2), "```", ""]
    else:
        lines += ["## Deney 2 – Ekip verisi henüz eklenmedi", ""]
    if r.get("exp3"):
        lines += ["## Deney 3 – Ekip verisi, 3 sınıf", "", "```json",
                  json.dumps(r["exp3"], ensure_ascii=False, indent=2), "```", ""]
    lines += ["Gecikme ölçümü bu betiğin çalıştığı bilgisayarın CPU'sunda, tek mesaj için medyan değerdir; "
              "iPhone üzerindeki ölçümler ayrıca raporlanır.", ""]
    return "\n".join(lines)


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    e1, best = experiment1()
    (RESULTS / "baseline_metrics.json").write_text(json.dumps({"exp1": e1}, ensure_ascii=False, indent=2))
    r = {"exp1": e1, "exp2": experiment2(best), "exp3": experiment3()}
    (RESULTS / "baseline_metrics.json").write_text(json.dumps(r, ensure_ascii=False, indent=2))
    (RESULTS / "baseline_results.md").write_text(to_markdown(r))
    print("Sonuçlar: results/baseline_metrics.json, results/baseline_results.md")


if __name__ == "__main__":
    main()

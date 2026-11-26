"""Deney 2a – Güncel dolandırıcılık örnekleriyle alanlar arası genelleme testi.

`data/probe/public_smishing_probe.csv`: haberlerde ve resmi uyarılarda metni yayımlanmış,
gerçek ve güncel Türkçe dolandırıcılık SMS'leri (kaynak bağlantılarıyla, anonimleştirilmiş).

Soru: Açık veri setinde (TurkishSMSCollection) eğitilen modeller bu mesajların kaçını yakalıyor?
  - "spam" olarak işaretlenen oran (modelin yakalama oranı / recall)
  - Uygulamadaki karar kuralıyla (model + açıklama kuralları) "dolandırıcılık" denen oran
  - Aynı karar kuralının açık test kümesindeki NORMAL mesajlarda yanlış alarm oranı

Kullanım:
    python src/evaluate_probe.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from rules import analyze, decide
from train_baseline import CANDIDATES, DATA, RESULTS, load

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "data" / "probe" / "public_smishing_probe.csv"


def main() -> None:
    probe = pd.read_csv(PROBE)
    tr = pd.concat([load("public", "train"), load("public", "val")])
    te = load("public", "test")
    metrics = json.loads((RESULTS / "baseline_metrics.json").read_text())["exp1"]["models"]
    normals = te[te.label == "normal"].text

    out = {"probe_n": len(probe), "probe_categories": probe["category"].value_counts().to_dict(),
           "n_sources": int(probe["source_url"].nunique()), "models": {}}
    rows = []
    for name, grid in CANDIDATES.items():
        tag = metrics[name]["selected_hyperparam"]
        build = dict(grid)[tag]
        m = build().fit(tr.text, tr.label)  # deney 1'de seçilen ayar, eğitim+doğrulama ile
        p_probe = m.predict(probe.text)
        p_norm = m.predict(normals)
        hyb_probe = [decide(l, analyze(t)) for l, t in zip(p_probe, probe.text)]
        hyb_norm = [decide(l, analyze(t)) for l, t in zip(p_norm, normals)]
        res = {
            "model_spam_rate_on_probe": round(float((p_probe == "spam").mean()), 4),
            "hybrid_fraud_rate_on_probe": round(sum(h == "fraud" for h in hyb_probe) / len(probe), 4),
            "hybrid_flagged_rate_on_probe": round(sum(h != "legit" for h in hyb_probe) / len(probe), 4),
            "model_false_alarm_on_public_normals": round(float((p_norm == "spam").mean()), 4),
            "hybrid_false_alarm_on_public_normals": round(sum(h != "legit" for h in hyb_norm) / len(normals), 4),
            "per_category_model_spam_rate": {c: round(float((p_probe[probe.category == c] == "spam").mean()), 4)
                                             for c in sorted(probe.category.unique())},
        }
        out["models"][name] = res
        rows.append(probe.assign(model=name, model_pred=p_probe, hybrid=hyb_probe))
        print(name, json.dumps(res, ensure_ascii=False))

    rules_only = [any(s == "strong" for _, s in analyze(t)) for t in probe.text]
    rules_norm = [any(s == "strong" for _, s in analyze(t)) for t in normals]
    out["rules_only"] = {"strong_signal_rate_on_probe": round(sum(rules_only) / len(probe), 4),
                         "strong_signal_rate_on_public_normals": round(sum(rules_norm) / len(normals), 4)}
    print("Yalnızca kurallar:", out["rules_only"])

    # Deney 3b: güncel ekip verisiyle (3 sınıf) eğitilen modeller kamuya açık örneklerde
    team_path = DATA / "team_all.csv"
    if team_path.exists():
        team = pd.read_csv(team_path)
        if team.label.nunique() == 3:
            out["team_trained"] = {}
            for name, grid in CANDIDATES.items():
                tag = metrics[name]["selected_hyperparam"]
                m = dict(grid)[tag]().fit(team.text, team.label)
                pr = m.predict(probe.text)
                out["team_trained"][name] = {
                    "fraud_rate": round(float((pr == "dolandirici").mean()), 4),
                    "reklam_rate": round(float((pr == "reklam").mean()), 4),
                    "normal_rate": round(float((pr == "normal").mean()), 4),
                    "per_category_fraud_rate": {c: round(float((pr[probe.category == c] == "dolandirici").mean()), 4)
                                                for c in sorted(probe.category.unique())},
                }
                print("ekip verisiyle eğitilen", name, out["team_trained"][name]["fraud_rate"])
    pd.concat(rows).to_csv(RESULTS / "exp2a_probe_predictions.csv", index=False)
    (RESULTS / "exp2a_probe_metrics.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("Sonuçlar: results/exp2a_probe_metrics.json")


if __name__ == "__main__":
    main()

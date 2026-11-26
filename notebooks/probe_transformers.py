# Colab'da berturk_finetune.ipynb çalıştırıldıktan SONRA, aynı oturumda çalıştırılır:
#   exec(open("/content/smishing-tr/notebooks/probe_transformers.py").read())
# Notebook'taki TextDS, predict_cpu, SEED vb. tanımları kullanır.
# Amaç: açık veride ince ayarlanan Transformer modellerinin kamuya açık güncel
# dolandırıcılık SMS'lerinde (data/probe) kaçını "spam" olarak yakaladığını ölçmek (Deney 2a).
import json
import pandas as pd
from sklearn.metrics import f1_score
from transformers import (AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments,
                          Trainer, DataCollatorWithPadding)


def _train_only(model_name, epochs=3, lr=3e-5, bs=32):
    tr, va = (pd.read_csv(f"data/processed/public_{p}.csv") for p in ("train", "val"))
    labels = sorted(tr.label.unique())
    l2i = {l: i for i, l in enumerate(labels)}
    tok = AutoTokenizer.from_pretrained(model_name)
    mk = lambda d: TextDS(tok(d.text.tolist(), truncation=True, max_length=128), d.label.map(l2i).tolist())
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=len(labels))
    args = TrainingArguments(output_dir="out_probe", num_train_epochs=epochs, learning_rate=lr,
                             per_device_train_batch_size=bs, per_device_eval_batch_size=64, weight_decay=0.01,
                             eval_strategy="epoch", save_strategy="epoch", load_best_model_at_end=True,
                             metric_for_best_model="macro_f1", save_total_limit=1, fp16=(DEVICE == "cuda"),
                             report_to="none", seed=SEED)
    trainer = Trainer(model=model, args=args, train_dataset=mk(tr), eval_dataset=mk(va),
                      data_collator=DataCollatorWithPadding(tok),
                      compute_metrics=lambda ev: {"macro_f1": f1_score(ev.label_ids, ev.predictions.argmax(-1), average="macro")})
    trainer.train()
    return trainer.model.float(), tok, labels


_probe = pd.read_csv("data/probe/public_smishing_probe.csv")
probe_results = {"probe_n": len(_probe), "models": {}}
for _mn in ["dbmdz/bert-base-turkish-cased", "dbmdz/distilbert-base-turkish-cased"]:
    _m, _tok, _labels = _train_only(_mn)
    _pred = pd.Series([_labels[i] for i in predict_cpu(_m, _tok, _probe.text.tolist())])
    probe_results["models"][_mn] = {
        "spam_rate": round(float((_pred == "spam").mean()), 4),
        "per_category_spam_rate": {c: round(float((_pred[_probe.category.values == c] == "spam").mean()), 4)
                                   for c in sorted(_probe.category.unique())},
    }
with open("transformer_probe_metrics.json", "w") as _f:
    json.dump(probe_results, _f, ensure_ascii=False, indent=2)
print("PROBE_JSON=" + json.dumps(probe_results, ensure_ascii=False))
print("METRICS_JSON=" + json.dumps(json.load(open("transformer_metrics.json")), ensure_ascii=False))

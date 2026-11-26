# Colab'da sonuçları kısa satırlar hâlinde yazdırır (ekrandan okunabilmesi için).
import json
R = json.load(open("transformer_metrics.json"))
for r in R["results"]:
    for v in ("fp32", "int8_dynamic"):
        m = r[v]
        print(f'{r["model"].split("/")[-1]} | {v} | acc={m["accuracy"]} | f1={m["macro_f1"]} | '
              f'spamP={m["per_class"]["spam"]["precision"]} | spamR={m["per_class"]["spam"]["recall"]} | '
              f'mb={m["size_mb"]} | ms={m["cpu_latency_ms_median"]} | gpu_s={r["train_time_s_gpu"]}')
print("META", json.dumps(R["meta"], ensure_ascii=False))
P = json.load(open("transformer_probe_metrics.json"))
for k, v in P["models"].items():
    print("PROBE", k.split("/")[-1], "n=", P["probe_n"], "spam_rate=", v["spam_rate"])
    for c, x in v["per_category_spam_rate"].items():
        print("   ", c, x)

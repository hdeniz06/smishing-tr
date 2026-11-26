# Taban model sonuçları

Veri: TurkishSMSCollection (tekrarlar ayıklanmış) — eğitim 3313, doğrulama 710, test 711 mesaj.

## Deney 1 – Açık veri seti, 2 sınıf (spam / normal), test kümesi

| Model | Seçilen ayar | Doğruluk | Makro F1 | Spam P | Spam R | Spam F1 | Gecikme (ms, CPU) | Boyut (KB) |
|---|---|---|---|---|---|---|---|---|
| MNB | alpha=0.01 | 0.9747 | 0.9745 | 0.9570 | 0.9974 | 0.9767 | 0.65 | 801.8 |
| LR | C=10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.191 | 1144.4 |
| SVM | C=0.5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.087 | 1065.0 |

En iyi model (doğrulama kümesine göre): **LR**. 5 katlı çapraz doğrulama makro F1: 0.9975 ± 0.0028. Test kümesindeki hata sayısı: 0.

## Deney 2 – Açık veride eğitilen modelin ekip verisindeki başarısı

```json
{
  "n": 53,
  "dolandirici_n": 22,
  "dolandirici_flagged_as_spam_rate": 0.9545,
  "dolandirici_hybrid": {
    "fraud": 0.3182,
    "promotion": 0.6364,
    "legit": 0.0455
  },
  "reklam_n": 16,
  "reklam_flagged_as_spam_rate": 0.9375,
  "reklam_hybrid": {
    "fraud": 0.3125,
    "promotion": 0.625,
    "legit": 0.0625
  },
  "normal_n": 15,
  "normal_flagged_as_spam_rate": 0.5333,
  "normal_hybrid": {
    "fraud": 0.0667,
    "promotion": 0.4667,
    "legit": 0.4667
  }
}
```

## Deney 3 – Ekip verisi, 3 sınıf

```json
{
  "n": 53,
  "label_counts": {
    "dolandirici": 22,
    "reklam": 16,
    "normal": 15
  },
  "protocol": "5 katlı tabakalı çapraz doğrulama, 10 tekrar (seed=42); ayarlar Deney 1'de seçilenler",
  "models": {
    "MNB": {
      "hyperparam": "alpha=0.01",
      "macro_f1_mean": 0.9576,
      "macro_f1_std": 0.0607,
      "per_class_mean": {
        "dolandirici": {
          "precision": 1.0,
          "recall": 0.95,
          "f1-score": 0.9717
        },
        "reklam": {
          "precision": 0.947,
          "recall": 1.0,
          "f1-score": 0.9693
        },
        "normal": {
          "precision": 0.9467,
          "recall": 0.9333,
          "f1-score": 0.9318
        }
      },
      "confusion_matrix_summed": {
        "labels": [
          "dolandirici",
          "reklam",
          "normal"
        ],
        "matrix": [
          [
            209,
            1,
            10
          ],
          [
            0,
            160,
            0
          ],
          [
            0,
            10,
            140
          ]
        ]
      }
    },
    "LR": {
      "hyperparam": "C=10",
      "macro_f1_mean": 0.9493,
      "macro_f1_std": 0.061,
      "per_class_mean": {
        "dolandirici": {
          "precision": 0.9847,
          "recall": 0.95,
          "f1-score": 0.9627
        },
        "reklam": {
          "precision": 0.945,
          "recall": 1.0,
          "f1-score": 0.9686
        },
        "normal": {
          "precision": 0.9487,
          "recall": 0.9067,
          "f1-score": 0.9165
        }
      },
      "confusion_matrix_summed": {
        "labels": [
          "dolandirici",
          "reklam",
          "normal"
        ],
        "matrix": [
          [
            209,
            1,
            10
          ],
          [
            0,
            160,
            0
          ],
          [
            4,
            10,
            136
          ]
        ]
      }
    },
    "SVM": {
      "hyperparam": "C=0.5",
      "macro_f1_mean": 0.9493,
      "macro_f1_std": 0.061,
      "per_class_mean": {
        "dolandirici": {
          "precision": 0.9847,
          "recall": 0.95,
          "f1-score": 0.9627
        },
        "reklam": {
          "precision": 0.945,
          "recall": 1.0,
          "f1-score": 0.9686
        },
        "normal": {
          "precision": 0.9487,
          "recall": 0.9067,
          "f1-score": 0.9165
        }
      },
      "confusion_matrix_summed": {
        "labels": [
          "dolandirici",
          "reklam",
          "normal"
        ],
        "matrix": [
          [
            209,
            1,
            10
          ],
          [
            0,
            160,
            0
          ],
          [
            4,
            10,
            136
          ]
        ]
      }
    }
  }
}
```

Gecikme ölçümü bu betiğin çalıştığı bilgisayarın CPU'sunda, tek mesaj için medyan değerdir; iPhone üzerindeki ölçümler ayrıca raporlanır.

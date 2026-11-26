# Taban model sonuçları

Veri: TurkishSMSCollection (tekrarlar ayıklanmış) — eğitim 3313, doğrulama 710, test 711 mesaj.

## Deney 1 – Açık veri seti, 2 sınıf (spam / normal), test kümesi

| Model | Seçilen ayar | Doğruluk | Makro F1 | Spam P | Spam R | Spam F1 | Gecikme (ms, CPU) | Boyut (KB) |
|---|---|---|---|---|---|---|---|---|
| MNB | alpha=0.01 | 0.9747 | 0.9745 | 0.9570 | 0.9974 | 0.9767 | 0.763 | 801.8 |
| LR | C=10 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.494 | 1144.4 |
| SVM | C=0.5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.413 | 1065.0 |

En iyi model (doğrulama kümesine göre): **LR**. 5 katlı çapraz doğrulama makro F1: 0.9975 ± 0.0028. Test kümesindeki hata sayısı: 0.

## Deney 2 – Ekip verisi henüz eklenmedi

Gecikme ölçümü bu betiğin çalıştığı bilgisayarın CPU'sunda, tek mesaj için medyan değerdir; iPhone üzerindeki ölçümler ayrıca raporlanır.

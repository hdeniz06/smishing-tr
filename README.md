# smishing-tr

**Türkçe SMS Oltalama (Smishing) Mesajlarının Cihaz Üzerinde Çalışan Yapay Zekâ ile Tespiti: Gizliliği Koruyan Bir Mobil Uygulama**

İstanbul Sağlık ve Teknoloji Üniversitesi, Bilgisayar Mühendisliği, Araştırma Projesi (2026-2027 Güz)
Danışman: Dr. Kemal Çağrı Serdaroğlu
Ekip: Heval Deniz İzol, Nevzat Aydemir, Ayşe Fulya Konuralp

## Amaç

Türkiye'de yaygınlaşan SMS dolandırıcılığını, mesaj içeriğini telefondan dışarı göndermeden tespit eden bir iOS uygulaması geliştirmek.
Projede üç yaklaşım doğruluk, hız, model boyutu ve gizlilik açısından karşılaştırılır:

1. Klasik makine öğrenmesi (TF-IDF + Naive Bayes / Lojistik Regresyon / Doğrusal SVM)
2. BERTurk ince ayarı (Transformer)
3. Cihaz içi küçük model (Create ML ve damıtılmış/nicemlenmiş Transformer)

## Depo yapısı

```
src/
  download_data.py      açık veri setini orijinal kaynağından indirir
  anonymize.py          telefon, IBAN, TCKN, kart, e-posta, bağlantı yolu vb. etiketler
  prepare_data.py       temizleme, tekrar ayıklama, 70/15/15 katmanlı bölme (seed=42)
  analyze_dataset.py    veri setinin içerik profili
  train_baseline.py     klasik ML deneyleri (Deney 1-3)
  export_createml.py    Create ML için CSV dışa aktarımı
notebooks/
  berturk_finetune.ipynb   BERTurk ve DistilBERTurk ince ayarı (Colab, GPU)
ios/                    SwiftUI uygulaması + SMS filtre uzantısı (bkz. ios/README.md)
docs/                   veri toplama rehberi, etiketleme kılavuzu
results/                deney çıktıları (metrikler, karışıklık matrisleri)
```

## Hızlı başlangıç

```bash
pip install -r requirements.txt
python src/download_data.py
python src/prepare_data.py
python src/analyze_dataset.py
python src/train_baseline.py
```

Transformer deneyleri: `notebooks/berturk_finetune.ipynb` dosyasını Google Colab'da T4 GPU ile açıp **Tümünü çalıştır**.
iOS uygulaması: [`ios/README.md`](ios/README.md).

## Veri

| Kaynak | İçerik | Not |
|---|---|---|
| [TurkishSMSCollection](https://github.com/onrkrsy/TurkishSMS-Collection) (Karasoy & Ballı) | 4.751 SMS (spam / normal); tekrarlar ayıklandıktan sonra 4.734 | Repoya kopyalanmaz, betikle indirilir. |
| Ekip tarafından toplanan güncel SMS'ler | dolandirici / reklam / normal | Gizlilik nedeniyle repoda yer almaz. Bkz. [`docs/veri_toplama_rehberi.md`](docs/veri_toplama_rehberi.md). |

## Güncel sonuçlar

Ayrıntılar: [`results/baseline_results.md`](results/baseline_results.md), [`results/dataset_profile.json`](results/dataset_profile.json).

**Deney 1: açık veri seti, 2 sınıf, test kümesi (711 mesaj)**

| Model | Doğruluk | Makro F1 | Gecikme (ms, CPU) | Boyut (KB) |
|---|---|---|---|---|
| TF-IDF + Multinomial NB | 0,9747 | 0,9745 | 0,76 | 802 |
| TF-IDF (kelime + karakter) + Lojistik Regresyon | 1,0000 | 1,0000 | 1,49 | 1.144 |
| TF-IDF (kelime + karakter) + Doğrusal SVM | 1,0000 | 1,0000 | 1,41 | 1.065 |

En iyi model için 5 katlı çapraz doğrulama makro F1: 0,9975 ± 0,0028.

**Bu sonuçların yorumu:** Açık veri seti klasik yöntemlerle neredeyse tamamen ayrılabiliyor. Yalnızca mesaj uzunluğuna bakan
bir eşik bile test kümesinde %95,1 doğruluk veriyor. Spam sınıfındaki mesajların yaklaşık %66'sı reklam ifadeleri içerirken
yalnızca %9'u kargo, icra, e-Devlet, şifre gibi dolandırıcılık ifadeleri içeriyor (`results/dataset_profile.json`).
Bu nedenle veri seti, güncel dolandırıcılık mesajlarını temsil etmekte yetersiz kalıyor. Projenin güncel veri toplama ve
alanlar arası genelleme (Deney 2) adımları bu boşluğu ölçmek için tasarlanmıştır.

**Deney 2a: kamuya açık 46 güncel dolandırıcılık SMS'i** ([`data/probe/`](data/probe/), yalnızca test)

| Model | Spam olarak işaretlenen | Açık test kümesindeki normal mesajlarda yanlış alarm |
|---|---|---|
| TF-IDF + Multinomial NB | %69,6 | %5,1 |
| TF-IDF + Lojistik Regresyon | %26,1 | %0,0 |
| TF-IDF + Doğrusal SVM | %28,3 | %0,0 |

Açık test kümesinde hatasız olan Lojistik Regresyon, güncel dolandırıcılık mesajlarının yalnızca %26,1'ini yakalıyor.
Sahte hukuk bürosu / HGS borcu / e-tebligat mesajlarında bu oran 1/25. Bu mesajların çoğu bağlantı yerine geri arama istiyor.
Ayrıntılar: [`results/exp2a_probe_metrics.json`](results/exp2a_probe_metrics.json).

## Gizlilik

- Uygulama mesajları yalnızca cihaz üzerinde sınıflandırır; filtre uzantısı ağ isteği yapmaz.
- Ekip tarafından toplanan mesajlar anonimleştirilir ve repoya eklenmez.

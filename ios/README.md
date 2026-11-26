# iOS uygulaması: SmishingTR

SwiftUI ana uygulama ve `ILMessageFilterExtension` tabanlı SMS filtre uzantısı.
Sınıflandırma tamamen cihazda yapılır; mesajlar hiçbir sunucuya gönderilmez.

```
ios/
├── SmishingTR/                      # Ana uygulama hedefi
│   ├── SmishingTRApp.swift
│   └── ContentView.swift            # Kontrol Et / Performans / Kurulum sekmeleri
├── MessageFilterExtension/          # SMS filtre uzantısı hedefi
│   └── MessageFilterExtension.swift
├── Shared/                          # HER İKİ hedefe de eklenecek dosyalar
│   ├── SmishingDetector.swift       # Core ML (NLModel) sınıflandırıcı + karar kuralı
│   └── SuspicionReasons.swift       # Kullanıcıya gösterilen Türkçe gerekçeler
└── CreateML/
    └── train_classifier.swift       # macOS'ta Create ML ile .mlmodel eğitir
```

## Kurulum (Xcode 15+, iOS 17+)

1. **Modeli eğitin** (repo kökünde, Mac'te):
   ```bash
   pip install -r requirements.txt
   python src/download_data.py && python src/prepare_data.py && python src/export_createml.py
   swift ios/CreateML/train_classifier.swift \
       data/processed/createml_binary_train.csv data/processed/createml_binary_test.csv \
       ios/SmishingClassifier.mlmodel maxent
   ```
   Komut eğitim, doğrulama ve test doğruluğunu yazdırır. Bu çıktıyı rapor için saklayın.
   İsterseniz Create ML uygulamasında Text Classifier şablonuyla aynı CSV'leri kullanarak da eğitebilirsiniz.

2. **Xcode projesi:** File > New > Project > iOS App, adı `SmishingTR`, arayüz SwiftUI.
   Xcode'un oluşturduğu `ContentView.swift` ve `SmishingTRApp.swift` dosyalarını bu klasördekilerle değiştirin.

3. **Filtre uzantısı:** File > New > Target > **Message Filter Extension**, adı `MessageFilterExtension`.
   Oluşan `MessageFilterExtension.swift` dosyasını bu klasördekiyle değiştirin.
   Uzantının `Info.plist` dosyasında ağ erişimi gerekmediği için `ILMessageFilterExtensionNetworkURL` anahtarını eklemeyin.

4. **Ortak dosyalar:** `Shared/` içindeki iki dosyayı ve `SmishingClassifier.mlmodel` dosyasını projeye sürükleyin.
   Her biri için File Inspector > Target Membership'te **hem SmishingTR hem MessageFilterExtension** işaretli olmalı.

5. **Cihazda çalıştırın** ve SMS filtresini açın:
   Ayarlar > Uygulamalar > Mesajlar > Bilinmeyenler ve İstenmeyenler > SMS Filtreleme > SmishingTR.
   Filtre yalnızca **rehberde kayıtlı olmayan** göndericilerden gelen mesajlara uygulanır.

## Rapor için ölçülecekler

- **Performans** sekmesi: 1.000 sınıflandırmanın medyan ve p95 süresi (ms). Cihaz modelini ve iOS sürümünü not edin.
- `SmishingClassifier.mlmodel` dosya boyutu (KB/MB).
- **Kontrol Et** sekmesinden birkaç örnek mesajın ekran görüntüsü ve filtrelenmiş bir SMS'in Mesajlar uygulamasındaki görünümü.

## Karar kuralı

| Model etiketi | Güçlü ipucu var mı? | Sonuç | Mesajlar klasörü |
|---|---|---|---|
| `dolandirici` | – | Dolandırıcılık şüphesi | İstenmeyen |
| `spam` / `reklam` | Evet | Dolandırıcılık şüphesi | İstenmeyen |
| `spam` / `reklam` | Hayır | Reklam | Promosyonlar |
| `normal` | En az 2 güçlü ipucu | Dolandırıcılık şüphesi | İstenmeyen |
| `normal` | Değil | Normal | Gelen kutusu |

Güçlü ipuçları: kısaltılmış bağlantı, resmi olmayan alan adıyla kurum adı kullanımı, şifre/kart/kimlik bilgisi talebi
(`Shared/SuspicionReasons.swift`).

# Veri Toplama Rehberi (ekip için)

Amaç: telefonlarımıza gelmiş **gerçek ve güncel** SMS'lerden etiketli bir Türkçe veri seti oluşturmak.
Açık veri seti (TurkishSMSCollection) ağırlıklı olarak eski tip reklam mesajlarından oluştuğu için,
güncel dolandırıcılık (smishing) mesajlarını ancak bu şekilde toplayabiliriz.

## Ne toplanacak?

| Etiket | Ne demek | Örnek (uydurma) |
|---|---|---|
| `dolandirici` | Kurum taklidi, sahte bağlantı, kişisel/kart bilgisi isteme, sahte borç/ceza/ödül | "PTT: Kargonuz adres eksikliği nedeniyle bekliyor, güncelleyin: ptt-kargo-tr.com/&lt;YOL&gt;" |
| `reklam` | Gerçek bir firmanın tanıtım/kampanya mesajı (bahis/bonus mesajları dahil, bkz. kılavuz) | "Hafta sonuna özel tüm ürünlerde %30 indirim! Ret için RET yaz 3xxx'e gönder" |
| `normal` | Kişisel mesajlar ve gerçek bilgilendirme/işlem mesajları (OTP, kargo bildirimi, randevu) | "Siparişiniz kargoya verildi, takip no: &lt;KOD&gt;" |

Hedef: kişi başı en az **50 mesaj**, mümkünse 30+ tanesi `dolandirici`.
Kaynak: SMS uygulamasındaki "Bilinmeyen gönderenler" / "İstenmeyen" klasörleri, eski mesajlar.

## Nasıl kaydedilecek?

`data/team_template.csv` dosyasını kopyalayın, adını `ad_soyad.csv` yapın (ör. `nevzat.csv`) ve her satıra bir mesaj yazın:

```
text,label,gonderen_turu,tarih,not
"mesaj metni",dolandirici,bilinmeyen_numara,2026-11,
```

- `text`: mesajın tamamı, olduğu gibi kopyalayın (tırnak içinde).
- `label`: `dolandirici`, `reklam` veya `normal`.
- `gonderen_turu`: `bilinmeyen_numara`, `kisa_numara` (ör. 3xxx), `alfanumerik` (ör. "PTT") veya `rehberde_kayitli`.
- `tarih`: yıl-ay (ör. `2026-11`).
- `not`: emin olmadığınız durumları yazın.

## Gizlilik kuralları (ZORUNLU)

1. **Kişi adları:** mesajda geçen her ad-soyadı elle `<AD>` yapın. Otomatik betik adları yakalayamaz.
2. Telefon, IBAN, T.C. kimlik no, kart no, e-posta, takip kodları `src/anonymize.py` ile otomatik olarak etiketlenir.
   Yine de gözünüze çarpanı elle değiştirin: `<TEL>`, `<IBAN>`, `<TCKN>`, `<KART>`, `<EPOSTA>`, `<KOD>`.
3. Bağlantılarda **alan adı korunur** (ör. `ptt-kargo-tr.com`), çünkü sahte alan adı modelin en önemli ipucudur;
   yol kısmı `<YOL>` olur.
4. Başkasının kişisel yazışmasını onun izni olmadan eklemeyin. `normal` sınıfı için kendi mesajlarınızı kullanın.
5. **Bu dosyalar GitHub'a yüklenmez.** `data/team_collected/` klasörü `.gitignore` içindedir; dosyaları ekip içinde paylaşın.

## Sonra ne olacak?

Dosyalar `data/team_collected/` klasörüne konur ve şu komutlar çalıştırılır:

```bash
python src/prepare_data.py      # anonimleştirir, tekrarları ayıklar, böler
python src/train_baseline.py    # Deney 2 ve Deney 3 otomatik çalışır
python src/analyze_dataset.py
```

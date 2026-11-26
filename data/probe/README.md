# Kamuya açık güncel dolandırıcılık SMS örnekleri (test kümesi)

`public_smishing_probe.csv`: haber sitelerinde, kurum bloglarında ve tüketici şikâyet platformlarında
metni yayımlanmış **86 gerçek Türkçe dolandırıcılık SMS'i**. Her satırda kaynak bağlantısı ve yayın tarihi vardır.

- Yalnızca **test** amacıyla kullanılır (Deney 2a, `src/evaluate_probe.py`); hiçbir modelin eğitiminde kullanılmaz.
- Kişi adları, telefon numaraları ve takip kodları `<AD>`, `<TEL>`, `<KOD>` ile; bağlantı yolları `/<YOL>` ile değiştirilmiştir.
  Alan adları korunmuştur. Kaynakta "(link)" veya "(Sahte Link)" yazan yerler olduğu gibi bırakılmıştır.
- Kaynaktaki yazım hataları ve gizleme hileleri (ör. "Blnance", "htpps", "e-d.E.V.L.E.T") bilerek korunmuştur.

| Kategori | Mesaj |
|---|---|
| e-devlet/icra/ceza | 35 |
| kargo | 17 |
| banka/hesap | 15 |
| odul/kampanya | 4 |
| bahis/bonus | 4 |
| diger | 4 |
| vergi/gumruk | 4 |
| operator/puan | 3 |

**Kısıtlar**
- Haber metinlerinin bir kısmı mesajın yalnızca bir bölümünü aktarır; bu satırlar `source_name` sütununda "mesaj parçası" olarak işaretlidir.
- SMS dışı kanallardan (WhatsApp) geldiği belirtilen ve uzman örneği olarak verilen metinler kümeye alınmamıştır.
- 4 mesaj, ekip üyesinin internette bulduğu ekran görüntülerinden aktarılmıştır (kaynak bağlantısı kaydedilmedi).
- Metinler kaynak sayfalardan bir web okuma aracıyla aktarılmıştır; uzun mesajlar parça parça alınıp birleştirilmiştir.
  Yayımlamadan önce kaynak bağlantılarından birebir kontrol edilmesi önerilir.
- Mesajların çoğu Şikâyetvar'daki kullanıcı alıntılarıdır; dağılım sahte hukuk bürosu / borç mesajları ağırlıklıdır.
- Yalnızca ekran görüntüsü olarak yayımlanmış mesajlar alınamamıştır.
- Bazı yılların (yalnızca gün-ay gösterilen şikâyetlerde) 2026 olduğu varsayılmıştır.

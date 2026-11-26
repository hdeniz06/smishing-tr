# Etiketleme Kılavuzu

Her mesaj üç sınıftan birine atanır: `dolandirici`, `reklam`, `normal`.
Mesajlar iki kişi tarafından **birbirinden bağımsız** etiketlenir; anlaşmazlıklar üçüncü kişiyle karara bağlanır
ve bu kılavuza yeni örnek olarak eklenir.

## Karar sırası

1. **Mesaj sizden bir işlem istiyor mu?** (bağlantıya tıkla, ara, bilgi gönder, ödeme yap)
   - Hayır → büyük ihtimalle `normal` veya `reklam` (adım 3'e geç).
   - Evet → adım 2.
2. **Gönderen iddia ettiği kurum olabilir mi?**
   - Bağlantının alan adı kurumun resmi alan adı değilse (ör. `ptt-kargo-tr.com`, `edevlet-odeme.net`) → `dolandirici`.
   - Kısaltılmış bağlantı + aciliyet/ceza/borç/ödül dili → `dolandirici`.
   - Kart bilgisi, şifre, doğrulama kodu, T.C. kimlik no isteniyor → `dolandirici`.
   - Resmî kurum adı geçiyor ama ödeme veya tıklama baskısı var (icra, gümrük, vergi, ceza) → `dolandirici`.
3. **Ticari tanıtım mı?** Gerçek bir firmanın kampanyası, indirim, abonelik, "RET yaz" ifadesi → `reklam`.
4. Geri kalan her şey (kişisel mesaj, OTP, gerçek kargo/randevu bildirimi) → `normal`.

## Sınırdaki durumlar

| Durum | Etiket | Gerekçe |
|---|---|---|
| Yasa dışı bahis / "deneme bonusu" mesajları | `dolandirici` | Lisanssız hizmet, sahte alan adları ve para talebi içerir. |
| Lisanslı bir firmanın gerçek kampanyası | `reklam` | Tanıtım; kişisel bilgi istemez. |
| "Kazandınız" + bağlantı, kampanyaya katılmadığınız halde | `dolandirici` | Sahte ödül vaadi. |
| Gerçek banka/kargo bildirimi, bağlantı yok veya resmi alan adı | `normal` | Bilgilendirme/işlem mesajı. |
| Emin olunamıyor | `not` sütununa yazın | Etiketleyiciler arası tartışmada karara bağlanır. |

## Etiketleyiciler arası uyum

İki etiketleyicinin uyumu Cohen'in kappa katsayısıyla raporlanır. Hedef: κ ≥ 0,80.

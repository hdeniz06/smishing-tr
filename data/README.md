# Veri

| Kaynak | İçerik | Repoda mı? |
|---|---|---|
| TurkishSMSCollection (Karasoy & Ballı) | 4.751 Türkçe SMS, `Spam` / `Normal` | Hayır. `python src/download_data.py` ile orijinal kaynağından indirilir. |
| Ekip tarafından toplanan SMS'ler | Güncel mesajlar, `dolandirici` / `reklam` / `normal` | Hayır (gizlilik). `data/team_collected/` içinde yerel olarak tutulur. |

- Veri toplama ve gizlilik kuralları: [`docs/veri_toplama_rehberi.md`](../docs/veri_toplama_rehberi.md)
- Etiketleme kuralları: [`docs/etiketleme_kilavuzu.md`](../docs/etiketleme_kilavuzu.md)
- Boş şablon: [`team_template.csv`](team_template.csv) (ilk üç satır uydurma örnektir, silinmelidir)
- `prepare_data.py`, `ORNEK - SILIN` ile başlayan satırları otomatik olarak atlar.

# superlig-analiz

Süper Lig istatistik ve kadro analizleri. Veriler API-Football'dan çekilir.

## Scriptler

| Dosya | Ne yapar |
|---|---|
| `src/puan_durumu.py` | Puan durumunu ekrana yazar |
| `src/veri_cek.py` | Puan durumunu `data/` klasörüne kaydeder |
| `src/oyuncu_cek.py` | Takımların oyuncu istatistiklerini `data/` klasörüne kaydeder |

## Çalıştırma

1. `API_FOOTBALL_KEY` ortam değişkenini tanımla
2. `pip install -r requirements.txt`
3. `python src/puan_durumu.py`
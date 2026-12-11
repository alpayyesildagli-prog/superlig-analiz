"""Büyük Maç Adamı / Küçüklere Aslan görseli (Instagram, 1080x1350), liste düzeni.

data/buyuk_mac_2024.csv'yi (buyuk_mac.py üretir) okur. İki grup:
  ▲ Büyük maç adamları: büyük 4'e karşı reytingi, diğerlerine karşı reytinginden yüksek olanlar
  ▼ Küçüklere aslan: büyüklere karşı reytingi en çok düşenler
Şart (buyuk_mac.py'deki "yeterli" sütunu): oynayabileceği büyük maçların yarısı
(büyük 4 oyuncusu 3, diğerleri 4) ve 8 diğer maç. Kaleciler hariç.

Kullanım: python src/gorsel_buyuk_mac.py
Çıktı:    gorseller/buyuk_mac_2024.png (logolu, prototip: repoya girmez)
"""
import pandas as pd

from gorsel_liste import liste_gorseli
from tema import RENK
from veri import mac_sayisi

import sys

KISI = 8
KAPAK = "--kapak" in sys.argv  # fotoğraflı kapak düzeni: gruplar 5'er kişi
if KAPAK:
    KISI = 5

tablo = pd.read_csv("data/buyuk_mac_2024.csv", encoding="utf-8-sig")
tablo = tablo[tablo["yeterli"] & (tablo["pozisyon"] != "G")].copy()
tablo["ad"] = tablo["oyuncu"]
tablo["alt"] = tablo["takim"] + " · " + tablo["buyuk_mac"].astype(str) + " büyük maç"

lider = tablo.nlargest(1, "fark").iloc[0]
kapak = {"oyuncu_id": int(lider["oyuncu_id"]), "ad": lider["oyuncu"], "etiket": "BÜYÜK MAÇ ADAMI",
         "deger": f"+{lider['fark']:.2f}", "deger_notu": "büyüklere karşı reyting farkı",
         "renk": RENK["az"], "foto_notu": "büyük maçta sevinç anı",
         # Prototip fotoğrafı: Wikimedia Commons, "João Mário (04.08.2021).jpg" (Benfica formasıyla)
         "foto_kaynak": "Fotoğraf: Антон Зайцев · CC BY-SA 3.0 · Wikimedia Commons", "dikey": 0.03} if KAPAK else None

liste_gorseli(
    "gorseller/buyuk_mac_2024" + ("_kapak" if KAPAK else "") + ".png",
    "Büyük Maç Adamı mı?",
    "Büyük 4'e karşı reyting − diğer takımlara karşı reyting\n"
    "Süper Lig 2024-25 · büyük 4 oyuncuları için \"büyük maç\" = diğer üç büyük",
    gruplar=[
        (tablo[tablo["fark"] > 0].nlargest(KISI, "fark"), RENK["az"],
         "▲ BÜYÜK MAÇ ADAMLARI  ·  büyükler gelince parlıyor"),
        (tablo[tablo["fark"] < 0].nsmallest(KISI, "fark"), RENK["fazla"],
         "▼ KÜÇÜKLERE ASLAN  ·  büyükler gelince sönüyor"),
    ],
    sutunlar=[("buyuk_reyting", "Büyüklere\nkarşı", "{:.2f}", True),
              ("diger_reyting", "Diğerlerine\nkarşı", "{:.2f}", False)],
    cubuk=("fark", "Fark", "{:+.2f}"),
    kaynak=f"Veri: API-Football · {mac_sayisi()} maç · 45+ dk · "
           "Min. büyük maçların yarısı + 8 diğer maç · Kaleci hariç",
    kapak=kapak,
)

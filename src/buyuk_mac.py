"""İçerik 2: Büyük Maç Adamı / "Küçüklere Aslan".

Her oyuncunun büyük 4'e (GS, FB, BJK, TS) karşı ortalama reytingi ile diğer
takımlara karşı ortalama reytingi karşılaştırılır. Büyük 4 oyuncuları için
"büyük maç" = diğer üç büyüğe karşı maçlar.

Sadece en az MIN_DAKIKA oynanan maçlar sayılır (kısa süreli oyuna girişler
reytingi oynatır).

Adil şart: büyük 4 oyuncusunun önünde en fazla 6 büyük maç var (3 rakip x 2),
diğerlerinin önünde 8 (4 rakip x 2). Sabit "en az 4 büyük maç" şartı büyük 4
oyuncularını listeden atıyordu. Bu yüzden şart herkes için oynayabileceği büyük
maçların ORAN'ı (varsayılan yarısı): büyük 4 oyuncusu 3, diğerleri 4 maç.

Kullanım: python src/buyuk_mac.py [oran]   (varsayılan 0.5)
Çıktı:    data/buyuk_mac_2024.csv
"""
from ayarlar import SEZON
import sys

import pandas as pd

from veri import BUYUK_DORT, oyuncu_maclari

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

MIN_DAKIKA = 45
ORAN = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
MIN_DIGER = 8
BUYUK_ADLAR = set(BUYUK_DORT.values())

t = oyuncu_maclari()
t = t[(t["dakika"] >= MIN_DAKIKA) & t["reyting"].notna()].copy()
t["buyuk_mac"] = t["rakip_id"].isin(BUYUK_DORT.keys())

ozet = t.groupby("oyuncu_id").agg(
    oyuncu=("oyuncu", "first"),
    takim=("takim", "last"),
    pozisyon=("pozisyon", "first"),
)
for ad, filtre in [("buyuk", t["buyuk_mac"]), ("diger", ~t["buyuk_mac"])]:
    g = t[filtre].groupby("oyuncu_id")
    ozet[f"{ad}_mac"] = g["mac"].count()
    ozet[f"{ad}_reyting"] = g["reyting"].mean().round(2)
    ozet[f"{ad}_ga"] = g["gol"].sum() + g["asist"].sum()
ozet = ozet.fillna({"buyuk_mac": 0, "diger_mac": 0}).astype({"buyuk_mac": int, "diger_mac": int})
ozet["fark"] = (ozet["buyuk_reyting"] - ozet["diger_reyting"]).round(2)
ozet["buyuk_takim"] = ozet["takim"].isin(BUYUK_ADLAR)
ozet["min_buyuk"] = ozet["buyuk_takim"].map({True: 6, False: 8}) * ORAN
ozet["yeterli"] = (ozet["buyuk_mac"] >= ozet["min_buyuk"]) & (ozet["diger_mac"] >= MIN_DIGER)
ozet.to_csv(f"data/buyuk_mac_{SEZON}.csv", encoding="utf-8-sig")

liste = ozet[ozet["yeterli"]]
# Kaleciler ayrı: büyüklere karşı çok şut geldiği için kurtarış ve reytingleri yapısal olarak artıyor
kaleciler = liste[liste["pozisyon"] == "G"]
liste = liste[liste["pozisyon"] != "G"]
sutunlar = ["oyuncu", "takim", "buyuk_mac", "buyuk_reyting", "diger_mac", "diger_reyting", "fark", "buyuk_ga"]
print(f"{t['mac'].nunique()} maç. Şart: oynayabileceği büyük maçların %{ORAN*100:.0f}'i, {MIN_DIGER} diğer maç "
      f"(her biri {MIN_DAKIKA}+ dk). {len(liste)} oyuncu.\n")
print("BÜYÜK MAÇ ADAMLARI (büyüklere karşı daha iyi):")
print(liste.sort_values("fark", ascending=False)[sutunlar].head(10), "\n")
print("KÜÇÜKLERE ASLAN (büyüklere karşı sönükleşen):")
print(liste.sort_values("fark")[sutunlar].head(10), "\n")
print("KALECİLER (ayrı değerlendirilir):")
print(kaleciler.sort_values("fark", ascending=False)[sutunlar[:-1]])

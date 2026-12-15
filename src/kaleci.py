"""Kaleci performansı: kurtarış yüzdesi.

Maç maç oyuncu verisinden (data/maclar/2024) kalecilerin kurtarış ve
yenilen gol sayılarını toplar.
Kurtarış yüzdesi = kurtarış / (kurtarış + yenilen gol)

Not: API'nin takım istatistiklerindeki 'goals_prevented' alanı hatalı
(her maçta iki takıma aynı değer geliyor), bu yüzden kullanılmıyor.
Yenilen gol kendi kalesine atılan golleri ve penaltıları da içerir.

Kullanım: python src/kaleci.py [min_dakika]   (varsayılan 900)
Çıktı: data/kaleci_2024.csv (tüm kaleciler, dakika şartı olmadan)
"""
from ayarlar import SEZON
import json
import sys
from pathlib import Path

import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

KLASOR = Path(f"data/maclar/{SEZON}")

satirlar = []
for dosya in sorted(KLASOR.glob("*.json")):
    with open(dosya, encoding="utf-8") as f:
        mac = json.load(f)
    for takim in mac:
        for oyuncu in takim["players"]:
            ist = oyuncu["statistics"][0]
            if ist["games"]["position"] != "G" or not ist["games"]["minutes"]:
                continue
            satirlar.append({
                "oyuncu_id": oyuncu["player"]["id"],
                "oyuncu": oyuncu["player"]["name"],
                "takim": takim["team"]["name"],
                "dakika": ist["games"]["minutes"],
                "kurtaris": ist["goals"]["saves"] or 0,
                "yenilen": ist["goals"]["conceded"] or 0,
            })

tablo = pd.DataFrame(satirlar)
kaleci = tablo.groupby("oyuncu_id").agg(
    oyuncu=("oyuncu", "first"),
    takim=("takim", "last"),
    mac=("dakika", "count"),
    dakika=("dakika", "sum"),
    kurtaris=("kurtaris", "sum"),
    yenilen=("yenilen", "sum"),
)
kaleci["kurtaris_yuzdesi"] = (100 * kaleci["kurtaris"] / (kaleci["kurtaris"] + kaleci["yenilen"])).round(1)
kaleci["yenilen_90"] = (kaleci["yenilen"] / kaleci["dakika"] * 90).round(2)
kaleci = kaleci.sort_values("kurtaris_yuzdesi", ascending=False)
kaleci.to_csv(f"data/kaleci_{SEZON}.csv", encoding="utf-8-sig")

MIN_DAKIKA = int(sys.argv[1]) if len(sys.argv) > 1 else 900
liste = kaleci[kaleci["dakika"] >= MIN_DAKIKA]
print(f"Toplam {len(kaleci)} kaleci, en az {MIN_DAKIKA} dakika oynayan: {len(liste)}\n")
print("Kurtarış yüzdesine göre:")
print(liste[["oyuncu", "takim", "mac", "dakika", "kurtaris", "yenilen", "kurtaris_yuzdesi", "yenilen_90"]])

"""İçerik 5: Hakem Karnesi.

1) Genel karne: hakem başına maç, ev sahibi galibiyet oranı (fikstürden, tüm maçlar)
   ve maç başına sarı, kırmızı, faul, penaltı, faul başına kart (oyuncu verisinden).
2) Derbi karnesi: büyük 4'ün kendi aralarındaki her maç; hakem, skor, iki tarafın
   kartları, faulleri ve kazandığı penaltılar.

ÖNEMLİ: Sadece rakam verilir, yorum yapılmaz ("X takımı koruyor" gibi ifadeler
hukuki risk taşır). Penaltı sayısı oyuncu verisindeki "penaltı kazandı" alanından gelir.

Kullanım: python src/hakem.py [min_mac]   (varsayılan 8)
Çıktı:    data/hakem_2024.csv, data/derbi_hakem_2024.csv
"""
from ayarlar import SEZON
import sys

import pandas as pd

from veri import BUYUK_DORT, fikstur, oyuncu_maclari

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", None)

MIN_MAC = int(sys.argv[1]) if len(sys.argv) > 1 else 8

f = fikstur()
f["ev_kazandi"] = f["ev_gol"] > f["dep_gol"]

# Maç başına takım toplamları (oyuncu verisi olan maçlar)
o = oyuncu_maclari()
mt = o.groupby(["mac", "takim_id"]).agg(
    sari=("sari", "sum"), kirmizi=("kirmizi", "sum"),
    faul=("faul", "sum"), penalti=("penalti_kazanilan", "sum"),
).reset_index()
mac_top = mt.groupby("mac")[["sari", "kirmizi", "faul", "penalti"]].sum()

# 1) Genel karne
genel = f.groupby("hakem").agg(mac=("mac", "count"), ev_galibiyet=("ev_kazandi", "mean"))
detay = f[["mac", "hakem"]].merge(mac_top, left_on="mac", right_index=True)
d = detay.groupby("hakem").agg(veri_mac=("mac", "count"), sari=("sari", "mean"),
                               kirmizi=("kirmizi", "mean"), faul=("faul", "mean"), penalti=("penalti", "mean"))
genel = genel.join(d)
genel["faul_basina_kart"] = (genel["sari"] + genel["kirmizi"]) / genel["faul"]
genel["ev_galibiyet"] = (100 * genel["ev_galibiyet"]).round(0)
genel = genel.round(2).sort_values("mac", ascending=False)
genel.to_csv(f"data/hakem_{SEZON}.csv", encoding="utf-8-sig")

print(f"Fikstür: {len(f)} maç, oyuncu verisi: {len(mac_top)} maç.\n")
print(f"HAKEM KARNESİ (en az {MIN_MAC} maç; kart/faul/penaltı maç başına):")
liste = genel[genel["mac"] >= MIN_MAC]
print(liste.sort_values("sari", ascending=False), "\n")
print(f"Lig ortalaması: sarı {mac_top['sari'].mean():.2f}, kırmızı {mac_top['kirmizi'].mean():.2f}, "
      f"faul {mac_top['faul'].mean():.1f}, penaltı {mac_top['penalti'].mean():.2f}, "
      f"ev sahibi galibiyeti %{100 * f['ev_kazandi'].mean():.0f}\n")

# 2) Derbi karnesi
derbi = f[f["ev_id"].isin(BUYUK_DORT) & f["dep_id"].isin(BUYUK_DORT)].copy()
taraf = mt.set_index(["mac", "takim_id"])
for yon in ("ev", "dep"):
    for alan in ("sari", "kirmizi", "faul", "penalti"):
        derbi[f"{yon}_{alan}"] = [taraf[alan].get((m, t)) for m, t in zip(derbi["mac"], derbi[f"{yon}_id"])]
derbi["skor"] = derbi["ev_gol"].astype(str) + "-" + derbi["dep_gol"].astype(str)
sutunlar = ["tarih", "ev", "skor", "dep", "hakem", "ev_sari", "dep_sari", "ev_kirmizi", "dep_kirmizi",
            "ev_faul", "dep_faul", "ev_penalti", "dep_penalti"]
derbi = derbi.sort_values("tarih")[sutunlar]
derbi["tarih"] = derbi["tarih"].dt.strftime("%d.%m.%Y")
derbi.to_csv(f"data/derbi_hakem_{SEZON}.csv", encoding="utf-8-sig", index=False)
print(f"DERBİ KARNESİ ({len(derbi)} maç; boş hücre = oyuncu verisi henüz çekilmedi):")
print(derbi.to_string(index=False))

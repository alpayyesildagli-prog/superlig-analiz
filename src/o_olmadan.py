"""İçerik 3: "O Olmadan".

Takım, oyuncu ilk 11'de başladığında ve başlamadığında maç başına kaç puan alıyor?
  ile_ppg    = oyuncu ilk 11'deyken takımın maç başına puanı
  olmadan_ppg = oyuncu ilk 11'de değilken (yedek, sakat, cezalı, kadro dışı)
  fark       = ile_ppg - olmadan_ppg  (+ ise "o olmadan takım düşüyor")

Sezon ortası transferler için oyuncunun o takımdaki dönemi esas alınır:
takımın maç kadrosunda ilk ve son göründüğü tarih arası.

Uyarı: Bu bir korelasyon. Rakip gücü, rotasyon ve sakatlık dönemleri sonucu etkiler;
paylaşımda maç sayıları mutlaka gösterilmeli.

Kullanım: python src/o_olmadan.py [min_olmadan_mac]   (varsayılan 4)
Çıktı:    data/o_olmadan_2024.csv
"""
from ayarlar import SEZON
import sys

import pandas as pd

from veri import oyuncu_maclari

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

MIN_ILE = 8
MIN_OLMADAN = int(sys.argv[1]) if len(sys.argv) > 1 else 4

t = oyuncu_maclari()
takim_maclari = t[["takim_id", "mac", "tarih", "puan"]].drop_duplicates()

satirlar = []
for (oid, tid), o in t.groupby(["oyuncu_id", "takim_id"]):
    donem = takim_maclari[(takim_maclari["takim_id"] == tid)
                          & takim_maclari["tarih"].between(o["tarih"].min(), o["tarih"].max())]
    ilk_11 = set(o.loc[o["ilk_11"], "mac"])
    ile = donem[donem["mac"].isin(ilk_11)]
    olmadan = donem[~donem["mac"].isin(ilk_11)]
    satirlar.append({
        "oyuncu_id": oid,
        "oyuncu": o["oyuncu"].iloc[0],
        "takim": o["takim"].iloc[0],
        "pozisyon": o["pozisyon"].iloc[0],
        "ile_mac": len(ile),
        "ile_ppg": ile["puan"].mean(),
        "olmadan_mac": len(olmadan),
        "olmadan_ppg": olmadan["puan"].mean(),
    })

tablo = pd.DataFrame(satirlar).set_index("oyuncu_id")
tablo["fark"] = tablo["ile_ppg"] - tablo["olmadan_ppg"]
tablo = tablo.round(2)
tablo.to_csv(f"data/o_olmadan_{SEZON}.csv", encoding="utf-8-sig")

liste = tablo[(tablo["ile_mac"] >= MIN_ILE) & (tablo["olmadan_mac"] >= MIN_OLMADAN)]
sutunlar = ["oyuncu", "takim", "ile_mac", "ile_ppg", "olmadan_mac", "olmadan_ppg", "fark"]
print(f"{t['mac'].nunique()} maç. Şart: en az {MIN_ILE} maç ilk 11, {MIN_OLMADAN} maç ilk 11 dışı. "
      f"{len(liste)} oyuncu.\n")
print("O OLMADAN ÇÖKÜYORLAR (ilk 11'deyken takım çok daha fazla puan alıyor):")
print(liste.sort_values("fark", ascending=False)[sutunlar].head(10), "\n")
print("O OLUNCA DAHA KÖTÜ (ilk 11'de değilken takım daha çok puan alıyor):")
print(liste.sort_values("fark")[sutunlar].head(10))

"""İçerik 1: Devre Arası Puan Durumu.

"Maçlar ilk yarıda bitseydi lig nasıl olurdu?" Fikstürdeki devre skorlarından
puan durumu kurar, gerçek puan durumuyla karşılaştırır. Ayrıca:
  geri_donus     = devreyi geride kapatıp kazandığı maç sayısı
  kacan_galibiyet = devreyi önde kapatıp kazanamadığı maç sayısı
API isteği atmaz; fikstür 342 maçın hepsini içerir.

Kullanım: python src/devre_arasi.py
Çıktı:    data/devre_arasi_2024.csv
"""
from ayarlar import SEZON
import pandas as pd

from veri import fikstur, puan

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

f = fikstur()
satirlar = []
for _, m in f.iterrows():
    for takim, a, y, ad, yd in [
        (m["ev"], m["ev_gol"], m["dep_gol"], m["ev_devre"], m["dep_devre"]),
        (m["dep"], m["dep_gol"], m["ev_gol"], m["dep_devre"], m["ev_devre"]),
    ]:
        satirlar.append({
            "takim": takim,
            "puan": puan(a, y),
            "devre_puani": puan(ad, yd),
            "averaj": a - y,
            "atilan": a,
            "devre_averaj": ad - yd,
            "devre_atilan": ad,
            "geri_donus": int(ad < yd and a > y),
            "kacan_galibiyet": int(ad > yd and a <= y),
        })

tablo = pd.DataFrame(satirlar).groupby("takim").agg(
    mac=("puan", "count"),
    puan=("puan", "sum"),
    devre_puani=("devre_puani", "sum"),
    geri_donus=("geri_donus", "sum"),
    kacan_galibiyet=("kacan_galibiyet", "sum"),
    averaj=("averaj", "sum"),
    atilan=("atilan", "sum"),
    devre_averaj=("devre_averaj", "sum"),
    devre_atilan=("devre_atilan", "sum"),
)
tablo["ikinci_yari_etkisi"] = tablo["puan"] - tablo["devre_puani"]  # + ise ikinci yarılar puan getirmiş
# Sıralama: puan, sonra averaj, sonra atılan gol (puan silme cezaları dahil değil)
tablo = tablo.sort_values(["puan", "averaj", "atilan"], ascending=False)
tablo["gercek_sira"] = range(1, len(tablo) + 1)
tablo = tablo.sort_values(["devre_puani", "devre_averaj", "devre_atilan"], ascending=False)
tablo.insert(0, "devre_sira", range(1, len(tablo) + 1))
tablo["sira_farki"] = tablo["gercek_sira"] - tablo["devre_sira"]  # + ise devre arası tablosunda daha yukarıda

tablo.to_csv(f"data/devre_arasi_{SEZON}.csv", encoding="utf-8-sig")
print(f"{len(f)} maç. Devre arası puan durumu (maçlar ilk yarıda bitseydi):\n")
print(tablo)

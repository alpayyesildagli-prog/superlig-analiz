"""İçerik 1: Devre Arası Puan Durumu.

"Maçlar ilk yarıda bitseydi lig nasıl olurdu?" Fikstürdeki devre skorlarından
puan durumu kurar, gerçek puan durumuyla karşılaştırır. Ayrıca:
  geri_donus     = devreyi geride kapatıp kazandığı maç sayısı
  kacan_galibiyet = devreyi önde kapatıp kazanamadığı maç sayısı
API isteği atmaz; fikstür 342 maçın hepsini içerir.

Kullanım: python src/devre_arasi.py
Çıktı:    data/devre_arasi_2024.csv
"""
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
            "geri_donus": int(ad < yd and a > y),
            "kacan_galibiyet": int(ad > yd and a <= y),
        })

tablo = pd.DataFrame(satirlar).groupby("takim").agg(
    mac=("puan", "count"),
    puan=("puan", "sum"),
    devre_puani=("devre_puani", "sum"),
    geri_donus=("geri_donus", "sum"),
    kacan_galibiyet=("kacan_galibiyet", "sum"),
)
tablo["ikinci_yari_etkisi"] = tablo["puan"] - tablo["devre_puani"]  # + ise ikinci yarılar puan getirmiş
tablo["gercek_sira"] = tablo["puan"].rank(ascending=False, method="min").astype(int)
tablo = tablo.sort_values("devre_puani", ascending=False)
tablo.insert(0, "devre_sira", range(1, len(tablo) + 1))
tablo["sira_farki"] = tablo["gercek_sira"] - tablo["devre_sira"]  # + ise devre arası tablosunda daha yukarıda

tablo.to_csv("data/devre_arasi_2024.csv", encoding="utf-8-sig")
print(f"{len(f)} maç. Devre arası puan durumu (maçlar ilk yarıda bitseydi):\n")
print(tablo)

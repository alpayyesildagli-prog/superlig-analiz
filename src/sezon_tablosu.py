import json 
import sys
from pathlib import Path
import pandas as pd

KLASOR = Path("data/maclar/2024")

satirlar = []
for dosya in sorted(KLASOR.glob("*.json")):
    with open(dosya, encoding="utf-8") as f:
        mac = json.load(f)
    for takim in mac:
        for oyuncu in takim["players"]:
            ist = oyuncu["statistics"][0]
            satirlar.append({
                "mac": dosya.stem,
                "oyuncu_id": oyuncu["player"]["id"],
                "oyuncu": oyuncu["player"]["name"],
                "takim": takim["team"]["name"],
                "pozisyon": ist["games"]["position"],
                "dakika": ist["games"]["minutes"],
                "reyting": ist["games"]["rating"],
                "gol": ist["goals"]["total"],
                "asist": ist["goals"]["assists"],
                "sut": ist["shots"]["total"],
                "isabetli_sut": ist["shots"]["on"],
                "pas": ist["passes"]["total"],
                "isabetli_pas": ist["passes"]["accuracy"],
                "kilit_pas": ist["passes"]["key"],
                "ikili": ist["duels"]["total"],
                "kazanilan_ikili": ist["duels"]["won"],
            })

tablo = pd.DataFrame(satirlar)

# Temizlik
tablo = tablo[tablo["dakika"].notna()]
tablo["reyting"] = pd.to_numeric(tablo["reyting"])
sayilar = ["dakika", "gol", "asist", "sut", "isabetli_sut", "pas",
           "isabetli_pas", "kilit_pas", "ikili", "kazanilan_ikili"]
tablo[sayilar] = tablo[sayilar].apply(pd.to_numeric).fillna(0).astype(int)

# Oyuncu başına sezon toplamları
sezon = tablo.groupby("oyuncu_id").agg(
    oyuncu=("oyuncu", "first"),
    takim=("takim", "last"),
    pozisyon=("pozisyon", "first"),
    mac=("mac", "count"),
    dakika=("dakika", "sum"),
    reyting=("reyting", "mean"),
    gol=("gol", "sum"),
    asist=("asist", "sum"),
    sut=("sut", "sum"),
    kilit_pas=("kilit_pas", "sum"),
)

sezon["reyting"] = sezon["reyting"].round(2)
sezon = sezon.sort_values("reyting", ascending=False)
# 90 dakika başına gol+asist
sezon["ga_90"] = ((sezon["gol"] + sezon["asist"]) / sezon["dakika"] * 90).round(2)
# Tüm oyuncuları CSV'ye kaydet
sezon.to_csv("data/sezon_2024.csv", encoding="utf-8-sig")
print("Kaydedildi: data/sezon_2024.csv,", len(sezon), "oyuncu")

# Dakika şartıyla sıralama
MIN_DAKIKA = int(sys.argv[1]) if len(sys.argv) > 1 else 900
liste = sezon[sezon["dakika"] >= MIN_DAKIKA]

print(f"En az {MIN_DAKIKA} dakika oynayan: {len(liste)} oyuncu")
print(liste[["oyuncu", "takim", "mac", "dakika", "reyting", "gol", "asist"]].head(10))
print("\n90 dakika başına gol+asist:")
print(liste.sort_values("ga_90", ascending=False)[["oyuncu", "takim", "dakika", "gol", "asist", "ga_90"]].head(10))

print("\nPozisyona göre en yüksek reyting:")
for poz in ["G", "D", "M", "F"]:
    print(f"\n{poz}:")
    print(liste[liste["pozisyon"] == poz][["oyuncu", "takim", "reyting"]].head(3))

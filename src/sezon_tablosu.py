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
                "faul": ist["fouls"]["committed"],
                "sari_kart": ist["cards"]["yellow"],
                "kirmizi_kart": ist["cards"]["red"],
            })

tablo = pd.DataFrame(satirlar)

# Temizlik
tablo = tablo[tablo["dakika"].notna()]
tablo["reyting"] = pd.to_numeric(tablo["reyting"])
sayilar = ["dakika", "gol", "asist", "sut", "isabetli_sut", "pas",
           "isabetli_pas", "kilit_pas", "ikili", "kazanilan_ikili",
           "faul", "sari_kart", "kirmizi_kart"]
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
    faul=("faul", "sum"),
    sari_kart=("sari_kart", "sum"),
    kirmizi_kart=("kirmizi_kart", "sum"),
)

sezon["reyting"] = sezon["reyting"].round(2)
sezon = sezon.sort_values("reyting", ascending=False)
# 90 dakika başına gol+asist
sezon["ga_90"] = ((sezon["gol"] + sezon["asist"]) / sezon["dakika"] * 90).round(2)
# 90 dakika başına kilit pas ("fırsat yaratma") ve faul ("faul sıklığı"), toplam kart
sezon["kilit_pas_90"] = (sezon["kilit_pas"] / sezon["dakika"] * 90).round(2)
sezon["faul_90"] = (sezon["faul"] / sezon["dakika"] * 90).round(2)
sezon["kart"] = sezon["sari_kart"] + sezon["kirmizi_kart"]
# Tüm oyuncuları CSV'ye kaydet
sezon.to_csv(f"data/sezon_{SEZON}.csv", encoding="utf-8-sig")
print(f"Kaydedildi: data/sezon_{SEZON}.csv,", len(sezon), "oyuncu")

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

# Adım 6 sıralamaları
print("\nFırsat yaratma - 90 dk başına kilit pas (orta saha):")
orta = liste[liste["pozisyon"] == "M"]
print(orta.sort_values("kilit_pas_90", ascending=False)[["oyuncu", "takim", "dakika", "kilit_pas", "asist", "kilit_pas_90"]].head(10))

print("\nFaul sıklığı - 90 dk başına faul (defans):")
defans = liste[liste["pozisyon"] == "D"]
print(defans.sort_values("faul_90", ascending=False)[["oyuncu", "takim", "dakika", "faul", "faul_90"]].head(10))

print("\nEn çok kart görenler:")
print(liste.sort_values(["kart", "kirmizi_kart"], ascending=False)[["oyuncu", "takim", "dakika", "sari_kart", "kirmizi_kart"]].head(10))

print("\nEn az kart görenler (kaleciler hariç, eşitlikte en çok oynayan önde):")
saha = liste[liste["pozisyon"] != "G"]
print(saha.sort_values(["kart", "dakika"], ascending=[True, False])[["oyuncu", "takim", "dakika", "sari_kart", "kirmizi_kart"]].head(10))

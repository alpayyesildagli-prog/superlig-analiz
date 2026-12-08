import json
import pandas as pd

DOSYA = "data/maclar/2024/1237849.json"

with open(DOSYA, encoding="utf-8") as f:
    mac = json.load(f)

satirlar = []
for takim in mac:
    for oyuncu in takim["players"]:
        ist = oyuncu["statistics"][0]
        satirlar.append({
            "oyuncu": oyuncu["player"]["name"],
            "takim": takim["team"]["name"],
            "dakika": ist["games"]["minutes"],
            "reyting": ist["games"]["rating"],
            "gol": ist["goals"]["total"],
            "asist": ist["goals"]["assists"],
        })

tablo = pd.DataFrame(satirlar)
# 1) Oyuna girmeyenleri çıkar
tablo = tablo[tablo["dakika"].notna()]

# 2) Boş gol ve asistleri 0 yap
tablo[["gol", "asist"]] = tablo[["gol", "asist"]].fillna(0)

# 3) Reytingi yazıdan sayıya çevir
tablo["reyting"] = pd.to_numeric(tablo["reyting"])
# 4) Dakika, gol, asist tam sayı olsun
tablo[["dakika", "gol", "asist"]] = tablo[["dakika", "gol", "asist"]].astype(int)

print(tablo)
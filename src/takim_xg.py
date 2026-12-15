"""Takım xG analizi.

data/takim_ist/2024/*.json (takim_ist_cek.py çeker) ile
data/fikstur_2024.json'u birleştirir ve üç çıktı üretir:

1. xG tablosu           -> data/takim_xg_2024.csv
2. Hak eden puan durumu -> data/xpts_2024.csv
3. İç saha / deplasman  -> data/ic_dis_2024.csv

Kullanım: python src/takim_xg.py
"""
import json
import math
from pathlib import Path

import pandas as pd

from ayarlar import SEZON  # sezon tek yerden: src/ayarlar.py
FIKSTUR = Path(f"data/fikstur_{SEZON}.json")
IST_KLASORU = Path(f"data/takim_ist/{SEZON}")
EN_COK_GOL = 10  # Poisson hesabında bakılacak en yüksek gol sayısı

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)


def poisson(k, ortalama):
    """Ortalaması 'ortalama' olan bir takımın tam olarak k gol atma olasılığı."""
    return math.exp(-ortalama) * ortalama ** k / math.factorial(k)


def beklenen_puan(xg_biz, xg_rakip):
    """İki takımın xG'sinden kazanma/beraberlik olasılığını, oradan da beklenen puanı hesaplar."""
    kazanma = beraberlik = 0.0
    for biz in range(EN_COK_GOL + 1):
        for rakip in range(EN_COK_GOL + 1):
            olasilik = poisson(biz, xg_biz) * poisson(rakip, xg_rakip)
            if biz > rakip:
                kazanma += olasilik
            elif biz == rakip:
                beraberlik += olasilik
    return 3 * kazanma + beraberlik


def mac_satirlari():
    """Her maç için iki satır üretir: biri ev sahibi, biri deplasman gözünden."""
    with open(FIKSTUR, encoding="utf-8") as f:
        fikstur = {m["fixture"]["id"]: m for m in json.load(f)}

    satirlar = []
    for dosya in sorted(IST_KLASORU.glob("*.json")):
        mac = fikstur[int(dosya.stem)]
        with open(dosya, encoding="utf-8") as f:
            ist = json.load(f)
        xg = {t["team"]["id"]: float(next(s["value"] for s in t["statistics"] if s["type"] == "expected_goals"))
              for t in ist}

        ev, dep = mac["teams"]["home"], mac["teams"]["away"]
        gol_ev, gol_dep = mac["goals"]["home"], mac["goals"]["away"]
        for takim, rakip, atilan, yenilen, yer in [
            (ev, dep, gol_ev, gol_dep, "İç saha"),
            (dep, ev, gol_dep, gol_ev, "Deplasman"),
        ]:
            puan = 3 if atilan > yenilen else 1 if atilan == yenilen else 0
            satirlar.append({
                "mac": dosya.stem,
                "takim": takim["name"],
                "yer": yer,
                "gol": atilan,
                "yenilen": yenilen,
                "xg": xg[takim["id"]],
                "xga": xg[rakip["id"]],
                "puan": puan,
                "xpts": beklenen_puan(xg[takim["id"]], xg[rakip["id"]]),
            })
    return pd.DataFrame(satirlar)


def ozetle(tablo, grup):
    ozet = tablo.groupby(grup).agg(
        mac=("mac", "count"),
        gol=("gol", "sum"),
        xg=("xg", "sum"),
        yenilen=("yenilen", "sum"),
        xga=("xga", "sum"),
        puan=("puan", "sum"),
        xpts=("xpts", "sum"),
    )
    ozet["gol_eksi_xg"] = ozet["gol"] - ozet["xg"]          # + ise beklenenden çok gol atmış
    ozet["xga_eksi_yenilen"] = ozet["xga"] - ozet["yenilen"]  # + ise beklenenden az gol yemiş
    ozet["puan_eksi_xpts"] = ozet["puan"] - ozet["xpts"]    # + ise hak ettiğinden çok puan almış
    return ozet.round(2)


tablo = mac_satirlari()
print(f"{tablo['mac'].nunique()} maçın takım istatistiği okundu.\n")

genel = ozetle(tablo, "takim")

# 1) xG tablosu
xg_tablo = genel[["mac", "gol", "xg", "gol_eksi_xg", "yenilen", "xga", "xga_eksi_yenilen"]].sort_values("xg", ascending=False)
xg_tablo.to_csv(f"data/takim_xg_{SEZON}.csv", encoding="utf-8-sig")
print("1) xG tablosu (üretilen xG'ye göre):")
print(xg_tablo, "\n")

# 2) Hak eden puan durumu
xpts_tablo = genel[["mac", "puan", "xpts", "puan_eksi_xpts"]].sort_values("xpts", ascending=False)
xpts_tablo.to_csv(f"data/xpts_{SEZON}.csv", encoding="utf-8-sig")
print("2) Hak eden puan durumu (beklenen puana göre):")
print(xpts_tablo, "\n")

# 3) İç saha / deplasman
ic_dis = ozetle(tablo, ["takim", "yer"])[["mac", "gol", "xg", "yenilen", "xga", "puan", "xpts"]]
ic_dis.to_csv(f"data/ic_dis_{SEZON}.csv", encoding="utf-8-sig")
print("3) İç saha / deplasman:")
print(ic_dis)

"""Analizlerin ortak veri yükleyicisi (API isteği atmaz).

fikstur()       -> maç başına bir satır: tarih, hakem, takımlar, devre ve maç sonu skoru
oyuncu_maclari() -> oyuncu-maç başına bir satır: dakika, reyting, ilk 11 mi, rakip,
                    maçın sonucu (takımın aldığı puan) ve temel istatistikler
"""
import json
from pathlib import Path

import pandas as pd

SEZON = 2024
BUYUK_DORT = {645: "Galatasaray", 611: "Fenerbahçe", 549: "Beşiktaş", 998: "Trabzonspor"}
BITMIS = {"FT", "AET", "PEN"}


def puan(atilan, yenilen):
    return 3 if atilan > yenilen else 1 if atilan == yenilen else 0


def fikstur(sezon=SEZON):
    with open(f"data/fikstur_{sezon}.json", encoding="utf-8") as f:
        ham = json.load(f)
    satirlar = []
    for m in ham:
        if m["fixture"]["status"]["short"] not in BITMIS:
            continue
        satirlar.append({
            "mac": m["fixture"]["id"],
            "tarih": pd.Timestamp(m["fixture"]["date"]),
            "hafta": m["league"]["round"].split(" - ")[-1],
            "hakem": m["fixture"]["referee"],
            "ev_id": m["teams"]["home"]["id"],
            "ev": m["teams"]["home"]["name"],
            "dep_id": m["teams"]["away"]["id"],
            "dep": m["teams"]["away"]["name"],
            "ev_gol": m["goals"]["home"],
            "dep_gol": m["goals"]["away"],
            "ev_devre": m["score"]["halftime"]["home"],
            "dep_devre": m["score"]["halftime"]["away"],
        })
    return pd.DataFrame(satirlar)


def takim_adlari(sezon=SEZON):
    """Takım id -> fikstürdeki (Türkçe karakterli) ad."""
    f = fikstur(sezon)
    return {**dict(zip(f["ev_id"], f["ev"])), **dict(zip(f["dep_id"], f["dep"]))}


def oyuncu_maclari(sezon=SEZON):
    fk = fikstur(sezon).set_index("mac")
    satirlar = []
    for dosya in sorted(Path(f"data/maclar/{sezon}").glob("*.json")):
        mac_no = int(dosya.stem)
        m = fk.loc[mac_no]
        with open(dosya, encoding="utf-8") as f:
            mac = json.load(f)
        for takim in mac:
            tid = takim["team"]["id"]
            evde = tid == m["ev_id"]
            atilan, yenilen = (m["ev_gol"], m["dep_gol"]) if evde else (m["dep_gol"], m["ev_gol"])
            for o in takim["players"]:
                ist = o["statistics"][0]
                satirlar.append({
                    "mac": mac_no,
                    "tarih": m["tarih"],
                    "hakem": m["hakem"],
                    "takim_id": tid,
                    "rakip_id": m["dep_id"] if evde else m["ev_id"],
                    "puan": puan(atilan, yenilen),
                    "oyuncu_id": o["player"]["id"],
                    "oyuncu": o["player"]["name"],
                    "pozisyon": ist["games"]["position"],
                    "ilk_11": not ist["games"]["substitute"],
                    "dakika": ist["games"]["minutes"] or 0,
                    "reyting": float(ist["games"]["rating"]) if ist["games"]["rating"] else None,
                    "gol": ist["goals"]["total"] or 0,
                    "asist": ist["goals"]["assists"] or 0,
                    "faul": ist["fouls"]["committed"] or 0,
                    "sari": ist["cards"]["yellow"] or 0,
                    "kirmizi": ist["cards"]["red"] or 0,
                    "penalti_kazanilan": ist["penalty"]["won"] or 0,
                    "penalti_yaptirilan": ist["penalty"]["commited"] or 0,
                })
    tablo = pd.DataFrame(satirlar)
    adlar = takim_adlari(sezon)
    tablo["takim"] = tablo["takim_id"].map(adlar)
    tablo["rakip"] = tablo["rakip_id"].map(adlar)
    return tablo

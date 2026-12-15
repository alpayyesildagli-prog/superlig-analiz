from ayarlar import SEZON
import json
import os
import sys
import time
from pathlib import Path

import requests

API_KEY = os.environ["API_FOOTBALL_KEY"]
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}
DATA_KLASORU = Path("data")
BEKLEME_SANIYE = 7
BITMIS_DURUMLAR = {"FT", "AET", "PEN"}


def bitmis_maclar(sezon):
    with open(DATA_KLASORU / f"fikstur_{sezon}.json", encoding="utf-8") as f:
        fikstur = json.load(f)
    return [m["fixture"]["id"] for m in fikstur if m["fixture"]["status"]["short"] in BITMIS_DURUMLAR]


def maclari_cek(sezon, limit):
    klasor = DATA_KLASORU / "maclar" / str(sezon)
    klasor.mkdir(parents=True, exist_ok=True)

    tum_maclar = bitmis_maclar(sezon)
    eksik = [no for no in tum_maclar if not (klasor / f"{no}.json").exists()]
    print(f"Toplam {len(tum_maclar)} maç, {len(eksik)} tanesi eksik. Bu turda en fazla {limit} tane çekilecek.")

    cekilen = 0
    for mac_no in eksik[:limit]:
        cevap = requests.get(
            f"{BASE_URL}/fixtures/players",
            headers=HEADERS,
            params={"fixture": mac_no},
            timeout=30,
        )
        veri = cevap.json()

        if veri["errors"]:
            print("API hatası, durduruluyor:", veri["errors"])
            break

        with open(klasor / f"{mac_no}.json", "w", encoding="utf-8") as f:
            json.dump(veri["response"], f, ensure_ascii=False, indent=2)
        cekilen += 1
        print(f"  {cekilen}. maç kaydedildi ({mac_no})")
        time.sleep(BEKLEME_SANIYE)

    kalan = len(eksik) - cekilen
    print(f"Bu turda {cekilen} maç çekildi. Kalan: {kalan}")


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    maclari_cek(SEZON, limit)
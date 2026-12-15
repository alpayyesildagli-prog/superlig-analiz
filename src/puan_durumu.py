from ayarlar import SEZON
import os
import sys

import requests

API_KEY = os.environ["API_FOOTBALL_KEY"]
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}
SUPER_LIG = 203


def kalan_hak():
    cevap = requests.get(f"{BASE_URL}/status", headers=HEADERS, timeout=30)
    istek = cevap.json()["response"]["requests"]
    print(f"Bugünkü istek: {istek['current']} / {istek['limit_day']}\n")


def puan_durumu(sezon):
    cevap = requests.get(
        f"{BASE_URL}/standings",
        headers=HEADERS,
        params={"league": SUPER_LIG, "season": sezon},
        timeout=30,
    )
    veri = cevap.json()

    if veri["errors"]:
        print("API hatası:", veri["errors"])
        return
    if not veri["response"]:
        print(f"{sezon} sezonu için veri bulunamadı.")
        return

    tablo = veri["response"][0]["league"]["standings"][0]
    print(f"Süper Lig {sezon}-{sezon + 1} puan durumu\n")
    for takim in tablo:
        print(
            f"{takim['rank']:>2}. {takim['team']['name']:<25}"
            f"{takim['all']['played']:>3} maç {takim['points']:>4} puan"
        )


if __name__ == "__main__":
    sezon = int(sys.argv[1]) if len(sys.argv) > 1 else SEZON
    kalan_hak()
    puan_durumu(sezon)
    
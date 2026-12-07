import os
import sys

import requests

API_KEY = os.environ["API_FOOTBALL_KEY"]
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}


def mac_oyunculari(mac_no):
    cevap = requests.get(
        f"{BASE_URL}/fixtures/players",
        headers=HEADERS,
        params={"fixture": mac_no},
        timeout=30,
    )
    veri = cevap.json()

    if veri["errors"]:
        print("API hatası:", veri["errors"])
        return

    for takim in veri["response"]:
        print(f"\n{takim['team']['name']}")
        for oyuncu in takim["players"]:
            ist = oyuncu["statistics"][0]
            dakika = ist["games"]["minutes"] or 0
            gol = ist["goals"]["total"] or 0
            print(f"  {oyuncu['player']['name']:<25}{dakika:>4} dk  {gol} gol")


if __name__ == "__main__":
    mac_oyunculari(int(sys.argv[1]))
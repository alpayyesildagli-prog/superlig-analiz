import json
import os
import sys
from pathlib import Path

import requests

API_KEY = os.environ["API_FOOTBALL_KEY"]
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}
SUPER_LIG = 203
DATA_KLASORU = Path("data")


def fiksturu_kaydet(sezon):
    cevap = requests.get(
        f"{BASE_URL}/fixtures",
        headers=HEADERS,
        params={"league": SUPER_LIG, "season": sezon},
        timeout=30,
    )
    veri = cevap.json()

    if veri["errors"]:
        print("API hatası:", veri["errors"])
        return

    maclar = veri["response"]
    dosya = DATA_KLASORU / f"fikstur_{sezon}.json"
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(maclar, f, ensure_ascii=False, indent=2)

    ilk = maclar[0]
    print(f"{len(maclar)} maç kaydedildi: {dosya}")
    print(
        f"İlk maç: {ilk['teams']['home']['name']} {ilk['goals']['home']}-"
        f"{ilk['goals']['away']} {ilk['teams']['away']['name']} "
        f"(maç no: {ilk['fixture']['id']})"
    )


if __name__ == "__main__":
    sezon = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
    fiksturu_kaydet(sezon)
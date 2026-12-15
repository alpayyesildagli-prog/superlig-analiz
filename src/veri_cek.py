from ayarlar import SEZON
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


def puan_durumunu_kaydet(sezon):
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

    DATA_KLASORU.mkdir(exist_ok=True)
    dosya = DATA_KLASORU / f"puan_durumu_{sezon}.json"
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)
    print(f"Kaydedildi: {dosya}")


if __name__ == "__main__":
    sezon = int(sys.argv[1]) if len(sys.argv) > 1 else SEZON
    puan_durumunu_kaydet(sezon)
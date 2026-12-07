import json
import os
import sys
import time
from pathlib import Path

import requests

API_KEY = os.environ["API_FOOTBALL_KEY"]
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}
SUPER_LIG = 203
DATA_KLASORU = Path("data")
BEKLEME_SANIYE = 7
SAYFA_SINIRI = 3


def takimlari_oku(sezon):
    dosya = DATA_KLASORU / f"puan_durumu_{sezon}.json"
    with open(dosya, encoding="utf-8") as f:
        veri = json.load(f)
    tablo = veri["response"][0]["league"]["standings"][0]
    return [(satir["team"]["id"], satir["team"]["name"]) for satir in tablo]


def takim_oyunculari(takim_id, sezon):
    oyuncular = []
    sayfa = 1
    toplam_sayfa = 1

    while sayfa <= min(toplam_sayfa, SAYFA_SINIRI):
        cevap = requests.get(
            f"{BASE_URL}/players",
            headers=HEADERS,
            params={"team": takim_id, "league": SUPER_LIG, "season": sezon, "page": sayfa},
            timeout=30,
        )
        veri = cevap.json()
        time.sleep(BEKLEME_SANIYE)

        if veri["errors"]:
            raise RuntimeError(veri["errors"])

        oyuncular.extend(veri["response"])
        toplam_sayfa = veri["paging"]["total"]
        sayfa += 1

    if toplam_sayfa > SAYFA_SINIRI:
        print(f"  Uyarı: {toplam_sayfa} sayfa vardı, sadece {SAYFA_SINIRI} tanesi alındı")
    return oyuncular


def oyunculari_kaydet(sezon):
    takimlar = takimlari_oku(sezon)
    sonuc = {}

    for sira, (takim_id, takim_adi) in enumerate(takimlar, start=1):
        try:
            oyuncular = takim_oyunculari(takim_id, sezon)
        except RuntimeError as hata:
            print(f"API hatası ({takim_adi}):", hata)
            return
        sonuc[takim_adi] = oyuncular
        print(f"{sira:>2}/{len(takimlar)} {takim_adi}: {len(oyuncular)} oyuncu")

    dosya = DATA_KLASORU / f"oyuncular_{sezon}.json"
    with open(dosya, "w", encoding="utf-8") as f:
        json.dump(sonuc, f, ensure_ascii=False, indent=2)
    print(f"Kaydedildi: {dosya}")


if __name__ == "__main__":
    sezon = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
    oyunculari_kaydet(sezon)
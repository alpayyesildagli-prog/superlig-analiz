"""Bitmiş maçların olaylarını (gol dakikaları, kartlar, oyuncu değişiklikleri) çeker.

Her maç için /fixtures/events çağrılır ve sonuç
data/olaylar/<sezon>/<mac_no>.json olarak kaydedilir.
Daha önce çekilmiş maçlar atlanır, kaldığı yerden devam eder.

Günlük kota robotla paylaşıldığı için, başlamadan önce /status ile
bugün kaç istek kaldığına bakar ve en fazla (kalan - YEDEK) kadar çeker.
/status isteği kotadan düşmez.

Kullanım: python src/olay_cek.py [limit]   (varsayılan 90)
"""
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
YEDEK = 1  # elle test vb. için kotada bırakılacak istek


def bitmis_maclar(sezon):
    with open(DATA_KLASORU / f"fikstur_{sezon}.json", encoding="utf-8") as f:
        fikstur = json.load(f)
    return [m["fixture"]["id"] for m in fikstur if m["fixture"]["status"]["short"] in BITMIS_DURUMLAR]


def kalan_kota():
    cevap = requests.get(f"{BASE_URL}/status", headers=HEADERS, timeout=30).json()
    if cevap["errors"]:  # kota dolunca /status da hata döndürüyor
        print("Kota bilgisi alınamadı:", cevap["errors"])
        return 0
    istekler = cevap["response"]["requests"]
    return istekler["limit_day"] - istekler["current"]


def olaylari_cek(sezon, limit):
    klasor = DATA_KLASORU / "olaylar" / str(sezon)
    klasor.mkdir(parents=True, exist_ok=True)

    tum_maclar = bitmis_maclar(sezon)
    eksik = [no for no in tum_maclar if not (klasor / f"{no}.json").exists()]

    kota = kalan_kota()
    limit = max(0, min(limit, kota - YEDEK))
    print(f"Toplam {len(tum_maclar)} maç, {len(eksik)} tanesi eksik. "
          f"Kalan kota {kota}, bu turda en fazla {limit} tane çekilecek.")

    cekilen = 0
    for mac_no in eksik[:limit]:
        cevap = requests.get(
            f"{BASE_URL}/fixtures/events",
            headers=HEADERS,
            params={"fixture": mac_no},
            timeout=30,
        )
        veri = cevap.json()

        if veri["errors"]:
            print("API hatası, durduruluyor:", veri["errors"])
            break
        if not veri["response"]:
            # Olay listesi boşsa (veri henüz yok) kaydetme, sonraki turda tekrar denensin
            print(f"  {mac_no}: olay verisi boş geldi, atlanıyor")
            time.sleep(BEKLEME_SANIYE)
            continue

        with open(klasor / f"{mac_no}.json", "w", encoding="utf-8") as f:
            json.dump(veri["response"], f, ensure_ascii=False, indent=2)
        cekilen += 1
        print(f"  {cekilen}. maç kaydedildi ({mac_no})")
        time.sleep(BEKLEME_SANIYE)

    print(f"Bu turda {cekilen} maç çekildi. Kalan: {len(eksik) - cekilen}")


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else 90
    olaylari_cek(SEZON, limit)

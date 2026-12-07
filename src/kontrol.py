import json
from pathlib import Path

DATA_KLASORU = Path("data")
SUPER_LIG = 203
SEZON = 2024


def dosya_oku(ad):
    with open(DATA_KLASORU / ad, encoding="utf-8") as f:
        return json.load(f)


def kontrol():
    puan = dosya_oku(f"puan_durumu_{SEZON}.json")
    oyuncular = dosya_oku(f"oyuncular_{SEZON}.json")
    tablo = puan["response"][0]["league"]["standings"][0]

    print(f"{'Takım':<22}{'Kayıt':>6}{'Oynayan':>9}{'Dakika':>9}{'Beklenen':>10}{'Oran':>7}")
    for satir in tablo:
        takim = satir["team"]["name"]
        beklenen = satir["all"]["played"] * 90 * 11
        liste = oyuncular[takim]

        oynayan = 0
        toplam_dakika = 0
        for oyuncu in liste:
            for istatistik in oyuncu["statistics"]:
                if istatistik["league"]["id"] != SUPER_LIG:
                    continue
                dakika = istatistik["games"]["minutes"] or 0
                toplam_dakika += dakika
                if dakika > 0:
                    oynayan += 1

        oran = toplam_dakika / beklenen * 100
        print(f"{takim:<22}{len(liste):>6}{oynayan:>9}{toplam_dakika:>9}{beklenen:>10}{oran:>6.0f}%")


if __name__ == "__main__":
    kontrol()
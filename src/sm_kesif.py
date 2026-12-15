"""Sportmonks keşif betiği: anahtar gelince İLK çalıştırılacak betik.

Neyin çalıştığını kendi gözümüzle görmek için:
  1. Süper Lig'i ve güncel sezonu bulur
  2. Sezonun maç listesini çeker (kaç maç oynanmış?)
  3. Son oynanan maçta her "include"u tek tek dener: hangisi planımızda açık, hangisi kapalı?
  4. Açık olanların hepsiyle o maçı çekip data/sm/ornek_mac.json'a kaydeder
  5. Tip tanımlarını (type_id -> "Key Passes" gibi ad) data/sm/tipler.json'a kaydeder
  6. Oyuncu ve takım istatistiklerinde hangi alanların geldiğini, xG olup olmadığını yazar

API kotasından ~20-30 istek harcar (saatte 2.000+ hakkımız var).
Kullanım: python src/sm_kesif.py
"""
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from sportmonks import SUPER_LIG, hepsi, istek

KLASOR = Path("data/sm")
DENENECEKLER = [  # maçla birlikte istenebilecek bağlı veriler
    "participants", "scores", "state", "events", "lineups", "lineups.details",
    "statistics", "referees", "formations", "coaches", "venue", "sidelined",
    "xGFixture", "lineups.xGLineup", "expectedLineups", "periods",
]


def kaydet(ad, veri):
    KLASOR.mkdir(parents=True, exist_ok=True)
    with open(KLASOR / ad, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1)
    print(f"  -> data/sm/{ad}")


print("1) Lig ve sezon")
lig = istek(f"leagues/{SUPER_LIG}", include="currentSeason")["data"]
sezon = lig.get("currentseason") or lig.get("currentSeason") or {}
print(f"  {lig['name']} (id {lig['id']}) · güncel sezon: {sezon.get('name')} (id {sezon.get('id')})")
if not sezon:
    raise SystemExit("Güncel sezon gelmedi: Süper Lig planda seçili mi? MySportmonks'tan kontrol et.")

print("2) Sezonun maçları")
sezon_detay = istek(f"seasons/{sezon['id']}", include="fixtures")["data"]
maclar = sezon_detay.get("fixtures") or []
simdi = datetime.now(timezone.utc).timestamp()
oynanmis = [m for m in maclar if m.get("starting_at_timestamp", 0) < simdi - 3 * 3600]
print(f"  toplam {len(maclar)} maç, oynanmış {len(oynanmis)} · durum kodları: "
      f"{dict(Counter(m.get('state_id') for m in maclar))}")
kaydet("sezon_maclari.json", maclar)
if not oynanmis:
    raise SystemExit("Oynanmış maç bulunamadı.")
son = max(oynanmis, key=lambda m: m["starting_at_timestamp"])
print(f"  örnek maç: {son['name']} · {son['starting_at']} (id {son['id']})")

print("3) Hangi bağlı veriler açık?")
acik = []
for inc in DENENECEKLER:
    try:
        veri = istek(f"fixtures/{son['id']}", include=inc)["data"]
        anahtar = inc.split(".")[0].lower()
        dolu = bool(veri.get(anahtar) or veri.get(inc.split(".")[0]))
        acik.append(inc)
        print(f"  AÇIK   {inc}{'' if dolu else '  (ama boş geldi)'}")
    except RuntimeError as hata:
        print(f"  KAPALI {inc}: {str(hata)[:120]}")

print("4) Örnek maç, açık olan her şeyle")
mac = istek(f"fixtures/{son['id']}", include=";".join(acik))["data"]
kaydet("ornek_mac.json", mac)

print("5) Tip tanımları")
tipler = {t["id"]: t.get("name") for t in hepsi("types", alan="core")}
kaydet("tipler.json", tipler)
ad = lambda tid: tipler.get(tid, f"? ({tid})")

print("6) Gelen alanlar")
kadro = mac.get("lineups") or []
if kadro and kadro[0].get("details"):
    oyuncu = max(kadro, key=lambda o: len(o.get("details") or []))
    print(f"  Oyuncu istatistikleri ({oyuncu.get('player_name')}, {len(oyuncu['details'])} alan):")
    for d in oyuncu["details"]:
        print(f"    {ad(d['type_id']):35s} {d.get('data', {}).get('value')}")
else:
    print("  Oyuncu istatistiği (lineups.details) YOK")
for s in mac.get("statistics") or []:
    print(f"  Takım {s.get('participant_id')}: {ad(s['type_id']):30s} {s.get('data', {}).get('value')}")
for x in mac.get("xgfixture") or mac.get("xGFixture") or []:
    print(f"  xG takım {x.get('participant_id')}: {ad(x['type_id'])} {x.get('data', {}).get('value')}")
print("\nBitti. Çıktının tamamını Claude'a göster.")

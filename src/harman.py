"""Harman istatistik içerikleri: birkaç istatistiği birleştirip yeni bir soru soran tablolar.

Hepsi maç dosyalarındaki oyuncu verisinden (ve Kısır Hakimiyet takım
istatistiklerinden) hesaplanır, API isteği atmaz. Her içerik data/ altına bir CSV yazar:

  1. hem_cok_2024.csv      Hem Çok, Hem Doğru, Hem Dikine (orta saha pas profili)
  2. sirk_silah_2024.csv   Sirk mi, Silah mı? (çalım ve sonuç)
  3. gecit_2024.csv        Geçit Vermeyen (defansın çalımla geçilmesi)
  4. temiz_sert_2024.csv   Temiz Sertler (savunma aksiyonu ve faul)
  5. bitirici_2024.csv     Bitirici mi, Savurgan mı? (isabetli şutu gole çevirme)
  6. kisir_2024.csv        Kısır Hakimiyet (takım: topa sahip olma ve xG)
  7. super_yedek_2024.csv  Süper Yedek (oyuna sonradan girip G+A)

Kullanım: python src/harman.py [min_dakika]   (varsayılan 900)
"""
from ayarlar import SEZON
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from veri import oyuncu_maclari, takim_adlari

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

MIN_DAKIKA = int(sys.argv[1]) if len(sys.argv) > 1 else 900
TOPLANANLAR = ["dakika", "gol", "asist", "faul", "sari", "kirmizi", "penalti_gol", "sut", "isabetli_sut",
               "pas", "isabetli_pas", "kilit_pas", "calim_deneme", "calim_basarili", "gecilme",
               "top_kapma", "blok", "araya_girme", "ikili", "ikili_kazanilan"]


def oyuncu_toplamlari(maclar):
    """Oyuncu başına sezon toplamları. Pozisyon: en çok oynadığı pozisyon."""
    oynayan = maclar[maclar["dakika"] > 0]
    ozet = oynayan.groupby("oyuncu_id").agg(
        oyuncu=("oyuncu", "first"),
        takim=("takim", "last"),
        pozisyon=("pozisyon", lambda p: p.mode().iat[0]),
        mac=("mac", "count"),
        **{a: (a, "sum") for a in TOPLANANLAR},
    )
    return ozet


def doksan(ozet, alan):
    return ozet[alan] / ozet["dakika"] * 90


def hem_cok(ozet):
    """Orta sahalar: pas hacmi, hacme göre beklenenden yüksek isabet, kilit pas.

    Çok pas yapanın isabeti doğal olarak değişir; bu yüzden isabet, orta sahaların
    pas/90 ile isabet % arasındaki doğrusal eğilime göre "beklenen" ile kıyaslanır.
    """
    t = ozet[(ozet["pozisyon"] == "M") & (ozet["dakika"] >= MIN_DAKIKA)].copy()
    t["pas_90"] = doksan(t, "pas")
    t["isabet"] = t["isabetli_pas"] / t["pas"] * 100
    t["kilit_pas_90"] = doksan(t, "kilit_pas")
    egim, kesisim = np.polyfit(t["pas_90"], t["isabet"], 1)
    t["beklenen_isabet"] = kesisim + egim * t["pas_90"]
    t["isabet_farki"] = t["isabet"] - t["beklenen_isabet"]
    # Üç ölçünün z-skoru (lig ortalamasından kaç standart sapma uzakta) toplanır
    z = lambda s: (s - s.mean()) / s.std()
    t["skor"] = z(t["pas_90"]) + z(t["isabet_farki"]) + z(t["kilit_pas_90"])
    t["ucunde_ustte"] = (t["pas_90"] >= t["pas_90"].median()) & (t["isabet_farki"] > 0) & \
                        (t["kilit_pas_90"] >= t["kilit_pas_90"].median())
    # Karşıt tip: çok ve isabetli pas, ama dikine değil
    t["yatay"] = (t["pas_90"] >= t["pas_90"].median()) & (t["isabet_farki"] > 0) & \
                 (t["kilit_pas_90"] < t["kilit_pas_90"].median())
    return t.sort_values("skor", ascending=False)


def sirk_silah(ozet, min_deneme_90=2.0):
    """Çok çalım deneyen orta saha ve forvetler: üretim (90 dk'da kilit pas + isabetli şut).

    Defans hariç: bekin çalımı topu savunmadan çıkarmak içindir, şut/kilit pasla ölçülmez.
    """
    t = ozet[ozet["pozisyon"].isin(["M", "F"]) & (ozet["dakika"] >= MIN_DAKIKA)].copy()
    t["calim_90"] = doksan(t, "calim_deneme")
    t = t[t["calim_90"] >= min_deneme_90].copy()
    t["calim_basari"] = t["calim_basarili"] / t["calim_deneme"] * 100
    t["uretim_90"] = (t["kilit_pas"] + t["isabetli_sut"]) / t["dakika"] * 90
    t["ga_90"] = (t["gol"] + t["asist"]) / t["dakika"] * 90
    return t.sort_values("uretim_90", ascending=False)


def gecit(ozet):
    """Defans oyuncuları: 90 dk'da çalımla geçilme, ikili mücadele kazanma oranıyla birlikte."""
    t = ozet[(ozet["pozisyon"] == "D") & (ozet["dakika"] >= MIN_DAKIKA)].copy()
    t["gecilme_90"] = doksan(t, "gecilme")
    t["ikili_90"] = doksan(t, "ikili")
    t["ikili_kazanma"] = t["ikili_kazanilan"] / t["ikili"] * 100
    return t.sort_values("gecilme_90")


def temiz_sert(ozet):
    """Savunma aksiyonu (top kapma + araya girme + blok) çok, faul az olanlar.

    Ölçü: 10 savunma aksiyonu başına faul. Sadece savunma aksiyonu/90'ı
    kendi pozisyonunun (D, M) ortalamasının üstünde olanlar sıralanır.
    """
    t = ozet[ozet["pozisyon"].isin(["D", "M"]) & (ozet["dakika"] >= MIN_DAKIKA)].copy()
    t["aksiyon"] = t["top_kapma"] + t["araya_girme"] + t["blok"]
    t["aksiyon_90"] = doksan(t, "aksiyon")
    t["faul_90"] = doksan(t, "faul")
    t["kart"] = t["sari"] + t["kirmizi"]
    t["faul_10_aksiyon"] = t["faul"] / t["aksiyon"] * 10
    ortalama = t.groupby("pozisyon")["aksiyon_90"].transform("mean")
    t["sert"] = t["aksiyon_90"] >= ortalama
    return t.sort_values("faul_10_aksiyon")


def bitirici(ozet, min_isabetli=12):
    """Penaltı golleri hariç: isabetli şutların yüzde kaçı gol oldu.

    Atılan penaltılar hem golden hem isabetli şuttan düşülür (penaltı isabetli şut sayılır).
    """
    t = ozet[ozet["pozisyon"] != "G"].copy()
    t["gol_np"] = t["gol"] - t["penalti_gol"]
    t["isabetli_np"] = t["isabetli_sut"] - t["penalti_gol"]
    t = t[t["isabetli_np"] >= min_isabetli].copy()
    t["donusum"] = t["gol_np"] / t["isabetli_np"] * 100
    t["isabet_orani"] = t["isabetli_sut"] / t["sut"] * 100
    return t.sort_values("donusum", ascending=False)


def kisir_hakimiyet():
    """Takım: maç başına topa sahip olma ve üretilen xG (data/takim_ist)."""
    satirlar = []
    for dosya in Path(f"data/takim_ist/{SEZON}").glob("*.json"):
        with open(dosya, encoding="utf-8") as f:
            mac = json.load(f)
        for takim in mac:
            ist = {s["type"]: s["value"] for s in takim["statistics"]}
            if ist.get("expected_goals") is None or ist.get("Ball Possession") is None:
                continue
            satirlar.append({"takim_id": takim["team"]["id"],
                             "sahip": float(str(ist["Ball Possession"]).rstrip("%")),
                             "xg": float(ist["expected_goals"]),
                             "sut": ist.get("Total Shots") or 0})
    t = pd.DataFrame(satirlar).groupby("takim_id").agg(
        mac=("xg", "count"), sahip=("sahip", "mean"), xg=("xg", "mean"), sut=("sut", "mean"))
    t["takim"] = t.index.map(takim_adlari())
    # Topa %10 sahip olma başına üretilen xG: hakimiyetin verimi
    t["xg_10_sahip"] = t["xg"] / t["sahip"] * 10
    return t.sort_values("xg_10_sahip")


def super_yedek(maclar):
    """Oyuna yedek kulübesinden girdiği maçlardaki gol ve asist (o maçtaki her katkı girdikten sonra)."""
    yedek = maclar[~maclar["ilk_11"] & (maclar["dakika"] > 0)]
    t = yedek.groupby("oyuncu_id").agg(
        oyuncu=("oyuncu", "first"), takim=("takim", "last"), pozisyon=("pozisyon", "first"),
        giris=("mac", "count"), dakika=("dakika", "sum"), gol=("gol", "sum"), asist=("asist", "sum"))
    t["ga"] = t["gol"] + t["asist"]
    t["ga_90"] = t["ga"] / t["dakika"] * 90
    takimlar = yedek.groupby("takim").agg(giris=("mac", "count"), dakika=("dakika", "sum"),
                                          gol=("gol", "sum"), asist=("asist", "sum"))
    takimlar["ga"] = takimlar["gol"] + takimlar["asist"]
    return t.sort_values(["ga", "dakika"], ascending=[False, True]), takimlar.sort_values("ga", ascending=False)


if __name__ == "__main__":
    maclar = oyuncu_maclari()
    ozet = oyuncu_toplamlari(maclar)
    print(f"{maclar['mac'].nunique()} maç, min {MIN_DAKIKA} dk.\n")

    sonuc = {
        "hem_cok": hem_cok(ozet),
        "sirk_silah": sirk_silah(ozet),
        "gecit": gecit(ozet),
        "temiz_sert": temiz_sert(ozet),
        "bitirici": bitirici(ozet),
        "kisir": kisir_hakimiyet(),
    }
    sonuc["super_yedek"], yedek_takim = super_yedek(maclar)
    for ad, tablo in sonuc.items():
        tablo.round(3).to_csv(f"data/{ad}_{SEZON}.csv", encoding="utf-8-sig")
    yedek_takim.to_csv(f"data/super_yedek_takim_{SEZON}.csv", encoding="utf-8-sig")

    goster = {
        "hem_cok": ["oyuncu", "takim", "pas_90", "isabet", "beklenen_isabet", "kilit_pas_90", "skor", "ucunde_ustte", "yatay"],
        "sirk_silah": ["oyuncu", "takim", "calim_90", "calim_basari", "uretim_90", "ga_90"],
        "gecit": ["oyuncu", "takim", "gecilme_90", "ikili_90", "ikili_kazanma"],
        "temiz_sert": ["oyuncu", "takim", "pozisyon", "aksiyon_90", "faul_90", "kart", "faul_10_aksiyon", "sert"],
        "bitirici": ["oyuncu", "takim", "sut", "isabetli_np", "gol_np", "donusum"],
        "kisir": ["takim", "mac", "sahip", "xg", "xg_10_sahip"],
        "super_yedek": ["oyuncu", "takim", "giris", "dakika", "gol", "asist", "ga"],
    }
    for ad, sutunlar in goster.items():
        t = sonuc[ad]
        print(f"== {ad} ({len(t)} satır) ==")
        print(t[sutunlar].head(8).round(2))
        print(t[sutunlar].tail(5).round(2), "\n")
    print("== yedek kulübesi (takım) ==")
    print(yedek_takim.head(8))

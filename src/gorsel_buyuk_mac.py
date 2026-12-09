"""Büyük Maç Adamı / Küçüklere Aslan görseli (Instagram, 1080x1350), liste düzeni.

data/buyuk_mac_2024.csv'yi (buyuk_mac.py üretir) okur. İki grup:
  ▲ Büyük maç adamları: büyük 4'e karşı reytingi, diğerlerine karşı reytinginden yüksek olanlar
  ▼ Küçüklere aslan: büyüklere karşı reytingi en çok düşenler
Her satır: sıra, logo, oyuncu (altında takım ve büyük maç sayısı),
büyüklere karşı reyting, diğerlerine karşı reyting, farkı gösteren çubuk.
Kaleciler hariç (büyüklere karşı çok şut gelince reytingleri yapısal olarak artıyor).

Kullanım: python src/gorsel_buyuk_mac.py [min_buyuk_mac]   (varsayılan 4)
Çıktı:    gorseller/buyuk_mac_2024.png (logolu, prototip: repoya girmez)
"""
import sys
from pathlib import Path

import pandas as pd
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch

from tema import RENK, kaydet, logo, yeni_kart

MIN_BUYUK = int(sys.argv[1]) if len(sys.argv) > 1 else 4
MIN_DIGER = 8
KISI = 8  # her gruptan kaç oyuncu

tablo = pd.read_csv("data/buyuk_mac_2024.csv", encoding="utf-8-sig")
tablo = tablo[(tablo["buyuk_mac"] >= MIN_BUYUK) & (tablo["diger_mac"] >= MIN_DIGER) & (tablo["pozisyon"] != "G")]
adamlar = tablo[tablo["fark"] > 0].sort_values("fark", ascending=False).head(KISI)
aslanlar = tablo[tablo["fark"] < 0].sort_values("fark").head(KISI)
en_buyuk = pd.concat([adamlar, aslanlar])["fark"].abs().max()
mac_sayisi = len(list(Path("data/maclar/2024").glob("*.json")))

IYI, KOTU = RENK["az"], RENK["fazla"]  # mavi: büyüklere karşı yükselen, turuncu: sönen

fig, ax = yeni_kart(
    "Büyük Maç Adamı mı?",
    "Büyük 4'e karşı reyting − diğer takımlara karşı reyting\n"
    "Süper Lig 2024-25 · büyük 4 oyuncuları için \"büyük maç\" = diğer üç büyük",
    alan="piksel",
)

# --- Yerleşim (piksel) ---
SOL, SAG = 40, 1040
BASLANGIC_Y = 290
SATIR = 50
GRUP_BASLIGI = 46
GRUP_ARASI = 22
SIRA_X, LOGO_X, AD_X = 82, 116, 146
BUYUK_X, DIGER_X = 640, 760         # sayı sütunlarının sağ kenarı
CUBUK_X, CUBUK_EN = 800, 140        # çubuğun başladığı x ve en uzun boyu
DEGER_X = 1025

# Sütun başlıkları (bir kez, en üstte)
for x, ad in [(BUYUK_X, "Büyüklere\nkarşı"), (DIGER_X, "Diğerlerine\nkarşı"), (DEGER_X, "Fark")]:
    ax.text(x, BASLANGIC_Y - 22, ad, fontsize=12, color=RENK["ikincil"], va="center", ha="right", linespacing=1.15)

y = BASLANGIC_Y
for grup, renk, baslik in [(adamlar, IYI, "▲ BÜYÜK MAÇ ADAMLARI  ·  büyükler gelince parlıyor"),
                           (aslanlar, KOTU, "▼ KÜÇÜKLERE ASLAN  ·  büyükler gelince sönüyor")]:
    yukseklik = GRUP_BASLIGI + SATIR * len(grup) + 8
    ax.add_patch(FancyBboxPatch((SOL, y), SAG - SOL, yukseklik, boxstyle="round,pad=0,rounding_size=16",
                                facecolor=RENK["kart"], edgecolor="none"))
    ax.add_patch(FancyBboxPatch((SOL, y), 7, yukseklik, boxstyle="round,pad=0,rounding_size=3",
                                facecolor=renk, edgecolor="none"))
    ax.text(SOL + 28, y + GRUP_BASLIGI / 2 + 2, baslik, fontsize=15, fontweight="bold", color=renk, va="center")

    for i, (_, s) in enumerate(grup.iterrows()):
        ust = y + GRUP_BASLIGI + i * SATIR
        orta = ust + SATIR / 2
        ax.plot([SOL + 20, SAG - 16], [ust, ust], color=RENK["cizgi"], linewidth=1)

        ax.text(SIRA_X, orta, f"{i + 1}", fontsize=16, fontweight="bold", va="center", ha="right")
        ax.add_artist(AnnotationBbox(OffsetImage(logo(s["takim"]), zoom=32 / 150), (LOGO_X, orta), frameon=False))
        ax.text(AD_X, orta - 9, s["oyuncu"], fontsize=16.5, fontweight="bold", va="center")
        ax.text(AD_X, orta + 12, f"{s['takim']} · {s['buyuk_mac']} büyük maç",
                fontsize=11.5, color=RENK["ikincil"], va="center")

        ax.text(BUYUK_X, orta, f"{s['buyuk_reyting']:.2f}", fontsize=18, fontweight="bold", va="center", ha="right")
        ax.text(DIGER_X, orta, f"{s['diger_reyting']:.2f}", fontsize=16, color=RENK["ikincil"], va="center", ha="right")

        en = CUBUK_EN * abs(s["fark"]) / en_buyuk
        ax.add_patch(FancyBboxPatch((CUBUK_X, orta - 9), max(en, 4), 18, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor=renk, edgecolor="none"))
        isaret = "+" if s["fark"] > 0 else "−"
        ax.text(DEGER_X, orta, f"{isaret}{abs(s['fark']):.2f}", fontsize=15, fontweight="bold", va="center", ha="right")
    y += yukseklik + GRUP_ARASI

kaydet(fig, "gorseller/buyuk_mac_2024.png",
       kaynak=f"Veri: API-Football · ÖN İZLEME {mac_sayisi}/342 maç · 45+ dk · "
              f"Min. {MIN_BUYUK} büyük, {MIN_DIGER} diğer maç · Kaleci hariç · Prototip")

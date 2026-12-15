"""Hak eden puan durumu görseli (Instagram, 1080x1350), liste düzeni.

data/xpts_2024.csv'yi (takim_xg.py üretir) okur ve takımları iki gruba ayırır:
  ▲ Hak ettiğinden fazla puan alanlar (farkı en büyük olan en üstte)
  ▼ Hak ettiğinden az puan alanlar    (farkı en büyük olan en üstte)
Her satır: logo, takım, aldığı puan, hak ettiği puan (xPts), farkı gösteren çubuk.
Okuyucu takımı aramasın, listeyi yukarıdan aşağı okusun diye tasarlandı.

Kullanım: python src/gorsel_xpts.py
Çıktı:    gorseller/xpts_2024.png (logolu, prototip: repoya girmez)
"""
from ayarlar import SEZON, SEZON_ADI
import pandas as pd
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch

from tema import RENK, kaydet, logo, yeni_kart

tablo = pd.read_csv(f"data/xpts_{SEZON}.csv", encoding="utf-8-sig")
tablo["fark"] = tablo["puan"] - tablo["xpts"]
fazla = tablo[tablo["fark"] > 0].sort_values("fark", ascending=False)
az = tablo[tablo["fark"] <= 0].sort_values("fark", ascending=True)  # en çok kaybeden en üstte
mac_sayisi = int(tablo["mac"].max())
en_buyuk_fark = tablo["fark"].abs().max()

fig, ax = yeni_kart(
    "Hak Eden Puan Durumu",
    f"Süper Lig {SEZON_ADI} · ilk {mac_sayisi} hafta\n"
    "Hak ettiği puan (xPts): gol pozisyonlarının kalitesinden (xG) hesaplanır",
    alan="piksel",
)

# --- Yerleşim (piksel) ---
SOL, SAG = 50, 1030
BASLANGIC_Y = 282
SATIR = 45          # bir takım satırının yüksekliği
GRUP_BASLIGI = 44   # grup başlık satırının yüksekliği
GRUP_ARASI = 18
LOGO_X, LOGO_BOYU = 92, 34
AD_X = 128
ALDIGI_X, HAK_X = 560, 680          # sayı sütunlarının sağ kenarı
CUBUK_X, CUBUK_EN = 720, 220        # fark çubuğunun başlangıcı ve en uzun hali


def grup_ciz(y, takimlar, renk, ok, baslik):
    """Bir grubu (başlık + satırlar) y'den başlayarak çizer, bittiği y'yi döndürür."""
    yukseklik = GRUP_BASLIGI + SATIR * len(takimlar) + 10
    ax.add_patch(FancyBboxPatch((SOL, y), SAG - SOL, yukseklik,
                                boxstyle="round,pad=0,rounding_size=14",
                                facecolor=RENK["kart"], edgecolor="none"))
    # Başlık satırı: renkli şerit + açıklama + sütun adları
    ax.add_patch(FancyBboxPatch((SOL + 18, y + 14), 6, 20, boxstyle="round,pad=0,rounding_size=3",
                                facecolor=renk, edgecolor="none"))
    ax.text(SOL + 36, y + 24, f"{ok} {baslik}", fontsize=16, fontweight="bold", va="center")

    y += GRUP_BASLIGI
    for _, satir in takimlar.iterrows():
        orta = y + SATIR / 2
        ax.plot([SOL + 18, SAG - 18], [y, y], color=RENK["cizgi"], linewidth=1)  # satır ayırıcı
        ax.add_artist(AnnotationBbox(OffsetImage(logo(satir["takim"]), zoom=LOGO_BOYU / 150),
                                     (LOGO_X, orta), frameon=False))
        ax.text(AD_X, orta, satir["takim"], fontsize=17, va="center")
        ax.text(ALDIGI_X, orta, f"{satir['puan']:.0f}", fontsize=17, fontweight="bold", va="center", ha="right")
        ax.text(HAK_X, orta, f"{satir['xpts']:.1f}", fontsize=17, color=RENK["ikincil"], va="center", ha="right")
        en = max(4, CUBUK_EN * abs(satir["fark"]) / en_buyuk_fark)
        ax.add_patch(FancyBboxPatch((CUBUK_X, orta - 9), en, 18, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor=renk, edgecolor="none"))
        isaret = "" if abs(satir["fark"]) < 0.05 else ("+" if satir["fark"] > 0 else "−")
        ax.text(CUBUK_X + en + 10, orta, f"{isaret}{abs(satir['fark']):.1f}",
                fontsize=15, fontweight="bold", va="center")
        y += SATIR
    return y + 10


# Sütun adları bir kez, ilk grubun üstünde
for x, ad, hiza in [(ALDIGI_X, "Aldığı puan", "right"), (HAK_X, "Hak ettiği", "right"),
                    (CUBUK_X, "Fark", "left")]:
    ax.text(x, BASLANGIC_Y - 14, ad, fontsize=12.5, color=RENK["ikincil"], va="center", ha=hiza)

y = grup_ciz(BASLANGIC_Y, fazla, RENK["fazla"], "▲", "Hak ettiğinden FAZLA puan alanlar")
grup_ciz(y + GRUP_ARASI, az, RENK["az"], "▼", "Hak ettiğinden AZ puan alanlar")

kaydet(fig, f"gorseller/xpts_{SEZON}.png",
       kaynak="Veri: API-Football · xPts: her maçın xG'sinden Poisson ile hesaplandı · Prototip")

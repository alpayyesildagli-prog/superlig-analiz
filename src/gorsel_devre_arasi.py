""""Maçlar İlk Yarıda Bitseydi" görseli (Instagram, 1080x1350), liste düzeni.

Başlık kullanıcı kararı: "Devre arası puan durumu" sezonun ortasındaki tablo gibi
okunuyordu; her maçın ilk yarı skoru olduğu net olsun diye değiştirildi.

data/devre_arasi_2024.csv'yi (devre_arasi.py üretir) okur. Her satır:
  devre sırası, logo, takım, devre arası puanı, gerçek puanı, gerçek sırası
  (ve kaç basamak değiştiği), ikinci yarıların etkisi (çubuk: + kazanılan, − kaybedilen).

Kullanım: python src/gorsel_devre_arasi.py
Çıktı:    gorseller/devre_arasi_2024.png (logolu, prototip: repoya girmez)
"""
from ayarlar import SEZON, SEZON_ADI
import pandas as pd
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch

from tema import RENK, kaydet, logo, yeni_kart

tablo = pd.read_csv(f"data/devre_arasi_{SEZON}.csv", encoding="utf-8-sig").sort_values("devre_sira")
en_buyuk = tablo["ikinci_yari_etkisi"].abs().max()
KAZANC, KAYIP = RENK["az"], RENK["fazla"]  # mavi: ikinci yarıda kazanılan, turuncu: kaybedilen

fig, ax = yeni_kart(
    "Maçlar İlk Yarıda Bitseydi",
    f"Süper Lig {SEZON_ADI} puan durumu,\nher maçın ilk yarı skoruyla",
    alan="piksel",
)

# --- Yerleşim (piksel) ---
SOL, SAG = 40, 1040
UST = 300                       # tablonun başladığı y
SATIR = 49
SIRA_X, LOGO_X, AD_X = 92, 128, 158
DEVRE_X, GERCEK_X = 480, 575    # sayı sütunlarının sağ kenarı
GSIRA_X, DEGISIM_X = 655, 668
SIFIR_X, YARIM = 862, 100       # ikinci yarı çubuğunun sıfır çizgisi ve en uzun yarı boyu
DEGER_X = 1022

# Kart zemini
ax.add_patch(FancyBboxPatch((SOL, UST - 52), SAG - SOL, SATIR * len(tablo) + 64,
                            boxstyle="round,pad=0,rounding_size=16", facecolor=RENK["kart"], edgecolor="none"))

# Sütun başlıkları
for x, ad, hiza in [(DEVRE_X, "İlk yarı\npuanı", "right"), (GERCEK_X, "Gerçek\npuan", "right"),
                    (GSIRA_X + 32, "Gerçek\nsıra", "right"), (SIFIR_X, "İkinci yarıların\netkisi", "center")]:
    ax.text(x, UST - 26, ad, fontsize=12, color=RENK["ikincil"], va="center", ha=hiza, linespacing=1.15)
# Çubuk sütununun sıfır çizgisi
ax.plot([SIFIR_X, SIFIR_X], [UST + 4, UST + SATIR * len(tablo) - 4], color=RENK["ikincil"], linewidth=1, alpha=0.5)

for i, (_, s) in enumerate(tablo.iterrows()):
    y = UST + i * SATIR
    orta = y + SATIR / 2
    if i:
        ax.plot([SOL + 16, SAG - 16], [y, y], color=RENK["cizgi"], linewidth=1)

    ax.text(SIRA_X, orta, f"{s['devre_sira']}", fontsize=17, fontweight="bold", va="center", ha="right")
    ax.add_artist(AnnotationBbox(OffsetImage(logo(s["takim"]), zoom=32 / 150), (LOGO_X, orta), frameon=False))
    ax.text(AD_X, orta, s["takim"], fontsize=17, va="center")
    ax.text(DEVRE_X, orta, f"{s['devre_puani']}", fontsize=19, fontweight="bold", va="center", ha="right")
    ax.text(GERCEK_X, orta, f"{s['puan']}", fontsize=17, color=RENK["ikincil"], va="center", ha="right")

    # Gerçek sıra ve devre sırasına göre değişim (▲ yukarı çıktı, ▼ aşağı düştü)
    ax.text(GSIRA_X, orta, f"{s['gercek_sira']}.", fontsize=17, color=RENK["ikincil"], va="center", ha="right")
    degisim = s["devre_sira"] - s["gercek_sira"]
    if degisim:
        ok = "▲" if degisim > 0 else "▼"
        ax.text(DEGISIM_X, orta, f"{ok}{abs(degisim)}", fontsize=12.5, color=RENK["metin"], va="center")

    # İkinci yarıların etkisi: sıfırdan sağa (+) ya da sola (−) çubuk
    etki = s["ikinci_yari_etkisi"]
    en = YARIM * abs(etki) / en_buyuk
    if etki:
        x0 = SIFIR_X if etki > 0 else SIFIR_X - en
        ax.add_patch(FancyBboxPatch((x0, orta - 9), max(en, 4), 18, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor=KAZANC if etki > 0 else KAYIP, edgecolor="none"))
    isaret = "+" if etki > 0 else "−" if etki < 0 else ""
    ax.text(DEGER_X, orta, f"{isaret}{abs(etki)}", fontsize=16, fontweight="bold", va="center", ha="right")

# Öne çıkanlar: başlığın sağındaki boşlukta iki çarpıcı bulgu
kazanan = tablo.loc[tablo["ikinci_yari_etkisi"].idxmax()]
kaybeden = tablo.loc[tablo["ikinci_yari_etkisi"].idxmin()]
for j, (s, renk, baslik) in enumerate([(kazanan, KAZANC, "İKİNCİ YARILARIN KRALI"),
                                        (kaybeden, KAYIP, "İKİNCİ YARIDA DAĞILAN")]):
    kx, ky = 690, 132 + j * 52
    ax.add_patch(FancyBboxPatch((kx, ky), 350, 44, boxstyle="round,pad=0,rounding_size=10",
                                facecolor=RENK["kart"], edgecolor="none"))
    ax.add_patch(FancyBboxPatch((kx, ky), 6, 44, boxstyle="round,pad=0,rounding_size=3",
                                facecolor=renk, edgecolor="none"))
    ax.add_artist(AnnotationBbox(OffsetImage(logo(s["takim"]), zoom=28 / 150), (kx + 30, ky + 22), frameon=False))
    ax.text(kx + 54, ky + 13, baslik, fontsize=10, color=RENK["ikincil"], va="center", fontweight="bold")
    isaret = "+" if s["ikinci_yari_etkisi"] > 0 else "−"
    ax.text(kx + 54, ky + 31, f"{s['takim']}  {isaret}{abs(s['ikinci_yari_etkisi'])} puan",
            fontsize=14, va="center", fontweight="bold")

# Açıklama: renklerin anlamı yazılı
alt = UST + SATIR * len(tablo) + 34
for x, renk, metin in [(SOL + 10, KAZANC, "İkinci yarılarda kazanılan puan"),
                       (SOL + 410, KAYIP, "İkinci yarılarda kaybedilen puan")]:
    ax.add_patch(FancyBboxPatch((x, alt - 8), 26, 16, boxstyle="round,pad=0,rounding_size=4",
                                facecolor=renk, edgecolor="none"))
    ax.text(x + 36, alt, metin, fontsize=13.5, va="center", color=RENK["metin"])

kaydet(fig, f"gorseller/devre_arasi_{SEZON}.png",
       kaynak="Veri: API-Football · 342 maç · Eşitlikte averaj · Puan silme cezaları dahil değil · Prototip")

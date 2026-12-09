"""Hak eden puan durumu görseli (Instagram, 1080x1350).

data/xpts_2024.csv'yi (takim_xg.py üretir) okur. Her takım için:
  ○ halka  = oyununa göre hak ettiği puan (xPts)
  ● nokta  = gerçekte aldığı puan
  turuncu  = şanslı: hak ettiğinden fazla puan almış
  mavi     = şanssız: hak ettiğinden az puan almış
Takımlar hak ettikleri puana göre sıralanır ("hak eden" sıralama).

Kullanım: python src/gorsel_xpts.py
Çıktı:    gorseller/xpts_2024.png (logolu, prototip: repoya girmez)
"""
import pandas as pd
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

from tema import RENK, kaydet, logo, yeni_kart

tablo = pd.read_csv("data/xpts_2024.csv", encoding="utf-8-sig")
tablo = tablo.sort_values("xpts", ascending=True).reset_index(drop=True)  # en yüksek en üstte
mac_sayisi = int(tablo["mac"].max())
n = len(tablo)

fig, ax = yeni_kart(
    "Hak Eden Puan Durumu",
    "Takımlar oyunlarına göre kaç puanı hak etti, kaç puan aldı?\n"
    f"Süper Lig 2024-25 · ilk {mac_sayisi} hafta",
    alan=(0.34, 0.09, 0.53, 0.64),
)

for i, satir in tablo.iterrows():
    fark = satir["puan"] - satir["xpts"]
    renk = RENK["fazla"] if fark >= 0 else RENK["az"]
    ax.plot([satir["xpts"], satir["puan"]], [i, i], color=renk, linewidth=3, solid_capstyle="round", zorder=2)
    ax.scatter(satir["xpts"], i, s=150, facecolor=RENK["kart"], edgecolor=RENK["notr"], linewidth=2.2, zorder=3)
    ax.scatter(satir["puan"], i, s=150, color=renk, edgecolor=RENK["kart"], linewidth=2, zorder=4)

    # Sağ sütun: fark ve yönü (▲ şanslı, ▼ şanssız) - renk tek başına anlam taşımasın
    ok = "▲" if fark >= 0 else "▼"
    ax.text(1.03, i, f"{ok} {abs(fark):.1f}", transform=ax.get_yaxis_transform(),
            fontsize=15, va="center", ha="left", color=RENK["metin"], fontweight="bold")

    # Logo: takım adının hemen solunda (PROTOTİP)
    resim = OffsetImage(logo(satir["takim"]), zoom=34 / 150)
    ax.add_artist(AnnotationBbox(resim, (-0.05, i), xycoords=ax.get_yaxis_transform(),
                                 frameon=False, annotation_clip=False))

ax.set_yticks(range(n))
ax.set_yticklabels([f"{n - i}. {t}" for i, t in enumerate(tablo["takim"])], fontsize=15)
ax.tick_params(axis="y", length=0, pad=48)
ax.tick_params(axis="x", labelsize=13, length=0)
ust = max(tablo["puan"].max(), tablo["xpts"].max())
ax.set_xlim(-0.4, ust + 0.6)
ax.set_ylim(-0.7, n - 0.3)
ax.grid(axis="x", color=RENK["cizgi"], linewidth=1)
ax.set_axisbelow(True)
ax.set_xlabel("Puan", fontsize=14, labelpad=10)
ax.text(1.03, n - 0.3, "Fark", transform=ax.get_yaxis_transform(),
        fontsize=12, va="bottom", ha="left", color=RENK["ikincil"])

# Nasıl okunur: renklerin anlamı açıkça yazılı
for y, tip, kalin, aciklama in [
    (0.818, "halka", "Hak ettiği puan", " (oyununa göre, xG'den)"),
    (0.788, "fazla", "▲ Şanslı:", " hak ettiğinden fazla puan aldı"),
    (0.758, "az", "▼ Şanssız:", " hak ettiğinden az puan aldı"),
]:
    if tip == "halka":
        ax.scatter([0.068], [y], s=150, transform=fig.transFigure, clip_on=False,
                   facecolor=RENK["zemin"], edgecolor=RENK["notr"], linewidth=2.2)
    else:
        ax.scatter([0.068], [y], s=150, transform=fig.transFigure, clip_on=False, color=RENK[tip])
    t = fig.text(0.09, y, kalin, fontsize=15, va="center", fontweight="bold")
    fig.canvas.draw()
    bitis = t.get_window_extent().x1 / fig.bbox.width
    fig.text(bitis, y, aciklama, fontsize=15, va="center", color=RENK["ikincil"])

kaydet(fig, "gorseller/xpts_2024.png",
       kaynak="Veri: API-Football · Hak edilen puan (xPts): her maçın xG'sinden hesaplandı · Prototip")

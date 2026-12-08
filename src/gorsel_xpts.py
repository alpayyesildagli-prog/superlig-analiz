"""Hak eden puan durumu görseli (Instagram, 1080x1350).

data/xpts_2024.csv'yi (takim_xg.py üretir) okur. Her takım için:
  ○ halka  = xG'ye göre beklenen puan (xPts)
  ● nokta  = gerçek puan
  çizgi    = aradaki fark; turuncu = hak ettiğinden fazla, mavi = az
Takımlar beklenen puana göre sıralanır ("hak eden" sıralama).

Kullanım: python src/gorsel_xpts.py
Çıktı:    gorseller/xpts_2024.png
"""
import pandas as pd

from tema import RENK, kaydet, yeni_kart

tablo = pd.read_csv("data/xpts_2024.csv", encoding="utf-8-sig")
tablo = tablo.sort_values("xpts", ascending=True).reset_index(drop=True)  # en yüksek en üstte
mac_sayisi = int(tablo["mac"].max())

fig, ax = yeni_kart(
    "Hak Eden Puan Durumu",
    f"Gerçek puan ve xG'ye göre beklenen puan (xPts)\nSüper Lig 2024-25 · ilk {mac_sayisi} hafta",
)

for i, satir in tablo.iterrows():
    fark = satir["puan"] - satir["xpts"]
    renk = RENK["fazla"] if fark >= 0 else RENK["az"]
    ax.plot([satir["xpts"], satir["puan"]], [i, i], color=renk, linewidth=3, solid_capstyle="round", zorder=2)
    ax.scatter(satir["xpts"], i, s=150, facecolor=RENK["kart"], edgecolor=RENK["notr"], linewidth=2.2, zorder=3)
    ax.scatter(satir["puan"], i, s=150, color=renk, edgecolor=RENK["kart"], linewidth=2, zorder=4)
    isaret = "+" if fark >= 0 else "−"
    ax.text(1.01, i, f"{isaret}{abs(fark):.1f}", transform=ax.get_yaxis_transform(),
            fontsize=15, va="center", ha="left", color=RENK["metin"], fontweight="bold")

ax.set_yticks(range(len(tablo)))
ax.set_yticklabels([f"{len(tablo) - i}. {t}" for i, t in enumerate(tablo["takim"])], fontsize=15)
ax.tick_params(axis="y", length=0, pad=12)
ax.tick_params(axis="x", labelsize=13, length=0)
ax.set_xlim(-0.3, max(tablo["puan"].max(), tablo["xpts"].max()) + 0.6)
ax.set_ylim(-0.8, len(tablo) - 0.2)
ax.grid(axis="x", color=RENK["cizgi"], linewidth=1)
ax.set_axisbelow(True)
ax.set_xlabel("Puan", fontsize=14, labelpad=10)

# Açıklama (lejant): üst satırda halka, alt satırda iki renk
for x, y, isaret_tipi, metin in [
    (0.06, 0.815, "halka", "Beklenen puan (xPts)"),
    (0.06, 0.785, "fazla", "Gerçek puan > beklenen"),
    (0.47, 0.785, "az", "Gerçek puan < beklenen"),
]:
    if isaret_tipi == "halka":
        ax.scatter([x + 0.008], [y], s=150, transform=fig.transFigure, clip_on=False,
                   facecolor=RENK["zemin"], edgecolor=RENK["notr"], linewidth=2.2)
    else:
        ax.scatter([x + 0.008], [y], s=150, transform=fig.transFigure, clip_on=False,
                   color=RENK[isaret_tipi])
    fig.text(x + 0.025, y, metin, fontsize=14, va="center", color=RENK["metin"])

ax.text(1.01, len(tablo) - 0.2 + 0.25, "Fark", transform=ax.get_yaxis_transform(),
        fontsize=12, va="bottom", ha="left", color=RENK["ikincil"])

kaydet(fig, "gorseller/xpts_2024.png",
       kaynak="Veri: API-Football · xPts: her maçın xG'sinden Poisson ile hesaplandı · Prototip")

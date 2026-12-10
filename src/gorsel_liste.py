"""Ortak liste görseli şablonu (Instagram, 1080x1350).

"Büyük Maç Adamı mı?" düzeninin genelleştirilmiş hali: bir ya da iki grup,
her satırda sıra, logo, ad (altında küçük bir açıklama), birkaç sayı sütunu
ve en sağda bir çubuk + değeri. İçerik betikleri sadece tabloyu hazırlar,
yerleşimi bu dosya yapar; böylece bütün seriler aynı görsel kimlikte görünür.

Kullanım:
    from gorsel_liste import liste_gorseli
    liste_gorseli(
        "gorseller/x.png", "Başlık", "Alt başlık",
        gruplar=[(tablo1, RENK["az"], "▲ ÜST GRUP"), (tablo2, RENK["fazla"], "▼ ALT GRUP")],
        sutunlar=[("pas_90", "Pas\\n/90", "{:.1f}", False), ...],   # (alan, başlık, biçim, kalın mı)
        cubuk=("skor", "Skor", "{:+.2f}"),
        kaynak="Veri: ...",
    )
Her tabloda "ad", "takim" ve "alt" (adın altındaki küçük yazı) sütunları olmalı.
"""
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch

from tema import RENK, kaydet, logo, yeni_kart

SOL, SAG = 40, 1040
SIRA_X, LOGO_X, AD_X = 82, 116, 146
CUBUK_X, CUBUK_EN = 800, 140
DEGER_X = 1025
SON_SUTUN_X = 770
ALT_SINIR = 1250  # alt bilgiye kadar kullanılabilecek son y


def _isaretli(deger, bicim):
    """'-0.5' yerine tipografik eksi '−0.5' yazar."""
    return bicim.format(deger).replace("-", "−")


def liste_gorseli(yol, baslik, alt_baslik, gruplar, sutunlar, cubuk, kaynak,
                  aciklama=None, baslangic_y=290, ortak_olcek=True):
    """ortak_olcek=False: her grubun çubukları kendi en büyüğüne göre (gruplar farklı birimdeyse)."""
    fig, ax = yeni_kart(baslik, alt_baslik, alan="piksel")

    gruplar = [g for g in gruplar if len(g[0])]
    satir_sayisi = sum(len(g[0]) for g in gruplar)
    GRUP_BASLIGI, GRUP_ARASI = 46, 22
    bos = ALT_SINIR - baslangic_y - len(gruplar) * (GRUP_BASLIGI + 8 + GRUP_ARASI) - (40 if aciklama else 0)
    SATIR = min(50, bos / satir_sayisi)

    # Sayı sütunlarının sağ kenarları: en sağdaki SON_SUTUN_X, sola doğru eşit aralık
    adim = 120 if len(sutunlar) <= 3 else 100
    sutun_x = [SON_SUTUN_X - adim * (len(sutunlar) - 1 - i) for i in range(len(sutunlar))]

    for x, (_, ad, _, _) in zip(sutun_x, sutunlar):
        ax.text(x, baslangic_y - 22, ad, fontsize=12, color=RENK["ikincil"], va="center", ha="right",
                linespacing=1.15)
    ax.text(DEGER_X, baslangic_y - 22, cubuk[1], fontsize=12, color=RENK["ikincil"], va="center", ha="right",
            linespacing=1.15)

    alan, _, cubuk_bicim = cubuk
    en_buyuk = max(g[0][alan].abs().max() for g in gruplar) or 1

    y = baslangic_y
    for tablo, renk, grup_basligi in gruplar:
        olcek = en_buyuk if ortak_olcek else (tablo[alan].abs().max() or 1)
        yukseklik = GRUP_BASLIGI + SATIR * len(tablo) + 8
        ax.add_patch(FancyBboxPatch((SOL, y), SAG - SOL, yukseklik, boxstyle="round,pad=0,rounding_size=16",
                                    facecolor=RENK["kart"], edgecolor="none"))
        ax.add_patch(FancyBboxPatch((SOL, y), 7, yukseklik, boxstyle="round,pad=0,rounding_size=3",
                                    facecolor=renk, edgecolor="none"))
        ax.text(SOL + 28, y + GRUP_BASLIGI / 2 + 2, grup_basligi, fontsize=15, fontweight="bold", color=renk,
                va="center")

        for i, (_, s) in enumerate(tablo.iterrows()):
            ust = y + GRUP_BASLIGI + i * SATIR
            orta = ust + SATIR / 2
            ax.plot([SOL + 20, SAG - 16], [ust, ust], color=RENK["cizgi"], linewidth=1)

            ax.text(SIRA_X, orta, f"{i + 1}", fontsize=16, fontweight="bold", va="center", ha="right")
            ax.add_artist(AnnotationBbox(OffsetImage(logo(s["takim"]), zoom=min(32, SATIR - 12) / 150), (LOGO_X, orta),
                                         frameon=False))
            ad_boyu = 16.5 if len(s["ad"]) <= 18 else 14.5 if len(s["ad"]) <= 21 else 13
            ax.text(AD_X, orta - SATIR * 0.18, s["ad"], fontsize=ad_boyu if SATIR >= 48 else ad_boyu - 1.5, fontweight="bold", va="center")
            ax.text(AD_X, orta + SATIR * 0.25, s["alt"], fontsize=11.5 if SATIR >= 48 else 10.5, color=RENK["ikincil"], va="center")

            for x, (sutun, _, bicim, kalin) in zip(sutun_x, sutunlar):
                ax.text(x, orta, _isaretli(s[sutun], bicim), fontsize=18 if kalin else 16,
                        fontweight="bold" if kalin else "normal",
                        color=RENK["metin"] if kalin else RENK["ikincil"], va="center", ha="right")

            en = CUBUK_EN * abs(s[alan]) / olcek
            ax.add_patch(FancyBboxPatch((CUBUK_X, orta - 9), max(en, 4), 18,
                                        boxstyle="round,pad=0,rounding_size=4", facecolor=renk, edgecolor="none"))
            ax.text(DEGER_X, orta, _isaretli(s[alan], cubuk_bicim), fontsize=15, fontweight="bold",
                    va="center", ha="right")
        y += yukseklik + GRUP_ARASI

    if aciklama:
        ax.text(SOL + 4, y + 8, aciklama, fontsize=12.5, color=RENK["ikincil"], va="top", linespacing=1.4)

    kaydet(fig, yol, kaynak=kaynak)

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

Kapaklı düzen (kapak=...): üstte listenin liderinin maç içinden fotoğrafı, aşağı doğru
zemine eriyen geçiş, fotoğrafın altında başlık ve liderin değeri, altında liste.
Fotoğraf gorseller/fotolar/<oyuncu_id>.jpg (ya da .png) dosyasından okunur; yoksa yer
tutucu çizilir. Fotoğraflar telifli: .gitignore'da, repoya girmez, sadece prototip.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import FancyBboxPatch, Rectangle

from tema import DPI, GENISLIK, RENK, YUKSEKLIK, kaydet, logo, yeni_kart

FOTO_KLASORU = Path("gorseller/fotolar")
FOTO_Y = 600  # fotoğraf alanının alt kenarı

SOL, SAG = 40, 1040
SIRA_X, LOGO_X, AD_X = 82, 116, 146
CUBUK_X, CUBUK_EN = 800, 140
DEGER_X = 1025
SON_SUTUN_X = 770
ALT_SINIR = 1250  # alt bilgiye kadar kullanılabilecek son y


def _isaretli(deger, bicim):
    """'-0.5' yerine tipografik eksi '−0.5' yazar."""
    return bicim.format(deger).replace("-", "−")


def _foto_bul(oyuncu_id):
    for uzanti in ("jpg", "jpeg", "png", "webp"):
        dosya = FOTO_KLASORU / f"{oyuncu_id}.{uzanti}"
        if dosya.exists():
            return dosya
    return None


def _kapak_ciz(fig, ax, baslik, kapak):
    """Üst kısım: fotoğraf (ya da yer tutucu), zemine eriyen geçiş, başlık ve liderin değeri."""
    from PIL import Image

    w = GENISLIK * DPI
    dosya = _foto_bul(kapak["oyuncu_id"])
    if dosya:
        # Kapla ve kırp: fotoğraf alanını boşluk bırakmadan doldurur, taşan kısmı ortadan keser
        resim = Image.open(dosya).convert("RGB")
        oran = max(w / resim.width, FOTO_Y / resim.height)
        resim = resim.resize((round(resim.width * oran), round(resim.height * oran)))
        sol = (resim.width - w) // 2
        ust = int((resim.height - FOTO_Y) * kapak.get("dikey", 0.3))  # yüzler genelde üstte
        resim = resim.crop((sol, ust, sol + w, ust + FOTO_Y))
        ax.imshow(np.asarray(resim), extent=(0, w, FOTO_Y, 0), aspect="auto", zorder=0)
        if kapak.get("foto_kaynak"):  # serbest lisanslar (CC BY/BY-SA) fotoğrafçının adını ister
            ax.text(w - 20, 20, kapak["foto_kaynak"], fontsize=10, color="white", alpha=0.85,
                    ha="right", va="top", zorder=3)
    else:
        ax.add_patch(Rectangle((0, 0), w, FOTO_Y, facecolor=RENK["kart"], edgecolor="none", zorder=0))
        ax.text(w / 2, FOTO_Y * 0.38, f"FOTOĞRAF ALANI\n{kapak['ad']} · {kapak.get('foto_notu', 'maç içinden')}",
                fontsize=20, color=RENK["ikincil"], ha="center", va="center", linespacing=1.6, zorder=1)
        ax.text(w / 2, FOTO_Y * 0.38 + 70, f"gorseller/fotolar/{kapak['oyuncu_id']}.jpg",
                fontsize=12, color=RENK["cizgi"], ha="center", va="center", zorder=1)

    # Geçiş: fotoğrafın alt %55'i yavaşça zemin rengine erir (yazılar okunur kalsın)
    yukseklik = int(FOTO_Y * 0.55)
    alfa = np.linspace(0, 1, yukseklik) ** 1.2
    gecis = np.zeros((yukseklik, 1, 4))
    gecis[..., :3] = to_rgb(RENK["zemin"])
    gecis[:, 0, 3] = alfa
    ax.imshow(gecis, extent=(0, w, FOTO_Y - 24, FOTO_Y - yukseklik), aspect="auto", zorder=1)
    # Son şerit tam zemin rengi: fotoğrafın alt kenarında sert çizgi kalmasın
    ax.add_patch(Rectangle((0, FOTO_Y - 26), w, 30, facecolor=RENK["zemin"], edgecolor="none", zorder=1))
    # Üst şerit: marka çizgisi okunsun diye hafif karartma
    ust_gecis = np.zeros((80, 1, 4))
    ust_gecis[..., :3] = to_rgb(RENK["zemin"])
    ust_gecis[:, 0, 3] = np.linspace(0.6, 0, 80)
    ax.imshow(ust_gecis, extent=(0, w, 80, 0), aspect="auto", zorder=1)
    ax.plot([65, 173], [34, 34], color=RENK["vurgu"], linewidth=5, zorder=2)

    # Fotoğrafın altında: kategori etiketi, liderin adı, değeri; sonra içeriğin başlığı
    renk = kapak.get("renk", RENK["vurgu"])
    ax.text(65, FOTO_Y - 150, kapak["etiket"], fontsize=15, fontweight="bold", color=renk, zorder=3)
    ax.text(65, FOTO_Y - 105, kapak["ad"], fontsize=38, fontweight="bold", va="center", zorder=3)
    ax.text(w - 50, FOTO_Y - 105, kapak["deger"], fontsize=44, fontweight="bold", color=renk,
            va="center", ha="right", zorder=3)
    ax.text(w - 50, FOTO_Y - 62, kapak.get("deger_notu", ""), fontsize=12.5, color=RENK["ikincil"],
            va="center", ha="right", zorder=3)
    ax.text(65, FOTO_Y - 40, baslik, fontsize=22, fontweight="bold", color=RENK["ikincil"], va="center", zorder=3)
    # imshow eksen sınırlarını değiştirir: piksel düzenine geri dön
    ax.set_xlim(0, w)
    ax.set_ylim(YUKSEKLIK * DPI, 0)


def liste_gorseli(yol, baslik, alt_baslik, gruplar, sutunlar, cubuk, kaynak,
                  aciklama=None, baslangic_y=290, ortak_olcek=True, kapak=None):
    """ortak_olcek=False: her grubun çubukları kendi en büyüğüne göre (gruplar farklı birimdeyse).

    kapak: {"oyuncu_id", "ad", "etiket", "deger", "deger_notu", "renk", "foto_notu", "dikey", "foto_kaynak"}
    verilirse kapaklı düzen çizilir (alt_baslik kullanılmaz, liste fotoğrafın altından başlar).
    """
    if kapak:
        fig = plt.figure(figsize=(GENISLIK, YUKSEKLIK), dpi=DPI, facecolor=RENK["zemin"])
        ax = fig.add_axes((0, 0, 1, 1), facecolor="none")
        ax.set_xlim(0, GENISLIK * DPI)
        ax.set_ylim(YUKSEKLIK * DPI, 0)
        ax.axis("off")
        _kapak_ciz(fig, ax, baslik, kapak)
        baslangic_y = FOTO_Y + 45
    else:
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

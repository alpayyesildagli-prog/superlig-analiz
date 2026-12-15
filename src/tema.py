"""Instagram görsel şablonu: koyu yeşil tema.

Bütün görseller bu dosyadaki renkleri ve kart düzenini kullanır,
böylece sayfa tek bir görsel kimlikle görünür.
Logo, oyuncu fotoğrafı ve maç görüntüsü kullanılmaz (telif kararı).

Kullanım:
    from tema import yeni_kart, kaydet, RENK
    fig, ax = yeni_kart("Başlık", "Alt başlık")
    ... ax üzerine çiz ...
    kaydet(fig, "gorseller/dosya.png", kaynak="Veri: API-Football")
"""
from ayarlar import SEZON
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # ekran açmadan dosyaya çiz (Codespace ve robotta da çalışır)
import matplotlib.pyplot as plt

# Instagram dikey gönderi: 1080 x 1350 piksel
GENISLIK, YUKSEKLIK, DPI = 10.8, 13.5, 100

RENK = {
    "zemin": "#0e2a1f",      # koyu yeşil arka plan
    "kart": "#13362a",       # grafik alanı, zeminden bir ton açık
    "cizgi": "#2c5243",      # ızgara ve eksen, bilerek silik
    "metin": "#eef3ef",      # ana metin (kontrast 13.6:1)
    "ikincil": "#9fb8ab",    # alt başlık, eksen yazıları (7.2:1)
    "vurgu": "#3ddc84",      # başlık çizgisi, marka vurgusu
    "fazla": "#f0a040",      # turuncu: beklenenin üstünde (7.2:1)
    "az": "#6ab0f3",         # mavi: beklenenin altında (6.7:1)
    "notr": "#dfe9e3",       # beklenen değer halkası
}

YAZI = "DejaVu Sans"  # matplotlib ile birlikte gelir, Türkçe karakterleri destekler

plt.rcParams.update({
    "font.family": YAZI,
    "text.color": RENK["metin"],
    "axes.labelcolor": RENK["ikincil"],
    "xtick.color": RENK["ikincil"],
    "ytick.color": RENK["metin"],
    "axes.edgecolor": RENK["cizgi"],
})


LOGO_KLASORU = Path("gorseller/logolar")  # .gitignore'da: logolar repoya girmez


def logo(takim_adi, sezon=SEZON):
    """Takımın logosunu döndürür (ilk seferde API-Football'un medya adresinden indirir).

    SADECE PROTOTİP: Logolar kulüplerin tescilli markası. Yayın öncesi kaldırılacak.
    Medya adresi API kotasından düşmüyor.
    """
    import json

    import requests

    with open(f"data/fikstur_{sezon}.json", encoding="utf-8") as f:
        fikstur = json.load(f)
    takimlar = {}
    for mac in fikstur:
        for taraf in ("home", "away"):
            takimlar[mac["teams"][taraf]["name"]] = mac["teams"][taraf]["id"]

    takim_id = takimlar[takim_adi]
    dosya = LOGO_KLASORU / f"{takim_id}.png"
    if not dosya.exists():
        LOGO_KLASORU.mkdir(parents=True, exist_ok=True)
        cevap = requests.get(f"https://media.api-sports.io/football/teams/{takim_id}.png", timeout=30)
        dosya.write_bytes(cevap.content)
    # Bazı logolar uzantısı .png olsa da aslında JPEG geliyor; Pillow ikisini de açar
    import numpy as np
    from PIL import Image

    # Oranı bozmadan 150x150 şeffaf bir karenin ortasına yerleştir (basık logo olmasın)
    resim = Image.open(dosya).convert("RGBA")
    resim.thumbnail((150, 150))
    kare = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
    kare.paste(resim, ((150 - resim.width) // 2, (150 - resim.height) // 2), resim)
    return np.asarray(kare)


def yeni_kart(baslik, alt_baslik, alan=(0.30, 0.09, 0.58, 0.66)):
    """1080x1350 boş bir kart açar; başlığı ve alt başlığı yazar, çizim alanını döndürür.

    alan = (sol, alt, genişlik, yükseklik), kartın oranı olarak. Varsayılan, solda
    takım/oyuncu adlarına, sağda değer etiketlerine yer bırakır.
    """
    fig = plt.figure(figsize=(GENISLIK, YUKSEKLIK), dpi=DPI, facecolor=RENK["zemin"])
    fig.text(0.06, 0.955, baslik, fontsize=min(40, 40 * 24 / len(baslik)),  # uzun başlık sığsın diye küçülür
             fontweight="bold", va="top")
    fig.text(0.06, 0.895, alt_baslik, fontsize=17, color=RENK["ikincil"], va="top", linespacing=1.5)
    fig.add_artist(plt.Line2D([0.06, 0.16], [0.975, 0.975], color=RENK["vurgu"], linewidth=5))

    if alan == "piksel":
        # Serbest yerleşim: tüm kart tek bir alan, koordinatlar piksel (x sağa, y aşağı)
        ax = fig.add_axes((0, 0, 1, 1), facecolor="none")
        ax.set_xlim(0, GENISLIK * DPI)
        ax.set_ylim(YUKSEKLIK * DPI, 0)
        ax.axis("off")
        return fig, ax

    ax = fig.add_axes(alan, facecolor=RENK["kart"])
    for kenar in ax.spines.values():
        kenar.set_visible(False)
    return fig, ax


def kaydet(fig, yol, kaynak):
    """Alt bilgiyi (kaynak) yazar ve PNG olarak kaydeder."""
    fig.text(0.06, 0.035, kaynak, fontsize=12.5, color=RENK["ikincil"], va="center")
    Path(yol).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, dpi=DPI, facecolor=RENK["zemin"])
    plt.close(fig)
    print("Kaydedildi:", yol)

"""Harman istatistik içeriklerinin görselleri (Instagram, 1080x1350), ortak liste şablonuyla.

Önce harman.py çalıştırılmış olmalı (data/*_2024.csv). Her içerik bir PNG üretir:
  gorseller/hem_cok_2024.png, sirk_silah_2024.png, gecit_2024.png, temiz_sert_2024.png,
  bitirici_2024.png, kisir_2024.png, super_yedek_2024.png   (logolu, prototip: repoya girmez)

Kullanım: python src/gorsel_harman.py [--kapak]
  --kapak: listenin liderinin fotoğrafı üstte (gorseller/fotolar/<oyuncu_id>.jpg), gruplar 5'er kişi.
  Takım içeriği (Kısır Hakimiyet) ve Temiz Sertler kapaksız kalır (bkz. FOTO_YOK).
"""
from ayarlar import SEZON, SEZON_ADI
import sys

import pandas as pd

from gorsel_liste import liste_gorseli
from tema import RENK
from veri import mac_sayisi

IYI, KOTU = RENK["az"], RENK["fazla"]  # mavi: övülen grup, turuncu: karşıt grup
KAPAK = "--kapak" in sys.argv
KISI = 5 if KAPAK else 8
ON_IZLEME = f"{mac_sayisi()} maç" if mac_sayisi() >= 342 else f"ÖN İZLEME {mac_sayisi()}/342 maç"
EK = "_kapak" if KAPAK else ""

# Prototip fotoğraflarının kaynağı (görselin sağ üstüne yazılır). Haber fotoğrafları TELİFLİ:
# sadece yerel taslak, yayında kullanılmaz. Wikimedia olanlar serbest lisanslı.
FOTO_KAYNAK = {
    25921: ("Fotoğraf: Wikimedia Commons (Mainz, 2018) · sadece prototip", 0.05),
    105320: ("Fotoğraf: CNN Türk · sadece prototip", 0.0),
    20968: ("Fotoğraf: Wikimedia Commons · sadece prototip", 0.24),
    2457: ("Fotoğraf: TGRT Haber · sadece prototip", 0.0),
    6629: ("Fotoğraf: Wikimedia Commons (CSKA, 2022) · sadece prototip", 0.08),
}
# Lider Tolga Kalender Eylül 2026'da hayatını kaybetti (haberler): fotoğraflı kapak yapılmaz.
FOTO_YOK = {"temiz_sert"}


def kapak(grup, etiket, deger, notu, renk=None, foto_notu="maç içinden"):
    """Grubun ilk satırından (lider) kapak bilgisi; --kapak verilmediyse None."""
    if not KAPAK:
        return None
    s = grup.iloc[0]
    kaynak, dikey = FOTO_KAYNAK.get(int(s["oyuncu_id"]), (None, 0.1))
    return {"oyuncu_id": int(s["oyuncu_id"]), "ad": s["ad"], "etiket": etiket, "deger": deger(s),
            "deger_notu": notu, "renk": renk or IYI, "foto_notu": foto_notu, "foto_kaynak": kaynak,
            "dikey": dikey}


def oku(ad):
    t = pd.read_csv(f"data/{ad}_{SEZON}.csv", encoding="utf-8-sig")
    if "oyuncu" in t:
        t["ad"] = t["oyuncu"]
    return t


# 1. Hem Çok, Hem Doğru, Hem Dikine
t = oku("hem_cok")
t["alt"] = t["takim"]
ust = t[t["ucunde_ustte"]].nlargest(KISI, "skor")
liste_gorseli(
    f"gorseller/hem_cok_{SEZON}{EK}.png",
    "Hem Çok, Hem Doğru, Hem Dikine",
    "Çok pas atanın isabeti düşer, dikine oynayanın hatası artar.\n"
    f"Üçünü birden yapabilen orta sahalar · Süper Lig {SEZON_ADI}",
    gruplar=[
        (ust, IYI, "▲ ÜÇÜNDE DE LİG ORTALAMASININ ÜSTÜNDE"),
        (t[t["yatay"]].nlargest(KISI, "pas_90"), KOTU, "▼ ÇOK VE DOĞRU AMA YATAY  ·  dikine pas az"),
    ],
    sutunlar=[("pas_90", "Pas\n/90", "{:.1f}", True), ("isabet", "İsabet\n%", "{:.0f}", False),
              ("isabet_farki", "Beklenenden\n(isabet)", "{:+.1f}", False)],
    cubuk=("kilit_pas_90", "Kilit pas\n/90", "{:.2f}"),
    aciklama="Beklenen isabet: orta sahalarda pas sayısı arttıkça isabetin nasıl değiştiğine göre hesaplanır.\n"
             "Kilit pas: şutla biten pas.",
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Orta sahalar, en az 900 dk",
    kapak=kapak(ust, "HEM ÇOK, HEM DOĞRU, HEM DİKİNE", lambda s: f"{s['kilit_pas_90']:.2f}",
                f"90 dk'da kilit pas · {ust.iloc[0]['pas_90']:.0f} pas/90, isabet %{ust.iloc[0]['isabet']:.0f}",
                foto_notu="dikine pas anı"),
)

# 2. Sirk mi, Silah mı?
t = oku("sirk_silah")
t["alt"] = t["takim"] + " · %" + t["calim_basari"].round(0).astype(int).astype(str) + " çalım başarısı"
ust = t.nlargest(KISI, "uretim_90")
liste_gorseli(
    f"gorseller/sirk_silah_{SEZON}{EK}.png",
    "Sirk mi, Silah mı?",
    "Çok çalım atan orta saha ve forvetler: çalımlar sonuca dönüşüyor mu?\n"
    f"Sonuç = 90 dakikada kilit pas + isabetli şut · Süper Lig {SEZON_ADI}",
    gruplar=[(ust, IYI, "▲ SİLAH  ·  çalım atıyor, sonuç üretiyor"),
             (t.nsmallest(KISI, "uretim_90"), KOTU, "▼ SİRK  ·  çalım atıyor, sonuç yok")],
    sutunlar=[("calim_90", "Çalım\n/90", "{:.1f}", True), ("ga_90", "G+A\n/90", "{:.2f}", False)],
    cubuk=("uretim_90", "Sonuç\n/90", "{:.2f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · En az 900 dk, 90 dk'da 2+ çalım denemesi",
    kapak=kapak(ust, "SİLAH: ÇALIM ATIYOR, SONUÇ ÜRETİYOR", lambda s: f"{s['uretim_90']:.2f}",
                "90 dk'da kilit pas + isabetli şut", foto_notu="çalım anı"),
)

# 3. Geçit Vermeyen
t = oku("gecit")
t["alt"] = t["takim"] + " · ikili kazanma %" + t["ikili_kazanma"].round(0).astype(int).astype(str)
ust = t.nsmallest(KISI, "gecilme_90")
liste_gorseli(
    f"gorseller/gecit_{SEZON}{EK}.png",
    "Geçit Vermeyen",
    f"Defans oyuncularının 90 dakikada kaç kez çalımla geçildiği\nSüper Lig {SEZON_ADI}",
    gruplar=[(ust, IYI, "▲ GEÇİT VERMEYENLER"),
             (t.nlargest(KISI, "gecilme_90"), KOTU, "▼ EN ÇOK GEÇİLENLER")],
    sutunlar=[("ikili_90", "İkili\n/90", "{:.1f}", False), ("gecilme", "Geçilme\n(toplam)", "{:.0f}", False)],
    cubuk=("gecilme_90", "Geçilme\n/90", "{:.2f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Defans oyuncuları, en az 900 dk",
    kapak=kapak(ust, "GEÇİT VERMEYEN", lambda s: f"{s['gecilme_90']:.2f}",
                f"90 dk'da çalımla geçilme · sezonda {int(ust.iloc[0]['gecilme'])} kez", foto_notu="top kapma anı"),
)

# 4. Temiz Sertler
t = oku("temiz_sert")
t["alt"] = t["takim"] + " · " + t["pozisyon"].map({"D": "defans", "M": "orta saha"})
liste_gorseli(
    f"gorseller/temiz_sert_{SEZON}{EK}.png",
    "Temiz Sertler",
    f"Çok top kapıp araya giren ama faul yapmayanlar · {SEZON_ADI}\n"
    "Aksiyon = top kapma + araya girme + şut engelleme",
    gruplar=[(t[t["sert"]].nsmallest(KISI, "faul_10_aksiyon"), IYI,
              "▲ TEMİZ SERTLER  ·  çok aksiyon, az faul"),
             (t[~t["sert"]].nlargest(KISI, "faul_10_aksiyon"), KOTU,
              "▼ BOŞ SERTLER  ·  az aksiyon, çok faul")],
    sutunlar=[("aksiyon_90", "Aksiyon\n/90", "{:.1f}", True), ("faul_90", "Faul\n/90", "{:.1f}", False),
              ("kart", "Kart", "{:.0f}", False)],
    cubuk=("faul_10_aksiyon", "10 aksiyon\nbaşına faul", "{:.1f}"),
    aciklama="Temiz sertler: savunma aksiyonu/90'ı kendi pozisyonunun ortalamasının üstünde olanlar.",
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Defans ve orta saha, en az 900 dk",
)

# 5. Bitirici mi, Savurgan mı?
t = oku("bitirici")
t["alt"] = t["takim"] + " · " + t["sut"].astype(str) + " şut"
ust = t.nlargest(KISI, "donusum")
liste_gorseli(
    f"gorseller/bitirici_{SEZON}{EK}.png",
    "Bitirici mi, Savurgan mı?",
    f"Kaleyi bulan şutların yüzde kaçı gol oldu?\nPenaltılar hariç · Süper Lig {SEZON_ADI}",
    gruplar=[(ust, IYI, "▲ BİTİRİCİLER"),
             (t.nsmallest(KISI, "donusum"), KOTU, "▼ SAVURGANLAR  ·  kaleyi buluyor, atamıyor")],
    sutunlar=[("isabetli_np", "İsabetli\nşut", "{:.0f}", False), ("gol_np", "Gol", "{:.0f}", True)],
    cubuk=("donusum", "Gole\nçevirme %", "{:.0f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Penaltı hariç en az 12 isabetli şut",
    kapak=kapak(ust, "BİTİRİCİ", lambda s: f"%{s['donusum']:.0f}",
                f"isabetli şutu gole çevirme · {int(ust.iloc[0]['isabetli_np'])} şutta {int(ust.iloc[0]['gol_np'])} gol",
                foto_notu="gol anı"),
)

# 6. Kısır Hakimiyet (takım)
t = pd.read_csv(f"data/kisir_{SEZON}.csv", encoding="utf-8-sig")
t["ad"] = t["takim"]
t["alt"] = t["mac"].astype(str) + " maç · " + t["sut"].round(1).astype(str) + " şut/maç"
liste_gorseli(
    f"gorseller/kisir_{SEZON}{EK}.png",
    "Kısır Hakimiyet",
    f"Topu tutmak yetmez: topa %10 sahip olma başına üretilen gol beklentisi (xG)\nSüper Lig {SEZON_ADI}",
    gruplar=[(t[t["sahip"] >= 50].sort_values("xg_10_sahip"), KOTU, "▼ TOPU TUTAN  ·  en kısırdan en verimliye"),
             (t[t["sahip"] < 50].sort_values("xg_10_sahip", ascending=False), IYI,
              "▲ TOPU BIRAKAN  ·  en verimliden en kısıra")],
    sutunlar=[("sahip", "Topa\nsahip %", "{:.0f}", True), ("xg", "xG\n/maç", "{:.2f}", False)],
    cubuk=("xg_10_sahip", "%10 sahip\nbaşına xG", "{:.2f}"),
    kaynak=f"Veri: API-Football · ÇOK ERKEN ÖN İZLEME: takım istatistiği {int(t['mac'].sum() / 2)}/342 maç",
)

# 7. Süper Yedek
t = oku("super_yedek")
t["alt"] = t["takim"] + " · " + t["giris"].astype(str) + " kez oyuna girdi, " + t["dakika"].astype(str) + " dk"
takim = pd.read_csv(f"data/super_yedek_takim_{SEZON}.csv", encoding="utf-8-sig")
takim["ad"] = takim["takim"]
takim["alt"] = takim["giris"].astype(str) + " oyuncu değişikliği, " + takim["dakika"].astype(str) + " dk"
ust = t.head(KISI)
liste_gorseli(
    f"gorseller/super_yedek_{SEZON}{EK}.png",
    "Süper Yedek",
    f"Yedek kulübesinden oyuna girdiği maçlarda gol ve asist\nSüper Lig {SEZON_ADI}",
    gruplar=[(ust, IYI, "▲ SÜPER YEDEKLER"),
             (takim.head(5 if KAPAK else 6), RENK["vurgu"], "■ EN VERİMLİ YEDEK KULÜBELERİ")],
    sutunlar=[("gol", "Gol", "{:.0f}", False), ("asist", "Asist", "{:.0f}", False)],
    cubuk=("ga", "Gol +\nasist", "{:.0f}"),
    ortak_olcek=False,  # oyuncu ve takım toplamları farklı büyüklükte
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Sadece oyuna sonradan girdiği maçlar",
    kapak=kapak(ust, "SÜPER YEDEK", lambda s: f"{int(s['ga'])}",
                f"yedekten girip gol + asist · {int(ust.iloc[0]['giris'])} girişte", foto_notu="oyuna girdiği maçta gol"),
)

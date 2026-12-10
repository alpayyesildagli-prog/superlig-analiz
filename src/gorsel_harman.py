"""Harman istatistik içeriklerinin görselleri (Instagram, 1080x1350), ortak liste şablonuyla.

Önce harman.py çalıştırılmış olmalı (data/*_2024.csv). Her içerik bir PNG üretir:
  gorseller/hem_cok_2024.png, sirk_silah_2024.png, gecit_2024.png, temiz_sert_2024.png,
  bitirici_2024.png, kisir_2024.png, super_yedek_2024.png   (logolu, prototip: repoya girmez)

Kullanım: python src/gorsel_harman.py
"""
import pandas as pd

from gorsel_liste import liste_gorseli
from tema import RENK
from veri import mac_sayisi

IYI, KOTU = RENK["az"], RENK["fazla"]  # mavi: övülen grup, turuncu: karşıt grup
KISI = 8
ON_IZLEME = f"ÖN İZLEME {mac_sayisi()}/342 maç"


def oku(ad):
    t = pd.read_csv(f"data/{ad}_2024.csv", encoding="utf-8-sig")
    if "oyuncu" in t:
        t["ad"] = t["oyuncu"]
    return t


# 1. Hem Çok, Hem Doğru, Hem Dikine
t = oku("hem_cok")
t["alt"] = t["takim"]
liste_gorseli(
    "gorseller/hem_cok_2024.png",
    "Hem Çok, Hem Doğru, Hem Dikine",
    "Çok pas atanın isabeti düşer, dikine oynayanın hatası artar.\n"
    "Üçünü birden yapabilen orta sahalar · Süper Lig 2024-25",
    gruplar=[
        (t[t["ucunde_ustte"]].nlargest(KISI, "skor"), IYI, "▲ ÜÇÜNDE DE LİG ORTALAMASININ ÜSTÜNDE"),
        (t[t["yatay"]].nlargest(KISI, "pas_90"), KOTU, "▼ ÇOK VE DOĞRU AMA YATAY  ·  dikine pas az"),
    ],
    sutunlar=[("pas_90", "Pas\n/90", "{:.1f}", True), ("isabet", "İsabet\n%", "{:.0f}", False),
              ("isabet_farki", "Beklenenden\n(isabet)", "{:+.1f}", False)],
    cubuk=("kilit_pas_90", "Kilit pas\n/90", "{:.2f}"),
    aciklama="Beklenen isabet: orta sahalarda pas sayısı arttıkça isabetin nasıl değiştiğine göre hesaplanır.\n"
             "Kilit pas: şutla biten pas.",
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Orta sahalar, en az 900 dk",
)

# 2. Sirk mi, Silah mı?
t = oku("sirk_silah")
t["alt"] = t["takim"] + " · %" + t["calim_basari"].round(0).astype(int).astype(str) + " çalım başarısı"
liste_gorseli(
    "gorseller/sirk_silah_2024.png",
    "Sirk mi, Silah mı?",
    "Çok çalım atan orta saha ve forvetler: çalımlar sonuca dönüşüyor mu?\n"
    "Sonuç = 90 dakikada kilit pas + isabetli şut · Süper Lig 2024-25",
    gruplar=[(t.nlargest(KISI, "uretim_90"), IYI, "▲ SİLAH  ·  çalım atıyor, sonuç üretiyor"),
             (t.nsmallest(KISI, "uretim_90"), KOTU, "▼ SİRK  ·  çalım atıyor, sonuç yok")],
    sutunlar=[("calim_90", "Çalım\n/90", "{:.1f}", True), ("ga_90", "G+A\n/90", "{:.2f}", False)],
    cubuk=("uretim_90", "Sonuç\n/90", "{:.2f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · En az 900 dk, 90 dk'da 2+ çalım denemesi",
)

# 3. Geçit Vermeyen
t = oku("gecit")
t["alt"] = t["takim"] + " · ikili kazanma %" + t["ikili_kazanma"].round(0).astype(int).astype(str)
liste_gorseli(
    "gorseller/gecit_2024.png",
    "Geçit Vermeyen",
    "Defans oyuncularının 90 dakikada kaç kez çalımla geçildiği\nSüper Lig 2024-25",
    gruplar=[(t.nsmallest(KISI, "gecilme_90"), IYI, "▲ GEÇİT VERMEYENLER"),
             (t.nlargest(KISI, "gecilme_90"), KOTU, "▼ EN ÇOK GEÇİLENLER")],
    sutunlar=[("ikili_90", "İkili\n/90", "{:.1f}", False), ("gecilme", "Geçilme\n(toplam)", "{:.0f}", False)],
    cubuk=("gecilme_90", "Geçilme\n/90", "{:.2f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Defans oyuncuları, en az 900 dk",
)

# 4. Temiz Sertler
t = oku("temiz_sert")
t["alt"] = t["takim"] + " · " + t["pozisyon"].map({"D": "defans", "M": "orta saha"})
liste_gorseli(
    "gorseller/temiz_sert_2024.png",
    "Temiz Sertler",
    "Çok top kapıp araya giren ama faul yapmayanlar · 2024-25\n"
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
liste_gorseli(
    "gorseller/bitirici_2024.png",
    "Bitirici mi, Savurgan mı?",
    "Kaleyi bulan şutların yüzde kaçı gol oldu?\nPenaltılar hariç · Süper Lig 2024-25",
    gruplar=[(t.nlargest(KISI, "donusum"), IYI, "▲ BİTİRİCİLER"),
             (t.nsmallest(KISI, "donusum"), KOTU, "▼ SAVURGANLAR  ·  kaleyi buluyor, atamıyor")],
    sutunlar=[("isabetli_np", "İsabetli\nşut", "{:.0f}", False), ("gol_np", "Gol", "{:.0f}", True)],
    cubuk=("donusum", "Gole\nçevirme %", "{:.0f}"),
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Penaltı hariç en az 12 isabetli şut",
)

# 6. Kısır Hakimiyet (takım)
t = pd.read_csv("data/kisir_2024.csv", encoding="utf-8-sig")
t["ad"] = t["takim"]
t["alt"] = t["mac"].astype(str) + " maç · " + t["sut"].round(1).astype(str) + " şut/maç"
liste_gorseli(
    "gorseller/kisir_2024.png",
    "Kısır Hakimiyet",
    "Topu tutmak yetmez: topa %10 sahip olma başına üretilen gol beklentisi (xG)\nSüper Lig 2024-25",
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
takim = pd.read_csv("data/super_yedek_takim_2024.csv", encoding="utf-8-sig")
takim["ad"] = takim["takim"]
takim["alt"] = takim["giris"].astype(str) + " oyuncu değişikliği, " + takim["dakika"].astype(str) + " dk"
liste_gorseli(
    "gorseller/super_yedek_2024.png",
    "Süper Yedek",
    "Yedek kulübesinden oyuna girdiği maçlarda gol ve asist\nSüper Lig 2024-25",
    gruplar=[(t.head(KISI), IYI, "▲ SÜPER YEDEKLER"),
             (takim.head(6), RENK["vurgu"], "■ EN VERİMLİ YEDEK KULÜBELERİ")],
    sutunlar=[("gol", "Gol", "{:.0f}", False), ("asist", "Asist", "{:.0f}", False)],
    cubuk=("ga", "Gol +\nasist", "{:.0f}"),
    ortak_olcek=False,  # oyuncu ve takım toplamları farklı büyüklükte
    kaynak=f"Veri: API-Football · {ON_IZLEME} · Sadece oyuna sonradan girdiği maçlar",
)

"""Sportmonks API v3 ortak bağlantı modülü.

Anahtar (token) koda yazılmaz: SPORTMONKS_TOKEN ortam değişkeninden okunur
(Windows kullanıcı ortam değişkeni / GitHub secret, API_FOOTBALL_KEY ile aynı düzen).

Kullanım:
    from sportmonks import istek, hepsi
    lig = istek("leagues/600", include="currentSeason")["data"]
    maclar = hepsi("fixtures/between/2026-08-01/2026-12-31", filters="fixtureLeagues:600")

Sportmonks'ta tek istekle bağlı veriler de alınabilir ("include"): örneğin bir maçla
birlikte kadrolar, olaylar ve istatistikler. Bu, API-Football'daki 3 ayrı isteğin yerini tutar.
"""
import os
import time

import requests

BASE_URL = "https://api.sportmonks.com/v3"
SUPER_LIG = 600  # Sportmonks'un Süper Lig numarası (xG kapsam tablosunda "Super Lig | Turkey | 600")
BEKLEME_SANIYE = 1.0  # saatte en az 2.000 istek hakkı var; 1 sn bekleme bunun çok altında kalır


def _token():
    token = os.environ.get("SPORTMONKS_TOKEN")
    if not token:
        raise SystemExit("SPORTMONKS_TOKEN ortam değişkeni yok. Anahtarı ekleyip terminali yeniden aç.")
    return token


def istek(yol, alan="football", **parametreler):
    """Tek bir istek atar ve JSON cevabını döndürür. Hata olursa açıklamasını yazıp durur.

    yol: "leagues/600" gibi. alan: "football" ya da "core" (tip tanımları core'da).
    """
    parametreler["api_token"] = _token()
    cevap = requests.get(f"{BASE_URL}/{alan}/{yol}", params=parametreler, timeout=60)
    time.sleep(BEKLEME_SANIYE)
    veri = cevap.json() if cevap.headers.get("content-type", "").startswith("application/json") else {}
    if cevap.status_code != 200:
        mesaj = veri.get("message") or cevap.text[:300]
        raise RuntimeError(f"{cevap.status_code} {yol}: {mesaj}")
    if "rate_limit" in veri:
        kalan = veri["rate_limit"].get("remaining")
        if kalan is not None and kalan < 20:
            print(f"  (uyarı: bu saat için {kalan} istek kaldı)")
    return veri


def hepsi(yol, alan="football", **parametreler):
    """Sayfalı uç noktalarda bütün sayfaları gezip "data" listelerini birleştirir."""
    sonuc, sayfa = [], 1
    while True:
        veri = istek(yol, alan=alan, page=sayfa, per_page=50, **parametreler)
        parca = veri.get("data") or []
        sonuc.extend(parca if isinstance(parca, list) else [parca])
        if not (veri.get("pagination") or {}).get("has_more"):
            return sonuc
        sayfa += 1

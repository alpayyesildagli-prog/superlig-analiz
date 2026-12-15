"""Projenin tek ayar yeri: hangi sezon işleniyor?

Sezon numarası API-Football'un kullandığı başlangıç yılıdır: 2024 = 2024-25, 2026 = 2026-27.
Varsayılan 2024 (prototip verisi). Başka sezon için kodu değiştirmeye gerek yok,
SEZON ortam değişkeni yeter:

    PowerShell:  $env:SEZON = "2026"; python src/harman.py
    bash:        SEZON=2026 python src/harman.py
    Robot:       GitHub'da Settings → Secrets and variables → Actions → Variables → SEZON

Bütün betikler sezonu buradan alır: dosya yolları (data/maclar/<sezon>, *_<sezon>.csv)
ve görsellerdeki "Süper Lig 2024-25" yazısı.
"""
import os

SEZON = int(os.environ.get("SEZON") or 2024)
SEZON_ADI = f"{SEZON}-{str(SEZON + 1)[-2:]}"  # 2024 -> "2024-25"

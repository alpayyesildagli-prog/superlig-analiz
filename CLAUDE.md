# superlig-analiz: Claude için proje notları

Bu dosyayı Claude Code her oturumun başında otomatik okur. Projenin geçmişi, alınan kararlar ve çalışma kuralları burada.

## Ürün hedefi (8 Aralık 2026'da netleşti)
**2024-25 verisi sadece prototip.** Asıl hedef: **2026 sezonunu (güncel sezon) gün gün** işleyip Instagram'da yayınlamak. Bu yüzden:
- Kaynak seçerken "tek seferlik indirme" değil, **sürekli/günlük çalışan, yayına izin veren** kaynak düşünülmeli. 2026 için zaten ücretli plan gerekecek (API-Football ücretsiz planı güncel sezonu vermiyor); prototipin amacı hangi servise para verileceğine veriyle karar vermek.
- Prototipte **ücretsiz denenebilecek her şey denenmeli.**
- **Kazıma (scraping) yok:** Sofascore/FotMob vb. kullanım koşulları yasaklıyor, xG/xA lisanslı veri (FBref Ocak 2026'da Opta'nın talebiyle tüm gelişmiş istatistikleri kaldırdı). Günlük + herkese açık yayın en riskli senaryo.

## Kullanıcı ve çalışma tarzı
- Kullanıcı yazılıma **sıfırdan** başladı. Amacı VS Code, Git/GitHub ve otomasyon (GitHub Actions) öğrenmek. Bu proje bir **öğrenme projesi**; amaç sadece kodun çalışması değil, kullanıcının ne yaptığını anlaması.
- İletişim **Türkçe**. Samimi ama net ve doğrudan; laf kalabalığı yok.
- **Her mesajda tek bir iş.** Birden fazla adımı aynı anda yığma; kullanıcı "kafamı karıştırıyorsun" uyarısı yaptı.
- Kullanıcının daha önce görmediği **hiçbir kavramı bildiğini varsayma.** Yeni bir terim çıkınca önce kısaca ne olduğunu açıkla ("Yeni kavram: ...").
- Kullanıcının görmediği bir şeyi ("data klasörü açmıştık" gibi) yapılmış sayma.
- Kodu kullanıcının kendisinin yazıp/yapıştırıp çalıştırması, commit'lemesi tercih ediliyor; komutları tek tek ve ne işe yaradıklarıyla birlikte ver.
- **9 Aralık:** Kullanıcı meşgulken "push/pull dahil her şeyi sen yap" dedi; o durumda Claude branch'leri kendisi main'e merge edip push'layabilir (ev bilgisayarında `gh` yok, PR yerine yerel `git merge --no-ff`). Merge edilmiş branch'ler silinir.
- **İş bölümü "duruma göre" (8 Aralık):** Yeni bir şey öğrenecekse kullanıcı yapar; rutin/tekrar işleri kullanıcı isterse Claude kendisi yapar ve sadece kararları sorar. Claude yaparken de aynı akış: branch → küçük, anlamlı commit'ler → push → kullanıcıya PR linki (merge'ü kullanıcı yapar; ev bilgisayarında `gh` yok). Kullanıcı Codespace'ten `git pull`/`git log` ile izleyebilir.
- VS Code arayüzü Victus'ta İngilizce; iş bilgisayarında tarayıcı çevirisi yüzünden Türkçe görünebiliyor. Buton adlarında gerekirse ikisini birden yaz.
- Kullanıcı Beşiktaşlı. Analizler tarafsız kalmalı.

## Çalışma ortamları
| | Ev (HP Victus, Windows 11) | İş bilgisayarı |
|---|---|---|
| Nerede | `C:\Users\alpay\Projeler\superlig-analiz`, yerel VS Code | Tarayıcıda GitHub Codespaces (kurulum yok) |
| Python | Projeye özel sanal ortam: `.venv` (Python 3.14). Terminalde `(.venv)` yoksa: `.venv\Scripts\Activate.ps1` | Codespace içinde hazır |
| API anahtarı | Windows kullanıcı ortam değişkeni `API_FOOTBALL_KEY` | GitHub Codespaces secret `API_FOOTBALL_KEY` |
| Terminal | PowerShell | bash |

**Çalışma düzeni (7 Aralık 2026 kararı):** Ana yöntem ev bilgisayarındaki VS Code + Claude Code. Kullanıcı dışarıdayken Claude uygulamasından **Remote Control** ile bu oturuma bağlanır (ev bilgisayarı açık ve uyanık olmalı). Codespaces sadece yedek: gerektiğinde tarayıcıdan açılıp terminal işi yapılır. Codespace'te Claude Code `.devcontainer/devcontainer.json` sayesinde otomatik kurulu gelir, sadece giriş gerekir (giriş sırasında localhost hatası çıkarsa terminaldeki "Browser didn't open?" bağlantısı kullanılır). Konuşmalar cihazlar arasında aktarılmaz; ortak hafıza bu dosya, o yüzden önemli kararlar buraya yazılıp push'lanır.
- Bazen ev arkadaşının (Alper) ortak yedek bilgisayarından girer. Oradaki VS Code'a Alper'in GitHub'ı bağlı, **dokunulmaz**; kullanıcı tarayıcıda kendi hesabıyla Codespaces kullanır.

**Önemli, ev bilgisayarında hesap ayrımı:** Bu bilgisayarda başka birinin (ev arkadaşının) GitHub girişi ve kendi Instagram projesi var. **Onlara dokunulmayacak.**
- Bu reponun remote adresi kullanıcı adını içeriyor: `https://alpayyesildagli-prog@github.com/alpayyesildagli-prog/superlig-analiz.git`. Böylece Git Credential Manager bu repo için ayrı bir giriş kullanıyor.
- Git kimliği **sadece bu repoya özel** (`--global` değil) ayarlı: `user.name=alpayyesildagli-prog`, `user.email=364885252+alpayyesildagli-prog@users.noreply.github.com` (GitHub gizli adresi; 9 Aralık'ta kullanıcı onayıyla Gmail'den değiştirildi, çünkü GitHub e-posta gizliliği koruması Gmail'li commit push'larını reddediyor). Push sessizce başarısız olabilir: `-q` ile push edip sonucu kontrol etmeden geçme.
- `git config --global` ile kimlik ayarlama, kayıtlı Windows kimlik bilgilerini (cmdkey) silme, ev arkadaşının girişini değiştirme.

## Veri kaynağı: API-Football (ücretsiz plan)
- Base URL `https://v3.football.api-sports.io`, header `x-apisports-key`. Süper Lig `league=203`.
- **Ücretsiz planın sınırları (test edilerek bulundu):**
  - Sadece **2022–2024 sezonları**. Güncel sezon (2026) için hata veriyor: `Free plans do not have access to this season, try from 2022 to 2024.` Bu yüzden çalışılan sezon **2024 (2024-25)**.
  - Günde **100 istek**, dakikada ~10 istek (istekler arası 7 sn bekleme kullanılıyor).
  - Sayfalı uç noktalarda **en fazla 3 sayfa** (`page` ≤ 3).
- 2024-25 Süper Lig'de **19 takım**, takım başına 36 maç, toplam **342 maç**.
- Günlük kota **00:00 UTC'de (TR 03:00) sıfırlanıyor.**

## Alınan kararlar ve nedenleri
1. **`/players` uç noktası yetersiz çıktı.** Ligin tamamı 3 sayfa sınırına takıldı. Takım takım çekildi (`src/oyuncu_cek.py`), ama 8 takımda kadro 60'ı aştığı için eksik kaldı. `src/kontrol.py` ile dakika toplamları kontrol edildi (beklenen 36 × 990 = 35.640): Fenerbahçe %60, Trabzonspor %70, Beşiktaş %84. Livaković, Szymański, En-Nesyri gibi as oyuncular eksikti. **Sonuç: `data/oyuncular_2024.json` güvenilir değil, analizde kullanılmayacak.**
2. **Çözüm: maç maç veri.** `/fixtures/players?fixture=ID` her maçın tüm oyuncu istatistiklerini veriyor (dakika, reyting, gol, asist, şut, pas, ikili mücadele, kart...). 342 istek gerekiyor; günde 90'ar istekle 4 güne bölündü.
3. **Logo, oyuncu fotoğrafı ve maç görüntüsü yayında kullanılmayacak** (11 Aralık, kullanıcı kararı: PROTOTİPTE fotoğraf için lisansa takılma; haber sitelerinin kapak fotoğrafları (og:image) ve Wikipedia/Commons fotoğrafları `gorseller/fotolar/`'a indirilir, repoya girmez, görselde "Fotoğraf: <kaynak> · sadece prototip" yazar. İstatistik verisi için kazıma yasağı aynen geçerli.) (11 Aralık: kullanıcı kapaklı, maç fotoğraflı tasarım istedi; prototipte yer tutucu var, yayın için foto kaynağı/lisans kararı AÇIK: ajans editoryal lisansı fotoğrafın değiştirilmesine ("Hulk" gibi) genelde izin vermez; alternatif kendi illüstrasyon) (marka ve telif hakkı). **İstisna (9 Aralık, kullanıcı kararı):** prototip görsellerde kulüp logoları kullanılıyor (`tema.logo()`, API-Football medya adresi, kotadan düşmüyor). Logolar ve logolu PNG'ler `.gitignore`'da, repoya girmez; yayın öncesi kaldırılacak. Görseller kendi tasarımımız olacak: takım adları metin olarak, kulüp renkleri, grafikler. Hedef ileride bir Instagram istatistik sayfası.

## Dosyalar
| Dosya | Ne yapar |
|---|---|
| `src/puan_durumu.py` | Puan durumunu ekrana yazar (varsayılan sezon 2024) |
| `src/veri_cek.py` | Puan durumunu `data/puan_durumu_2024.json` dosyasına kaydeder |
| `src/oyuncu_cek.py` | Eski yöntem (takım bazlı oyuncu listesi). Eksik veri verir, kullanılmıyor |
| `src/kontrol.py` | Oyuncu verisinin eksiksizliğini dakika toplamıyla kontrol eder (API isteği atmaz) |
| `src/fikstur_cek.py` | Sezon fikstürünü `data/fikstur_2024.json` dosyasına kaydeder (1 istek) |
| `src/mac_testi.py` | Tek bir maçın oyuncularını ekrana yazar (test amaçlı) |
| `src/mac_verisi_cek.py` | Bitmiş maçların oyuncu verisini `data/maclar/2024/<mac_no>.json` olarak kaydeder. **Daha önce çekilmiş maçları atlar**, kaldığı yerden devam eder. Argüman: bir turdaki en fazla maç (varsayılan 90) |
| `src/tek_mac_tablo.py` | pandas öğrenme adımı: tek maç dosyasını temiz bir tabloya çevirir |
| `src/sezon_tablosu.py` | **Reyting motoru.** Tüm maçları birleştirir, oyuncu başına sezon tablosu çıkarır, `data/sezon_2024.csv`'ye yazar, dakika şartıyla sıralar. Argüman: minimum dakika (varsayılan 900). Örnek: `python src/sezon_tablosu.py 150` |
| `src/takim_ist_cek.py` | Bitmiş maçların **takım istatistiklerini** (xG dahil, `/fixtures/statistics`) `data/takim_ist/2024/<mac_no>.json` olarak kaydeder. Atlayarak devam eder. Başta `/status` ile kalan kotaya bakar (kotadan düşmez, ama sayaç gecikmeli güncellenebiliyor; kota dolunca `/status` da hata döner, betik bunu 0 sayar), en fazla `kalan - 1` çeker. Robot bunu oyuncu verisinden sonra çalıştırır; elle çalıştırmak serbest ama TR 03:00–06:15 arası değil |
| `src/olay_cek.py` | Maç olaylarını (gol dakikası, kart, değişiklik; `/fixtures/events`) `data/olaylar/2024/<mac_no>.json` olarak kaydeder. `takim_ist_cek.py` ile aynı yapı (kota kontrolü, atlayarak devam). Boş gelen maç kaydedilmez. Puan kazandıran goller ve son 15 dk puan durumu için |
| `src/takim_xg.py` | Takım xG analizi: `data/takim_xg_2024.csv` (xG/xGA ve gerçek golle fark), `data/xpts_2024.csv` (hak eden puan durumu: maç başına Poisson ile beklenen puan), `data/ic_dis_2024.csv` (iç saha/deplasman). API isteği atmaz |
| `src/kaleci.py` | Kaleci kurtarış yüzdesi (oyuncu verisinden: kurtarış / (kurtarış + yenilen)), `data/kaleci_2024.csv`. Argüman: min dakika (varsayılan 900) |
| `src/tema.py` | **Görsel şablonu.** Koyu yeşil tema renkleri (`RENK`), `yeni_kart(baslik, alt_baslik)` 1080×1350 kart açar, `kaydet(fig, yol, kaynak)` alt bilgiyle PNG yazar. Font DejaVu Sans (Türkçe destekli, her ortamda var). Renkler koyu zeminde kontrast kontrolünden geçti: turuncu `fazla` / mavi `az` (renk körlüğüne uygun çift) |
| `src/gorsel_xpts.py` | Hak eden puan durumu görseli, **liste düzeni** (kullanıcı tercihi: okuyucu takımı aramasın, listeye baksın): üstte "hak ettiğinden FAZLA puan alanlar", altta "AZ puan alanlar", ikisi de farkı büyükten küçüğe. Satır: logo, takım, aldığı puan, hak ettiği (xPts), fark çubuğu. `tema.yeni_kart(..., alan="piksel")` ile serbest piksel yerleşimi. Çıktı `gorseller/xpts_2024.png` (logolu, repoya girmez). Proje kökünden çalıştırılır |
| `src/gorsel_devre_arasi.py` | "Maçlar İlk Yarıda Bitseydi" görseli (başlık kullanıcı kararı: "devre arası puan durumu" sezon ortası tablosu gibi okunuyordu; görselde "devre" yerine "ilk yarı" denir) (liste: devre sırası, logo, devre puanı, gerçek puan, gerçek sıra ▲▼ değişimi, ikinci yarıların etkisi çubuğu: mavi kazanılan / turuncu kaybedilen; sağ üstte "ikinci yarıların kralı / dağılan" kutuları). Sıralama puan → averaj → atılan gol. Çıktı `gorseller/devre_arasi_2024.png` |
| `src/gorsel_buyuk_mac.py` | "Büyük Maç Adamı mı?" görseli (üstte büyük maç adamları, altta küçüklere aslan, 8'er oyuncu). Şablon: `gorsel_liste.py`. Çıktı `gorseller/buyuk_mac_2024.png` |
| `src/gorsel_liste.py` | **Ortak liste görseli şablonu** (`liste_gorseli`): 1-2 grup, satırda sıra, logo, ad + alt yazı, sayı sütunları, çubuk. **Kapaklı düzen** (`kapak={...}`, 11 Aralık, kullanıcı isteği): üstte listenin liderinin maç fotoğrafı, zemine eriyen geçiş, altında lider + değeri, altında 5'er kişilik liste. Fotoğraf `gorseller/fotolar/<oyuncu_id>.jpg` (gitignore'da), yoksa yer tutucu. Örnek: `python src/gorsel_buyuk_mac.py --kapak`. Satır boyu satır sayısına göre ayarlanır; `ortak_olcek=False` ile her grubun çubuğu kendi ölçeğinde. Uzun başlıklar `tema.yeni_kart`'ta otomatik küçülür |
| `src/harman.py` | Harman istatistik içeriklerinin analizi (7 CSV): `hem_cok`, `sirk_silah`, `gecit`, `temiz_sert`, `bitirici`, `kisir`, `super_yedek` (+ `super_yedek_takim`). Argüman: min dakika (varsayılan 900) |
| `src/gorsel_harman.py` | Bu 7 içeriğin görselleri (`gorseller/<ad>_2024.png`). Önce `harman.py` çalıştırılır. Veri eksikken alt bilgide "ÖN İZLEME x/342 maç" yazar. `--kapak`: liderin fotoğraflı kapaklı hali (`<ad>_2024_kapak.png`, 5'er kişi); foto kaynakları `FOTO_KAYNAK` sözlüğünde. Temiz Sertler'in lideri Tolga Kalender Eylül 2026'da hayatını kaybetti (haberler): o içerikte fotoğraflı kapak yok (`FOTO_YOK`) |
| `src/ayarlar.py` | **Sezon ayarı** (`SEZON`, `SEZON_ADI`); ortam değişkeni `SEZON` ile değişir, varsayılan 2024 |
| `src/sportmonks.py` | Sportmonks API v3 ortak bağlantı modülü (token `SPORTMONKS_TOKEN`) |
| `src/sm_kesif.py` | Sportmonks keşif: sezon, açık include'lar, örnek maç, tip tanımları (`data/sm/`) |
| `src/xg_testi.py` | Tek maçın **takım** istatistiklerini (`/fixtures/statistics`) yazar, 1 istek. xG'nin varlığını kanıtlamak için yazıldı |
| `.github/workflows/mac_verisi.yml` | GitHub Actions robotu |
| `.devcontainer/devcontainer.json` | Yeni Codespace'lerde `requirements.txt`'yi ve Claude Code'u (CLI + VS Code eklentisi) otomatik kurar |

## Bütçe kararı (15 Aralık 2026, kullanıcı): veri için en fazla **15–20 $/ay**, tek lig yeter
Sportmonks kayıt ekranında görülen fiyatlar: Pro 249 €, xG Basic Pro'da 99 € / Starter'da ~19 €; Starter + xG Basic ≈ 50 $/ay → bütçe dışı, **Sportmonks'tan vazgeçildi** (abonelik tamamlanmadı). Bütçeye uyan seçenek **API-Football Pro (~19 $/ay)**: güncel sezon + mevcut kodumuz neredeyse aynen çalışır; oyuncu xG/xA yok (takım xG var, oyuncu için kilit pas vekil). Aşağıdaki Sportmonks kodu ileride bütçe büyürse diye duruyor.

## 2026 sezonuna geçiş (15 Aralık 2026, kod HAZIR, Pro bekleniyor)
- **Sezon tek yerden:** `src/ayarlar.py` → `SEZON` (varsayılan 2024) ve `SEZON_ADI` ("2024-25"). Bütün betikler dosya yollarını ve görsellerdeki sezon yazısını buradan alır. Başka sezon için kod değişmez, `SEZON` ortam değişkeni yeter (PowerShell: `$env:SEZON = "2026"`). Yeniden düzenleme sonrası 2024 çıktıları eski kodla bire bir aynı çıktı (test edildi).
- **Robot:** sezonu GitHub repo değişkeni `SEZON`'dan okur (yoksa 2024). Her gün önce **fikstürü yeniler** (güncel sezonda yeni biten maçlar için; boş/erişimsiz gelirse eski dosyayı ezmez), sonra oyuncu → olay → takım ist. Elle çalıştırırken girilen limit üç adımın hepsine uygulanır.
- **Pro alındığı gün yapılacaklar:**
  1. API-Football panelinde Pro'ya geç (anahtar aynı kalmalı; değişirse GitHub secret `API_FOOTBALL_KEY` ve Windows değişkeni güncellenir).
  2. GitHub → Settings → Secrets and variables → Actions → **Variables** → New repository variable: `SEZON` = `2026`.
  3. Actions → "Günlük maç verisi" → Run workflow, limit **400** (biriken maçlar tek seferde; Pro günde 7.500 istek).
  4. Bilgisayarda analiz için: `$env:SEZON = "2026"` sonra betikler. Kalıcı yapmak istenirse Windows kullanıcı değişkeni.
  5. İlk veriyle kontrol: oyuncu alanları ve takım xG'si 2026'da da eksiksiz geliyor mu?

## Sportmonks'a geçiş (15 Aralık 2026, ASKIDA: bütçe kararıyla vazgeçildi)
Amaç: 2026-27 sezonunu ücretsiz denemede çekmek, oyuncu xG'sini ve alanları görmek, sonra ödeme kararı.
- Anahtar: `SPORTMONKS_TOKEN` ortam değişkeni (Windows kullanıcı değişkeni; robot için GitHub secret). Koda yazılmaz.
- `src/sportmonks.py`: ortak bağlantı (`istek`, `hepsi` sayfalama), Süper Lig = 600.
- `src/sm_kesif.py`: **anahtar gelince ilk çalışacak betik.** Lig/güncel sezon, maç listesi, hangi include'ların açık olduğu, örnek maç (`data/sm/ornek_mac.json`), tip tanımları (`data/sm/tipler.json`).
- Plan: 1) keşif → 2) `sm_cek.py`: sezonun bütün oynanmış maçlarını tek istekle (kadro + oyuncu istatistiği + olay + takım ist. + xG) çeker → 3) dönüştürücü: Sportmonks verisini `veri.py`'nin beklediği tablolara (`fikstur`, `oyuncu_maclari`) çevirir, böylece analiz/görsel kodu değişmez → 4) robot Sportmonks'a geçer.
- Deneme bitmeden (kayıt tarihi + 14 gün) devam/iptal kararı verilecek. Kayıt tarihi: (kullanıcı kaydolunca yazılacak).

## Robot (GitHub Actions)
- Her gün **03:15 UTC (TR 06:15)** çalışıyor, `mac_verisi_cek.py`'yi 90 limitle çalıştırıp `data/maclar` klasörünü `github-actions[bot]` adıyla commit'liyor.
- Elle çalıştırma: Actions → "Günlük maç verisi" → Run workflow (limit girilebilir).
- Anahtar repo Actions secret'ı olan `API_FOOTBALL_KEY`'den geliyor.
- 15 Aralık 2026: oyuncu verisi 342/342, **olaylar 342/342 (tamam)**, takım istatistiği 163/342 (tahmini ~17 Aralık). Oyuncu verisi tahmini **11 Aralık**, takım verisi ~**15 Aralık**.
- **Kurallar:**
  - `mac_verisi_cek.py` **elle çalıştırılmayacak**, yoksa robotla çakışır.
  - TR 03:00–06:15 arası API kullanılmayacak, robotun kotası yenmesin.
  - Bot her gün commit attığı için, **çalışmaya başlarken önce `git pull`.**
- **9 Aralık'tan itibaren sıra (kullanıcı kararı): oyuncu verisi → olaylar (`olay_cek.py`) → takım xG.** Her ek adım `continue-on-error`. Tahmini: oyuncu 11 Ara, olaylar ~15 Ara, takım xG ~19 Ara.
- **8 Aralık'tan itibaren ikinci görev:** oyuncu verisinden sonra `takim_ist_cek.py` kalan kotayla takım istatistiklerini çeker (`continue-on-error`, hata verse de oyuncu verisi commit'lenir). Oyuncu verisi bitince (11 Aralık) bütün kota buna kalır; takım verisi tahminen ~15 Aralık'ta tamamlanır. Sonrasında robotun kapatılması ya da 2026'ya uyarlanması kararı açık.

## Kullanıcının öğrendikleri (bunları tekrar uzun uzun anlatmaya gerek yok)
Repo, commit, push, pull, branch, pull request, merge, diff, clone, `.gitignore`, Markdown, JSON, API ve secret, sanal ortam (venv), fonksiyon, döngü, komut argümanı (`sys.argv`), GitHub Actions ve YAML'ın temel yapısı, Codespaces, devcontainer, `pip install`, `requirements.txt`.
pandas (7 Aralık'ta öğrendi): DataFrame, NaN, index, filtreleme (`tablo[koşul]`, `notna()`), `fillna`, `to_numeric`, `astype(int)`, `groupby().agg()` (first/last/count/sum/mean), `sort_values`, `round`, `head`, `shape`, `to_csv` (`utf-8-sig`), f-string, tek satırlık `if ... else`, `pathlib.Path.glob`.
Tercih: git işlerini **terminal komutlarıyla** yapmak istiyor (Source Control paneli değil), "hızlı yapmayı öğrenelim".

İş akışı: **branch aç → değiştir → commit → push → pull request → merge → main'e geç → pull.**

## Sıradaki adımlar
1. **Reyting analiz motoru (DEVAM EDİYOR, branch: `reyting-analizi`).** 7 Aralık 2026 durumu: Adım 1–4 bitti ve push'landı (pandas kurulumu, tek maç tablosu, tüm maçları birleştirme + oyuncu başına sezon tablosu, dakika şartı + CSV). 13 maçla test edildi: 402 oyuncu-maç satırı.
   - **Sıradaki adım 5 (kullanıcıya verildi ama yapılmadı, yeni oturumda baştan tarif et):** `sezon_tablosu.py`'de CSV kaydının hemen üstüne `ga_90` sütunu (`(gol+asist)/dakika*90`, 2 basamak); dosya sonuna 90 dk başına G+A sıralaması (ilk 10) ve pozisyona göre (G, D, M, F) en yüksek reytingli ilk 3. Test: `python src/sezon_tablosu.py 150`.
   - Sonra: PR aç → merge. Veri tamamlanınca (11 Aralık) `900` ile gerçek sıralama.
   - Veri tuzakları (kodda çözüldü): `null` → `NaN` → 0; `rating` metin geliyor (`"6.6"`); `passes.accuracy` yüzde değil **isabetli pas sayısı** (doğrulandı: hiçbir kayıtta toplamı geçmiyor); oyuna girmeyenlerin `minutes` değeri `null` (satır silinir); çok kısa oynayanın reytingi `null` olabilir (satır kalır, ortalamada atlanır); sezon ortası transfer için gruplama `oyuncu_id` ile, takım `last`.
   - Not: reytingler API-Football'un kendi formülü; Sofascore/FotMob ile karşılaştırılmamalı, paylaşımda kaynak belirtilmeli.
   - Maç dosyalarında oyuna girmeyen yedeklerin `rating` değeri `null`.
2. **xG / xA (8 Aralık araştırması).**
   - **API-Football takım xG'si VAR** (ücretsiz plan, Süper Lig 2024 test edildi): `/fixtures/statistics?fixture=ID` → `expected_goals` (örn. 0.76). **`goals_prevented` HATALI:** her maçta iki takıma aynı değer geliyor, kullanılmıyor; kaleci için kurtarış yüzdesi seçildi (kullanıcı kararı). Takım xG boru hattı kuruldu (`takim_ist_cek.py`, `takim_xg.py`, `kaleci.py`); kullanıcı dört çıktının hepsini ayrı ayrı istedi. Maç başına 1 istek. İçerik fikirleri: xG'ye göre "hak eden" puan durumu, şanslı/şanssız takımlar, üretilen/izin verilen xG.
   - **Oyuncu xG / xA API-Football'da YOK** (`/fixtures/players`'ta alan yok). Şimdilik vekil ölçü: 90 dk başına kilit pas, paylaşımda "fırsat yaratma" diye adlandırılacak, xA denmeyecek.
   - **15 Aralık Sportmonks araştırması (sitesi + dokümanları):** Süper Lig her ücretli planda seçilebilir (Starter €29/ay, 5 lig; Growth €99, 30 lig). Ücretli planlarda **14 gün ücretsiz deneme** (kredi kartı gerekir, tek sefer). Ücretsiz planda sadece Danimarka + İskoçya. xG eklentisi: takım + **oyuncu xG, xGoT**, npxG, xPTS; fiyat sayfalar arasında çelişkili (€15–19/ay Basic). **xA YOK**, şut bazında xG YOK. xG verisi 2024 sezonundan itibaren. 2026/27 kapsamı, oyuncu pas/çalım alanları ve kullanım şartları doğrulanmadı. API-Football Pro ~$19/ay, deneme bulunamadı, ücretsiz plan güncel sezonu vermiyor.
   - Oyuncu xG için en somut ücretli aday **Sportmonks xG Basic eklentisi** (oyuncu xG + şut bazında xG; temel paket üstüne ayrıca ücretli; ücretsiz planda yok). Süper Lig'de xA olup olmadığı ve fiyat **doğrulanmadı**, sitesinden/destekten teyit edilecek. TheStatsAPI, Goal API: xA doğrulanmadı.
   - Kendi xG modelimiz (StatsBomb açık verisiyle eğitilebilir) için Süper Lig **şut koordinatı** gerekiyor; ücretsiz kaynakta yok.
   - **Adım 6 (9 Aralık'ta Claude yaptı, `adim-6` branch'i):** en az kart listesinde kaleciler hariç tutuldu. `sezon_tablosu.py`'ye faul, sarı/kırmızı kart; `kilit_pas_90`, `faul_90`, `kart`; sıralamalar: orta saha kilit pas/90, defans faul/90, en çok kart, en az kart (eşitlikte çok oynayan önde, `sort_values(["kart","dakika"], ascending=[True, False])`).
3. **Transferler (done deal).** API'nin `/transfers?team=ID` uç noktası; önce ücretsiz planda çalışıp çalışmadığı 1 istekle test edilecek. Bonservis bedelleri çoğunlukla boş geliyor. Bedel için resmi kaynak **KAP** (BJK, FB, GS ve TS borsada işlem görüyor). Transferler haber gibi değil, kadro mühendisliği analizi olarak kullanılacak: gelen oyuncuların önceki sezon reytingleri, yaş profili değişimi.
4. **Görseller (9 Aralık başladı):** Tema koyu yeşil (kullanıcı kararı). Kulüp logosu yok. İlk deneme hak eden puan durumu; sıradaki adaylar kaleci, fırsat yaratma, faul/kart tabloları.
5. **Toparlama gözlemleri (9 Aralık, kullanıcıya sunuldu, onay bekliyor; onaysız silme yok):** silinmeye aday: `src/oyuncu_cek.py`, `src/mac_testi.py`, `src/kontrol.py` (eski `oyuncular_2024.json`'u kontrol ediyor), `data/oyuncular_2024.json` (2.5 MB, güvenilmez); API ayarı 8 dosyada tekrar ediyor → ortak `src/api.py`; README eski; yerel `oyuncu-verisi` branch'i ve GitHub'daki `siralamalar` branch'i merge edilmiş, silinebilir.
6. **İmza içerikler (9 Aralık, kullanıcı kararı).** Amaç: "kuru istatistik" değil, insanların paylaşıp tartışacağı seri formatlar (tarafsız ama kışkırtıcı). Hepsi `src/veri.py` ortak yükleyicisini kullanır, API isteği atmaz.
   - ✅ **Devre Arası Puan Durumu** (`devre_arasi.py`, fikstürden, 342 maçın hepsi): maçlar ilk yarıda bitseydi; geri dönüş ve kaçan galibiyet sayıları. Kullanıcı "bayıldı".
   - ✅ **Büyük Maç Adamı / Küçüklere Aslan** (`buyuk_mac.py`): büyük 4'e karşı reyting − diğerlerine karşı reyting, maç başı 45+ dk. **Adil şart (10 Aralık, kullanıcı isteği):** büyük 4 oyuncusunun önünde en fazla 6 büyük maç var, diğerlerinin 8; sabit "en az 4" büyük takım oyuncularını listeden atıyordu. Şart artık oynayabileceği büyük maçların yarısı (3 / 4). **Kaleciler ayrı listede** (büyüklere karşı çok şut → yapısal olarak yüksek reyting). Küçük örneklem: min maç şartı göster.
   - ✅ **O Olmadan** (`o_olmadan.py`): oyuncu ilk 11'deyken/değilken takımın maç başına puanı; transferde oyuncunun takımdaki dönemi esas. Korelasyon, maç sayıları gösterilmeli.
   - ✅ **Hakem Karnesi** (`hakem.py`): hakem başına kart/faul/penaltı/ev galibiyeti + **derbi karnesi** (büyük 4 arası 12 maç). Türkiye'de en çok tartışılan konu. **Kural: sadece rakam, yorum yok** ("X'i koruyor" denmez, hukuki risk).
   - 🟡 **Puan Kazandıran Goller** ("çok önemli, bu ülke gol atan adam seviyor"): gol dakikası lazım → `/fixtures/events` (342 istek). Ayrıca 8'i (son 15 dk puan durumu) da mümkün kılar.
   - ❌ "Kim taşıyor (G+A payı)" elendi: kullanıcıya göre gol/asist maç getirmez, 25 kurtarış yapan kaleciyi görmez.
   - Sonra düşünülecek: haftalık şanslı/şanssız (xG), son 15 dakika puan durumu.
   - **Harman istatistik fikirleri (10 Aralık, kullanıcı onayladı; 7'sinin de prototip görseli yapıldı: `harman.py` + `gorsel_harman.py`):** Kararlar: Sirk/Silah'ta defans hariç (bekin çalımı savunmadan çıkmak için); Temiz Sertler'in karşıtı "Boş Sertler" (az aksiyon, çok faul); Süper Yedek olay verisi beklemeden oyuncu verisinden (yedekken girdiği maçtaki G+A zaten girdikten sonra) + takım kulübesi; Kısır Hakimiyet takım xG'si tamamlanınca (~19 Ara) anlamlı olur.
     - **Hem Çok, Hem Doğru, Hem Dikine** (kullanıcının fikri): orta saha pas/90 + hacme göre beklenenden yüksek pas isabeti + kilit pas/90. Not: "kilit pas isabeti" yok; kilit pas = şutla biten pas, denenen sayısı bilinmiyor.
     - **Sirk mi, Silah mı?** çalım denemesi/başarısı vs sonuç (kilit pas, şut, gol).
     - **Temiz Sertler:** top kapma + araya girme + ikili mücadele/90 yüksek, faul + kart düşük (karşıtı: boş sertler).
     - **Geçit Vermeyen:** defans, ikili mücadeleye karşı 90 dk'da çalımla geçilme (`dribbles.past`).
     - **Bitirici mi, Savurgan mı?** penaltı hariç isabetli şut başına gol.
     - **Kısır Hakimiyet (takım):** topa sahip olma yüksek, xG düşük.
     - **Süper Yedek:** oyuna sonradan girip G+A (olay verisi gerekir); teknik direktör değişiklik karnesi.
     - Elenen: Faul Mıknatısı.
7. Diğer fikirler: Instagram formatında (1080×1350) puan durumu görseli (matplotlib), proje toparlama (tekrar eden API ayarlarını ortak bir modüle almak, eski `oyuncu_cek.py` / `oyuncular_2024.json` / `mac_testi.py` dosyalarını kaldırmak), robot için Telegram bildirimi, GitHub Pages panosu.

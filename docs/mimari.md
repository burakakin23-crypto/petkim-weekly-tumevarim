# Mimari

Petkim haftalık forecast sisteminin yapısı. STAR-Weekly-Forecast reposunun mimarisi, kod iskeleti, pano ve runbook yapısı Petkim'e uyarlanarak alındı (`KARAR_GUNLUGU.md` "STAR mimarisinin uyarlanması (04.12.2026)"). Kurulum sırası: `docs/faz2_plan.md`. Rakam içermez.

## Ne alındı, ne alınmadı

| STAR'dan alınan (yapı) | Alınmayan (Petkim'de yeniden çıkarılır) |
|---|---|
| Parçalar: intake, okuyucular, Motor A, Motor B, result katmanı ve bridge, hakem, çıktılar, tek komutla koşu | Eşikler ve toleranslar |
| Okuyucu sözleşmesi: her değer kaynağını (dosya, sayfa, hücre, etiket) taşır; motorlar ham Excel okumaz | Hesap eşlemeleri (satır sözlüğü, kalem kataloğu, stok ve malzeme eşlemeleri) |
| Bulgu sınıfları: Blocker / Warning / Info | Sayısal kurallar ve muhasebe yöntemleri |
| Hakem sınıfları: F1 yöntem, F2 kapsam, F3 model-girdi hatası; hedef açıklanamayan fark sıfır | STAR'a özgü okuyucular, versiyon tipleri ve koşu seçenekleri |
| "Ajan yorumlar, kod hesaplar" ilkesi; intake onay tablosu | Soru kayıtları, kararlar ve bilinen sorunlar |
| Pano ve yönetim görünümü yapısı; runbook (iş sırası) yapısı | Pano içeriği: Petkim'de hedef yönetim sunumunun Petkim slaytlarıdır (Anayasa 4) |

Petkim'e ait her eşik, eşleme ve kural Petkim dosyalarından çıkarılır; belirsiz olan kullanıcıya sorulur (Anayasa 1 ve 2).

## Akış

```
_inputs/ (ham dosyalar, repo dışı)
   → src/intake.py        dosyayı içeriğinden tanır, rol ve periyot verir, paketi denetler
   → src/readers/         her rol için okuyucu: değer + kaynak hücre
   → src/engine_a/        Motor A: model aynası (ekibin modelini aynı girdilerle yeniden üretir)
   → src/engine_b/        Motor B: bağımsız P&L (modele bakmadan)
   → src/bridge.py        result katmanı: Motor A + hesaplanan düzeltmeler + yönetim düzeltmeleri
   → src/referee/         hakem: farkları F1 / F2 / F3 olarak sınıflar, teslim kapısı
   → src/outputs/         koşu kaydı, Excel, pano, sunum beslemesi
src/run.py = tek komut: intake → (Motor A) → bridge → Excel; Motor B, hakem ve onay tablosu henüz yok
_staging/ (onaylı girdiler, repo dışı)   _runs/ (rakamlı çıktılar, repo dışı)
```

## Parçalar ve Petkim'deki durumu

| Parça | Görevi | Durum |
|---|---|---|
| Intake | Dosya tanıma, periyot, paket kontrolleri, onay tablosu | Adım 2.1 – rol tanıma yazıldı (`src/intake.py`, `config/intake.yaml`); periyot, diğer kontroller ve onay tablosu sırada |
| Okuyucular | Rol başına okuyucu | İlgili adımla birlikte yazılır |
| Motor A | Model aynası: girdi sayfaları → işletme maliyeti, üretim maliyeti ve stok döngüsü → P&L (EBITDA'ya kadar, forecast ayları) | Adım 2.2 – hesap çekirdeği `main`'de; `.xlsb` modelin hesap kopyasına çevrilmesi ve girdi dosyalarının modelin bağlantı hücrelerine yazılması yazıldı. Model dosyası şablon olarak gerekir. Sırada: kayıtlı modelle satır satır F3 raporu, Model Alt dışındaki girdiler |
| Bridge | Model EBITDA'sından result EBITDA'sına basamaklar | Adım 2.3 – yazıldı (`src/bridge.py`, `src/readers/result_file.py`, `config/bridge.yaml`): result dosyasının EBITDA satırı kendi formülleriyle satırlara, satırlar kaynaklı terimlere ayrılır; ana model bağlantısı içerikten tanınır; Motor A ile karşılaştırma F3 adayı verir. Düzeltmelerin hesaplanan / yönetim ayrımı kararlaştırılmadı |
| Kalıp koşusu (modelsiz) | Haftalık model ve Model Alt verilmeden koşu: Model Alt RAW'dan üretilir, aylık n+m modeli koşu ayına çevrilir, Motor A çalışır | `src/kalip/`, `src/model_alt/` – `main`'de. Kullanıcı kuralları kalıba işlenir (stok raporu bağlantıları, STAR özkaynak payı, ithal etilen katsayısı, ağır nafta / reformat oranı). Sırada: ara dosyaların (Forecast, Hammadde Planı, Üretim Planı, Model Alt) dosya olarak üretilmesi, result köprüsünün koşuya bağlanması |
| Stok kontrolü | Koşu ayında kapanış stoğu eksiye dönen kalemi bildirir; kalıp koşusunda eksiyi kapatan miktarı ekleyip yeniden koşar | `src/model_kod/stok_kontrol.py`, `src/kalip/kos.py` – `main`'de. Ekleme açılış stoğuna; açılışta birim maliyeti olmayan kalemde alıma |
| Ara dosya üretimi | Forecast, Hammadde Planı ve Üretim Planı ara çalışmaları ile Model Alt'ı dosya olarak üretir: ekibin son dosyası kalıp, bağlantılar yeni girdilere çevrilir, formüller kendi motorumuzla yeniden hesaplanır, kullanıcı kuralları kalıptaki hücrenin yerine geçer | `src/ara/` – kalıp koşusuna bağlı (`--kalip-*`); çıktı koşu klasörünün `ara/` altına ve pakete girer; Model Alt'ın iki yolu (tarif, ara dosyalar) her koşuda karşılaştırılır. Sırada: ay değişiminde kalıbın yeni aya taşınması, dosya adlarının periyoda göre verilmesi |
| Motor B | Ham girdilerden bağımsız P&L | Adım 2.4 – iskelet |
| Hakem | F1 / F2 / F3 sınıflaması | Adım 2.5 – iskelet |
| Pano ve sunum | Yönetim sunumunun Petkim slaytları ve aynı veriyi gösteren pano | İskelet; kapsamı `KARAR_GUNLUGU.md` "Nihai çıktının kapsamı" |
| Runbook | Koşunun iş sırası | Şablon: `docs/runbooks/SABLON.md` |

## Motor A için bilinen yapı

04.12.2026 deneme koşularında dosyadan okunan yapı (`KARAR_GUNLUGU.md` "Deneme koşusu" bölümleri); ekip teyidi yoktur, kural değildir:

- Model Alt Çalışması ana modelin üç girdi sayfasını besler; ilk aşamada hazır girdi olarak alınır.
- İşletme maliyeti, üretim maliyeti ve stok sayfaları döngüsel bağlıdır; modeldeki makro bu döngüyü kopya alanını yapıştırma alanına yakınsayana kadar yazarak kırar. Motor A aynı yakınsamayı kendi hesabında yapar.
- Financial Results modelin düz kopyası değildir; forecast aylarında model dışı düzeltmeler eklenir. Bunlar bridge'in basamaklarıdır.

## Bulgu ve hakem sınıfları

- **Blocker:** koşu teslim edilemez. **Warning:** teslim edilir, kullanıcıya gösterilir. **Info:** bilgi.
- **F1 yöntem:** iki motor aynı kalemi farklı yöntemle hesaplıyor. **F2 kapsam:** bir motorda olan kalem diğerinde yok. **F3 model-girdi hatası:** model, girdisinden farklı bir değer taşıyor.

Hangi bulgunun hangi sınıfa girdiği Petkim için tek tek kararlaştırılır; STAR'ın listesi alınmadı.

## Yıl geçişi ve yıllık kalıp (24–26.12.2026)

Yeni yılda kalıp, yılda bir verilen bütçe modeli ve yıllık dosyalardır (yıllık Model Alt; Forecast, Hammadde Planı ve Üretim Planı ara dosyaları). Haftalık mantık değişmez; iki parça yıllık dosyaları haftalık çalışmaya bağlar:

| Parça | Ne yapar |
|---|---|
| `src/kalip/yil_kalibi.py` | Bütçe modelinin açılış stoğu hücrelerini bir önceki yılın haftalık kalıbındaki stok raporu bağlantılarına çevirir (yılda bir, dosya düzeyinde). Koşuda: haftalık girdiden üretilen bir Model Alt hedefi modelde boş hücreyse ve etiketi tutuyorsa Model Alt'a bağlar, bildirir. |
| `src/model_alt/haftalik_baglama.py` | Yıllık ara dosyaların koşu ayını haftanın RAW'larına etiketle bağlayan kuralları üretir ve koşu ayının tarifini yıllık Model Alt'tan öğrenir (her koşuda). Üretim Planı'nın haftalık iç formülleri ve gaz / elektrik fiyatı yapraklarının etiketleri bir önceki yılın tarifinden (`config/model_alt_tarif.json`) alınır. |

Kullanıcı kuralları ay belirteçlidir (`config/ara_kurallar.yaml`, `config/model_alt_tarif_ek.json`); tarifin öğrenildiği aya göre doldurulur. Karşılığı bulunamayan satır bağlanmaz, yıllık dosyadaki değer kalır ve bulgu olur.


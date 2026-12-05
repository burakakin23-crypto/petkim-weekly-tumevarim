# Petkim ana modeli – maliyet yapısı (modelden okundu)

> **Durum: gece taslağı (05.12.2026, Veri).** Buradaki her şey modelin formüllerinden okundu; ekip teyidi yok,
> kural değildir (Anayasa 1). Rakam yazılmaz. Kanıtın yeri: `docs/gece_tartismasi.md` (Tur 3–15).

## 1. Akış

```
Model Alt (girdi) ─► M-Op Inputs / M-Purchases / M-Traded G.Inputs (bağlantı hücreleri)
                         │
                         ▼
     M- OC (tesis blokları) ──► birim üretim maliyeti ──► M-CP kopya alanı ─┐
           ▲                                                                │ makro: kopya → yapıştır
           │ tüketilen kalemin birim maliyeti                               ▼
     M-Inv (stok blokları, ağırlıklı ortalama) ◄──────────── M-CP yapıştırma alanı
           │
           ▼
     M- OC satış maliyeti ──► M-PL (fabrika bazında gelir / satış maliyeti) ──► EBITDA
```

## 2. Tesis bloğu (M- OC, tesis başına aynı yapı)

- Üretim = üretim planı (girdi). Yan ürün üretimi = ana ürün üretimi × verim (girdi).
- Tüketim = birim tüketim katsayısı (girdi) × üretim. Bölümler: hammadde, yakıt, ambalaj, yardımcı kimyasal, utility.
- Tüketilen kalemin birim maliyeti sırayla aranır:
  1. yardımcı kimyasal fiyatı (M-Purchases),
  2. ambalaj fiyatı (M-Purchases),
  3. stok bloğunun "tüketim ve satış birim maliyeti" (M-Inv); bulunamazsa 0.
- Sabit giderler (amortisman, işçilik, işletme malzemesi …) M-Fix C Inputs'tan: tutar × çalışılan gün / toplam gün.
  Kalan pay (tutar × duruş günü / toplam gün) üretim maliyetine değil P&L'de "Maintenance Shutdown Expense"
  satırına gider (M-Idle T & Maintanance S). Amortisman bu sabitlerin içinde; EBITDA'da "Total Depreciation" ile geri eklenir.
- Yan ürün kredisi = yan ürün miktarı × yan ürün fiyatı (M-CP yapıştırma alanından); toplam maliyetten düşülür.
- Toplam üretim maliyeti = hammadde + yakıt + ambalaj + kimyasal + utility + sabit − yan ürün kredisi.
- Birim üretim maliyeti = toplam / ana ürün üretimi (üretim 0 → 0).

## 3. Stok bloğu (M-Inv, 113 blok, aynı yapı)

- Birim maliyet = (açılış değeri + üretim × birim üretim maliyeti + alım değeri) / (açılış + üretim + alım).
  Payda 0 → 0.
- Tüketim ve satış bu birim maliyetle değerlenir; kapanış sonraki ayın açılışıdır.
- Açılış yalnız forecast başlangıç ayında stok girdisinden (Inv Inputs) gelir.
- Utility bloklarında kapanış artıysa 0'a çekilir, eksiyse taşınır (bilinçli mi: açık soru adayı).

## 4. Alımlar (M-Purchases)

Satır başına kaynak:
- İhtiyaç: max(tüketim + satış − üretim [− açılış], 0).
- İşletme tüketimi toplamı.
- Model Alt bağlantısı.
- Önceki aydan devir.
- Elle yazılmış sayı: birkaç alım miktarı, bütün yardımcı kimyasal ve ambalaj fiyatları. Kaynakları açık soru.

## 5. Üretim maliyeti döngüsü (M-CP)

- Döngü doğrusal: x = A·x + b. LibreOffice ve Python'da kanıtlı.
- run3'te iki forecast ayı için A seyrek. Hesapçıdan türetilen A ile tek seferlik çözüm, kayıtlı modelle toleransın içinde aynı.
- Bağımlılık katmanları:
  - **Utility çekirdeği:** buhar (HP/MP/LP), XHS, HHS, elektrik, su türleri birbirine bağlı.
    - Buharlar XHS tesisinin birim maliyetinden oranla fiyatlanır.
    - Elektrik ve su ise buhara bağlıdır.
  - **Olefin:** etilen; utility'lere ve iç yan ürünlere bağlı.
  - **Polimerler** (LDPE, LDPE-T, HDPE, PP): etilene, utility'lere ve kendi proses gazlarına bağlı.
  - **Proses gazları** (AYPE / AYPE-T / PP P.GAS): etilen birim maliyetinden oranla fiyatlanır.
  - **Aromatikler ve PA:** utility'lere ve aromatik ara ürünlere bağlı.
  - Bazı kalemler önceki ayın birim maliyetine de bağlı. Sebep: stok açılışı, açılış değeri önceki ayın kapanışı.

## 5a. Elle doğrulama (gece, Veri)

- `src/model_kod/blok4.py`: tesis denklemleri + M-CP sınıfları + stok fiyatı, elle yineleme.
  run3'te iki forecast ayında bütün M-CP kalemleri modelle aynı.
- Üretimden satış maliyeti = satış miktarı × stok fiyatı (ürünün stok bloğu): M-PL'nin üretim satış maliyeti
  satırlarının hepsi elle hesapla aynı.
- Modelde bir yan ürün kredisinde döngü fiyatı "×0" ile devre dışı (benzen tesisi, Reformat; alım fiyatı
  kullanılıyor) ve iki Reformat stok bloğu var (tüketim fiyatı ilk eşleşen bloktan). İkisi de açık soru adayı.

## 5b. Ürün dışı P&L satırları (okundu, elle yazılmadı)

- Idle Time Costs: tesis başına duruş sırasındaki tüketim × fiyat (M-Idle T & Maintanance S).
- Maintenance Shutdown Expense: sabit giderin duruş günü payı (yukarıda).
- Petlim, WPP, Port: kendi sayfaları (M-Petlim, M-WPP & Port).
- Satış/pazarlama, genel yönetim, diğer gelir/gider, STAR özkaynak katkısı, ticari depo gideri, "Other"
  amortisman: M-TDP sayfasından. M-TDP bunları dış dosyalardan alır:
  - satış/pazarlama ve genel yönetim = genel gider bütçesi dosyasındaki yıllık tutar / 12;
  - diğer gelir/gider = ayrı bir dosyadaki yıllık tutar / 12;
  - STAR özkaynak katkısı = STAR'ın bütçe/forecast dosyasındaki bir hücre × formüle gömülü sabit pay oranı.
  Bu dosyalar haftalık pakette yok; değerleri modelin önbelleğinden gelir (Python yolunda `py_bagsiz_dis_baglanti`).
  Yani aylık EBITDA'nın bu satırları haftadan haftaya değişmez, ta ki model yeniden bağlanana kadar.
- Tesis amortismanı: M-Other Calc.
- Gerçekleşen aylarda bu satırlar M-Act Fin Inputs'tan okunur ("Actual" kolonları).

## 6. EBITDA'ya dokunmayanlar

- Finansman, kur farkı ve vergi döngüleri (cit, dip, fx) Aralık EBITDA'sının hesabında okunmuyor.
- Üç bağımsız kanıt var: LibreOffice bozma deneyi, durağan kapanış, Python okuma izi.
- Yalnız EBITDA altındaki satırları kapatıyorlar.

## 7. Girdi kapsamı

### 7a. Model Alt'ın kaynakları (gece, Veri Tur 29)

- Model Alt da türetilmiş bir kitaptır. Kaynakları:
  - 2026 bütçe modeli (sabit giderler, bazı fiyatlar, M-CP'den yan ürün fiyatları);
  - Üretim Planı (haftalık pakette);
  - Forecast dosyası, "Satış ve Ticari Bütçe" ve "Hammadde" sayfaları (pakette);
  - eski Model Alt, geçmiş satış dosyaları ve başka dosyalar.
- Aralık kolonu büyük ölçüde Kasım'ın aynısıdır.
- Tesis katsayılarının ve üretimin çoğu modelde Model Alt'a düz bağlantıdır (girdi). Birkaç katsayı modelde elle yazılmıştır (açık soru adayı).

### 7b. Mevcut kapsam

- Motor A'nın bağladığı girdi: Model Alt. Paketteki diğer dosyalar modele bağlı değil.
- Modelin bağlı olduğu ama pakette olmayan kitaplar önbellek değeriyle kalıyor:
  - genel gider bütçesi,
  - vergi,
  - ekonomik varsayımlar,
  - capex,
  - işletme sermayesi,
  - stok raporları,
  - kredi raporu,
  - eski finansal model.
- Bunların bulgu sınıfı (Warning / Blocker) kritik konu.
- Girdi sayfalarında birkaç hücrede Model Alt bağlantısı elle işlemle birlikte: + sayı, × oran, − hücre.

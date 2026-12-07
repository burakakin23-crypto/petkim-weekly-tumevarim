# Sabah listesi – modelsiz dönem için kaynak açıkları (gece otomasyonu 6–7 Aralık 2026)

Rakam içermez. Kalem başına tam liste (sayfa, satır etiketi, hücre, sınıf) repo dışında: `_staging/gece/sabah_listesi.csv`
(sohbette kullanıcıya verilir). Ölçüm: Aralık 0+31 v2 paketi, koşu ayı EBITDA'sının dayandığı değerler (EBITDA zinciri).
Her bölümün başında: **cevap gelirse ne kapanır.**

## Önce üç karar sorusu (kullanıcıya)

1. **Model Alt'ın statüsü.** Model Alt'ı ekibin onayladığı bir girdi ("teslim edilen değer") olarak mı kabul edelim, yoksa onun içini de
   kaynak dosyalarından mı doğrulayalım / kuralım?
   *Cevap gelirse:* modelin girdiye bağlı yapraklarının hepsi Model Alt'tan geliyor; Model Alt'ın içindeki elle yazılmış ve boş kaynak
   hücrelerinin kapanıp kapanmayacağı bu cevaba bağlı.
2. **Önceki ayın fiili stok kapanışı nereden gelecek?** (Petkim kuralı: kapanış yetiştiyse koşu ayından, yetişmediyse önceki aydan başla.)
   *Cevap gelirse:* stok girdisine bağlı bütün açılış yaprakları (Inv Inputs, Traded G.Inv Inputs) ve ticari blok tamamen kapanır.
3. **Aylık n+m modelinden bir örnek** (bu haftalığın dayandığı aylık model).
   *Cevap gelirse:* haftalık ↔ aylık karşılaştırmasıyla "aylık modelde aynı / farklı / yok" ayrımı yapılır; elle yazılmış değerlerin
   büyük kısmının kaynağı aylık model olabilir (henüz kanıtsız).

## 1. Aylık modelle eşleme bekleyenler
*Cevap gelirse (aylık model gelince):* aşağıdaki "elle parametreler" bölümünün hangi kalemlerinin aylık modelden okunabileceği kesinleşir.
- Bu gece eşleme yapılamadı: aylık model pakette yok. Bütün elle kalemler "bekliyor" işaretli.

## 2. Stok
*Cevap gelirse:* açılış stoğu yaprakları kapanır; ticari blok uçtan uca modelsiz olur.
- **Inv Inputs** (üretim stokları): pakette olmayan stok raporlarına bağlı satırlar (otuzdan fazla kalem).
- **Traded G.Inv Inputs** (ticari açılış): ticari blokta modelden okunan tek değer bu. Bu pakette açılışı sıfırdan farklı ticari ürün
  yok ve alış ile satışı farklı ürün yok (koşu ayında ve önceki ayda); CLAUDE.md'nin "ticari ürünler stoksuzdur" kuralı ile model aynı sonucu
  veriyor. **Ekipten teyit:** ticari ürünler stoksuz mu? Teyit edilirse ticari açılış okuması gereksizleşir.

## 3. Model Alt
*Cevap gelirse (karar sorusu 1 + ekip):* girdiye bağlı yaprakların güvenilirliği teyit edilir.
- **Çift etiket:** ticari sayfasında birkaç ürün iki ayrı blokta aynı adla geçiyor; bir kısmında iki satırın değerleri farklı. Okuyucu ve
  model aynı satırı kullanıyor; **diğer satır hiçbir yere akmıyor.** Ekip o satırı güncelleyip sonuca yansıdığını sanabilir. Hangi blok
  geçerli?
- **Paket dışı eski dosyalara bağlantı:** az sayıda Model Alt hücresi 2025 satış dosyasına ve bir yardımcı tesis maliyet raporuna bağlı.
  Güncel kaynakları nedir?
- **Güncellik:** Model Alt'ın paketteki dosyalara giden tek hücrelik bağlantılarının önbelleği hedef hücrelerle **aynı** (Model Alt bu
  paketle güncel). İşlemli bağlantılar (bağlantı + hesap) ayrıca kontrol edilmedi.

## 4. Elle parametreler (modelde elle yazılmış, hiçbir girdide karşılığı yok)
*Cevap gelirse:* ilgili P&L satırlarının (satış maliyeti, amortisman, sabit giderler) yaprakları kapanır.
Kimin hangi sıklıkla dolduracağı **liste görüldükten sonra** kararlaştırılacak (kullanıcı, 06.12.2026). Önerilen ekip yalnız öneridir.

| Sayfa | Ne var (örnek satırlar) | Kalem (yaklaşık) | Önerilen ekip |
|---|---|---|---|
| M-Op Inputs | yardımcı tesis tüketimleri (buhar, elektrik, su, hava, azot), kimyasal / katalizör tüketimleri, duruş günleri | kırk civarı | planlama / enerji |
| Master Data | ürün başına yan ürün / gaz katsayıları, birim dönüşümleri | kırk civarı | planlama |
| M-TDP | amortisman: fabrika bazında tutarlar, ortalama faydalı ömür, diğer düzeltmeler | yirmi beş civarı | bütçe / muhasebe |
| M-Traded G.Inputs | ticari girdide modelde elle yazılmış satırlar | on civarı | ticaret |
| Controls | model sabitleri (gün / saat / ay sayısı, başlangıç tarihleri) | birkaç | yapı sabiti (sorulacak) |

Ayrıca: **formül içine gömülü sabitler** (seksen civarı farklı desen; çarpan / bölen rolünde) – yöntem parametresi; ekip "salt matematik /
iş sabiti" ayrımını verecek. **Tek hücre olarak okunan boş hücreler** (yüzlerce): "boş mu, sıfır mı, eksik mi" – çoğu yapısal olabilir,
tek tek sorulmayacak; ilk koşu bulgularıyla daraltılacak.

## 5. Result düzeltmeleri
*Cevap gelirse:* Financial Results gelmeden result satırları kurulur (sözleşme: `config/result_sozlesme.yaml`).
- **Upside/Downside dosyası** ve **personel chargeback dosyası** pakette yok; result bugün bunların değerini Financial Results'ın
  önbelleğinden alıyor. Modelsiz dönemde her hafta gelmeli.
- **Financial Results içinde elle yazılmış birkaç terim** var: kaynakları nedir?
- **Aylık Financial Results gelir mi?** (result yapısı sözleşmesinin her ay doğrulanması için.)

## Paket dışı dosyalar (modelin kendisi bağlı)
- Sabit gider bütçesi (M-Fix C Inputs), stok raporları (Inv Inputs), amortisman / TDP kaynakları, WPP & Port kaynakları.

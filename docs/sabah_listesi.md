# Sabah listesi – modelsiz dönem için kaynak açıkları (gece otomasyonu 6–7 Aralık 2026)

Rakam içermez. Kalem başına tam liste (sayfa, satır etiketi, hücre, sınıf) repo dışında: `_staging/gece/sabah_listesi.csv`
(sohbette kullanıcıya verilir). Ölçüm: Aralık 0+31 v2 paketi, koşu ayı EBITDA'sının dayandığı değerler (EBITDA zinciri).
Her bölümde iki satır: **cevap ne sağlar** ve **sonra gereken iş** (kaynak cevabı tek başına bir yaprağı kapatmaz; kapatan şey
cevap + okuyucu + mutabakat + testtir – STAR Tur 7).

> **Kapsam uyarısı:** liste tek paketin, koşu ayı EBITDA'sının **alınan dallarından** çıkarıldı; alt sınırdır. Başka haftada başka dallar
> yeni kalem getirebilir (K-G12).

## Önce üç karar sorusu (kullanıcıya)

1. **Model Alt'ın statüsü.** Model Alt'ı ekibin onayladığı bir girdi ("teslim edilen değer") olarak mı kabul edelim, yoksa onun içini de
   kaynak dosyalarından mı doğrulayalım / kuralım?
   *Cevap ne sağlar:* karar; tek başına bir şey kapatmaz. *Sonra gereken:* "teslim değeri" denirse güncellik ve çift etiket kontrolleri her
   hafta zorunlu kalır; "içi de kapanacak" denirse Model Alt'ın her sayfası için ayrı envanter ve okuyucu.
2. **Önceki ayın fiili stok kapanışı nereden gelecek?** (Petkim kuralı: kapanış yetiştiyse koşu ayından, yetişmediyse önceki aydan başla.)
   *Cevap ne sağlar:* açılış stoğunun kaynağı. *Sonra gereken:* stok girdisi okuyucusu, açılış mutabakatı, iki aylık zincirin kendi kodla
   hesabı. Ticari blok için ayrıca çift etiket ve yıl sınırı açık; erişim kaydı koşuya bağlanmadı.
3. **Aylık n+m modelinden bir örnek** (bu haftalığın dayandığı aylık model).
   *Cevap ne sağlar:* haftalık ↔ aylık kıyas ("aylıkta aynı / farklı / yok"). *Sonra gereken:* eşleşen her kalem için etiketli okuyucu ve
   sözleşme kaydı. Elle değerlerin kaynağının aylık model olması henüz kanıtsız.

## 1. Aylık modelle eşleme bekleyenler
*Cevap ne sağlar:* hangi elle kalemlerin aylık modelde karşılığı olduğu. *Sonra gereken:* okuyucu + sözleşme kaydı + mutabakat.
- Bu gece eşleme yapılamadı: aylık model pakette yok. Bütün elle kalemler "bekliyor" işaretli.

## 2. Stok
*Cevap ne sağlar:* açılış stoğunun kaynağı ve ticari kural teyidi. *Sonra gereken:* stok okuyucusu, açılış mutabakatı, iki aylık zincir;
ticari blokta açılış okumasının kural teyidine göre kaldırılması + regresyon. Ticari blok bununla da kapanmaz: çift etiket (K-G15) ve yıl sınırı açık.
- **Inv Inputs** (üretim stokları): pakette olmayan stok raporlarına bağlı satırlar (otuzdan fazla kalem).
- **Traded G.Inv Inputs** (ticari açılış): ticari blokta modelden okunan tek değer bu. Bu pakette açılışı sıfırdan farklı ticari ürün
  yok ve alış ile satışı farklı ürün yok (koşu ayında ve önceki ayda); CLAUDE.md'nin "ticari ürünler stoksuzdur" kuralı ile model aynı sonucu
  veriyor (tek paket; genel kural kanıtı değil, Anayasa değişmez – K-G15). **Ekipten teyit:** ticari ürünler stoksuz mu?

## 3. Model Alt
*Cevap ne sağlar:* geçerli blok kimliği, akmayan satırların amacı, eski bağlantıların kaynakları. *Sonra gereken:* okuyucunun blok kimliğini
anahtara alması + test; işlemli bağlantılar için güncellik yöntemi.
- **Çift etiket:** ticari sayfasında birkaç ürün iki ayrı blokta aynı adla geçiyor; bir kısmında iki satırın değerleri farklı. Okuyucu ve
  model aynı satırı kullanıyor; **diğer satır hiçbir yere akmıyor.** Ekip o satırı güncelleyip sonuca yansıdığını sanabilir. Hangi blok
  geçerli?
- **Paket dışı eski dosyalara bağlantı:** az sayıda Model Alt hücresi 2025 satış dosyasına ve bir yardımcı tesis maliyet raporuna bağlı.
  Güncel kaynakları nedir?
- **Güncellik:** koşu ayı zincirindeki Model Alt hücrelerinden **yalnız tek hücrelik bağlantıların** önbelleği paketteki hedef hücrelerle
  aynı. İşlemli bağlantılar (bağlantı + hesap) ve iç formüller kontrol edilmedi. Ekip: işlemli bağlantıların güncelliği nasıl sağlanıyor?
- **Karma hücreler:** modelde iki hücre Model Alt'a bağlantı + elle işlem içeriyor; ayrı sınıf.

## 4. Paket dışı dosyalar (modelin kendisi bağlı)
*Cevap ne sağlar:* dosyaların kendisi ve rolleri. *Sonra gereken:* rol tanıma, okuyucu, mutabakat.
- **Sabit gider bütçesi (M-Fix C Inputs):** paket dışı yaprakların çoğunluğu; MS&D, G&A ve diğer gelir / gider satırları tümüyle buna ve
  birkaç elle değere dayanıyor.
- Stok raporları (Inv Inputs; bölüm 2), amortisman / TDP kaynakları, WPP & Port kaynakları.

## 5. Elle parametreler (modelde elle yazılmış; paketteki dosyalarda karşılığı henüz aranmadı)
*Cevap ne sağlar:* değerin kaynağı, sahibi, sıklığı. *Sonra gereken:* sözleşme / parametre girdisinin biçimi (kullanıcı kararı), okuyucu,
geçerlilik denetimi; formül içi sabitlerde iş sabiti olanların kendi kodumuzda kaynağıyla parametre olması.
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

## 6. Result düzeltmeleri
*Cevap ne sağlar:* düzeltme kaynak dosyaları. *Sonra gereken:* her kaynak için etiketli okuyucu, sözleşmeye kaynak satır etiketi, **kendi
result hesabımız** ve ekibin dosyasıyla kıyas (bugün yalnız yapı çıkarıldı; bağımsız result hesabı yok).
- **Upside/Downside dosyası** ve **personel chargeback dosyası** pakette yok; result bugün bunların değerini Financial Results'ın
  önbelleğinden alıyor. Modelsiz dönemde her hafta gelmeli.
- **Financial Results içinde elle yazılmış birkaç terim** var: kaynakları nedir?
- **Aylık Financial Results gelir mi?** (result yapısı sözleşmesinin her ay doğrulanması için.)

## 7. Süreç soruları (kullanıcıya)
- **Değişiklik bildirimi:** ekip modelin ya da sonuç dosyasının hesap yapısını değiştirdiğinde bize nasıl haber verecek (K-G1)?
- **Regresyon kayıtlarının saklama yeri:** geçiş haftalarının paketleri ve modelli / modelsiz çift koşu kayıtları (rakamlı) nerede saklanacak
  (K-G16)? Model gidince "kod değişikliği sonucu bozdu mu" sorusunun tek cevabı bunlar.
- **Geçmiş haftaların haftalık modelleri** varsa (yapı parmak izi kıyası için).
- **Geçiş kaç hafta sürecek, "hazır" kararı neye göre verilecek?** (Sayı ve ölçüt kullanıcıdan; STAR'ınki taşınmaz. STAR önerisi: süre değil
  ölçüt – belirli sayıda ardışık temiz hafta ve en az bir ay dönüşü.)
- **Haftalık model gittikten sonra dış kıyas ne olacak?** (aylık model, gerçekleşen, ikinci motor) – Motor B'nin önceliği buna bağlı.
- Ekibe: girdi dosyalarının yapısı değiştiğinde (yeni satır, yeni ürün, başlık) bildirim nasıl yapılacak? Etiketli okuyucu bulamadığını
  söyler, yanlış bulduğunu söyleyemez.

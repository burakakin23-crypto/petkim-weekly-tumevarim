# Karar Günlüğü

Alınan kararlar, tarih ve kısa gerekçeyle. Eski karar silinmez; değiştiğinde altına "yerine geçer: <tarih> <yeni karar>" yazılır.

## Kurulum (24.11.2026)

- **Repo ve iskelet:** `petkim-weekly-tumevarim` Petkim haftalık forecast'ının tümevarım koludur. Repo boştu; `CLAUDE.md`, `KARAR_GUNLUGU.md`, `ACIK_SORULAR.md` ve `inputs/` oluşturuldu. *Gerekçe:* kullanıcının oturum talimatı.
- **Çalışma şekli:** Soru-cevap; her seferinde en fazla 3–4 soru, mümkünse seçenekli; cevap alınmadan varsayımla devam edilmez. *Gerekçe:* kullanıcı talimatı.
- **Belirsiz konular:** "Petkim ekibine sorulacak" diye işaretlenir, `ACIK_SORULAR.md`'ye eklenir, ekiple birlikte cevaplanır. *Gerekçe:* kullanıcı talimatı.
- **Kayıt yerleri:** Kararlar bu dosyada; kalıcı kurallar (klasör yapısı, isimlendirme, birimler, dönem tanımları, input tanıtım şablonu) `CLAUDE.md`'de; input tanımları `inputs/<dosya_adı>.md`'de. *Gerekçe:* kullanıcı talimatı.
- **Input dosyası şablonu:** kaynak, sahibi, güncellenme sıklığı, sayfa/kolon yapısı, birimler, forecast'teki kullanımı, açık sorular. *Gerekçe:* kullanıcı talimatı.
- **Oturum sonu:** Değişiklikler commit + push; kullanıcıya iki üç cümlelik özet. *Gerekçe:* kullanıcı talimatı.
- **Şirket verisi repoya girmez:** `.gitignore` Excel/CSV/zip dosyalarını dışlar (STAR tümevarım reposundaki ile aynı, `.xlsb` eklendi). *Gerekçe:* STAR reposunun kuralı; Petkim modeli `.xlsb`.
  - *Not:* Bu madde kullanıcıya teyide sunuldu; cevap gelene kadar geçici.
  - yerine geçer: 24.11.2026 – kullanıcı "rakam yazılmaz" kuralını STAR'dan aldı; madde kesinleşti (bkz. "STAR yapısından alınanlar").

## Devir paketi (24.11.2026)

- Petkim devir paketi (20.11.2026, eski hesaptaki 11 Kasım çalışması) STAR'daki gibi kullanılır: ham hali repoya girmez. Eski kararlar (K-01…K-20) kullanıcıya tek tek teyit ettirilip bu günlüğe yazılır; eski bulgular ve açık sorular (S-01…S-19) ilgili input tanıtılırken açık soru olur. Eski `ortak-forecast-metodolojisi` skill'i ve CONFIRMED/LIKELY/UNKNOWN/ASSUMPTION etiketleri alınmaz. *Gerekçe:* kullanıcı kararı; STAR tümevarım kolunda aynı yol izlendi.

## Dönem ve ufuk (24.11.2026)

- Forecast dönemi ve ufku (yalnız çalışılan ay mı, yıl sonuna kadar mı) Petkim ekibine sorulacak; cevap gelene kadar `CLAUDE.md` "Dönem tanımları" boş kalır. *Gerekçe:* kullanıcı kararı; devirde de açık soruydu.

## Birimler (24.11.2026)

- `CLAUDE.md`'deki "Birimler" bölümü ölçü birimlerini (miktar, fiyat, tutar, para birimi) kapsar; üretim üniteleri bu başlıkta değildir. *Gerekçe:* kullanıcı cevabı.

## STAR yapısından alınanlar (24.11.2026)

STAR tümevarım reposundan (`star-weekly-tumevarim`) şunlar alındı; içerikleri Petkim'e göre yeniden yazılır, STAR'a özgü kural taşınmaz. *Gerekçe:* kullanıcı kararı.
- **Girdi kontrol listesi:** `GIRDI_LISTESI.md` (hangi input var, durumu).
- **Eşzamanlı çalışma:** tek dal `main`; her yazmadan önce `git pull --rebase`; küçük commit, hemen push; çakışmada satırlar birleştirilir, anlamca çelişki kullanıcıya sorulur.
- **Rakam yazılmaz:** input dosyalarına gerçek rakam ya da şirket verisi yazılmaz; yalnız yapı ve anlam.
- **`skills/` klasörü:** iş sırası ve bakış açısı skill'leri. Hangi skill'lerin açılacağı ayrıca sorulacak.

## Birimler, ürünler, girdi listesi, isimlendirme (24.11.2026)

- **Ölçü birimleri** Petkim ekibine sorulacak (`ACIK_SORULAR.md` #2); o zamana kadar her input'ta ayrıca teyit edilir. *Gerekçe:* kullanıcı kararı.
- **Ürün ve ürün grubu listesi** Petkim ekibine sorulacak (`ACIK_SORULAR.md` #3). *Gerekçe:* kullanıcı kararı; devirdeki gruplar onaysızdı.
- **Dönem/ufuk** açık sorusu `ACIK_SORULAR.md` #1 olarak kaydedildi.
- **Girdi listesi** devirdeki 14 input ile başlatıldı, hepsi "⏳ dosya bekleniyor". *Gerekçe:* kullanıcı kararı.
- **İsimlendirme:** `inputs/` tanım dosyası dönemsiz sabit ad taşır; gerçek ad kalıbı dosyanın içinde yazılır. *Gerekçe:* kullanıcı kararı; her hafta aynı tanım güncellenir, sürüm başına kopya oluşmaz.

## Amaç ve yön (24.11.2026)

- **Nihai hedef (STAR gibi):** Yalnız girdiler verilir, ana modelin çıktısı üretilir. Ana model ve Financial Results yalnız öğrenmek ve karşılaştırmak için kullanılır. *Gerekçe:* kullanıcı kararı. Devirdeki K-02 ("Excel ana model kalır, zincir otomatikleştirilir") bu kolda geçerli değildir.
  - *Not:* İlk talimatın md. 23'üyle (uzun vadeli vizyon: Planned → Model Alt → ana model otomatik güncellenir) ilişkisi kullanıcıya soruldu.
  - yerine geçer: 24.11.2026 – "STAR gibi" hedef geçerlidir; md. 23'ün vizyonu (Excel zincirinin otomatik güncellenmesi) bu kolda geçmez. *Gerekçe:* kullanıcı kararı.
- **İki kol:** Petkim'in tümden gelim kolu (ana modeli tanıtıp modelden sonuca giden ayrı repo) vardır. Repo adı ve birleşme uyumu kullanıcıya soruldu. *Gerekçe:* kullanıcı cevabı.
  - yerine geçer: 24.11.2026 – tümden gelim kolu "Petkim Weekly Forecast Automation - Engine" adıyla yürüyor (kullanıcının verdiği ad). GitHub repo adı ve birleşme uyumu (başlıklar, tarih biçimi) henüz cevaplanmadı.
  - yerine geçer: 24.11.2026 – tümden gelim kolunun GitHub reposu `petkim-weekly` (kullanıcı "petkim weekly" yazdı; tireli yazım teyit edilmedi). Başlıklar ve tarih biçimi (GG.AA.YYYY) birleşme için o kolla uyumlu tutulur. *Gerekçe:* kullanıcı cevabı ("olabilir").
  - yerine geçer: 04.12.2026 – Petkim tek projede ve tek repoda (bu repo) yürür; ayrı tümden gelim kolu yürütülmez, `petkim-weekly` reposu kaldırılacak. Bkz. "Tek proje, iki şerit (04.12.2026)". *Gerekçe:* kullanıcı kararı.

## İlk talimat (md. 1–32) (24.11.2026)

- İlk talimatın metni (devir paketinde `A_Ilk_Talimat_Bolum1_md1-24.txt`, `B_Ilk_Talimat_Bolum2_md25-32.txt`) repoya girmez. Maddeler kullanıcıya tek tek teyit ettirilir; kalıcı kural `CLAUDE.md`'ye, karar bu günlüğe yazılır. Sade yapı korunur: md. 26'daki ayrı kayıtlar (Business Rule Register, Change/Exception/Assumption Log, Data Dictionary) açılmaz. *Gerekçe:* kullanıcı kararı.
- Ayıklama henüz başlamadı; hiçbir madde şu an kural sayılmaz.
- Ayıklama toplu turda yapılmaz; önce toplantıda input'lar tanıtılır (24.11.2026). *Gerekçe:* kullanıcı kararı.
- **Skill'ler:** İlk skill (`petkim-girdi-tanitma`) ilk input tanıtıldıktan sonra, yaşanan adımlar kullanıcıya onaylatılarak yazılır. *Gerekçe:* kullanıcı kararı.

## Tanıtım turu (24.11.2026)

- **Dönem:** Toplantıda tanıtılan dosyalar Kasım 2026 Planned dönemindendir; farklı dönemden gelen dosya yazılmadan önce kullanıcıya bildirilir. *Gerekçe:* kullanıcı kararı.
- **Önce göster, sonra yaz:** Tanım dosyasına yazılacak içerik önce sohbette gösterilir; kullanıcı onayından sonra repoya girer. *Gerekçe:* kullanıcı kararı.
- **Devirden kalan açık sorular (S-01…S-19):** İlgili dosya tanıtılırken, o dosyayı ilgilendirenler ekibe sorulmak üzere öne getirilir. *Gerekçe:* kullanıcı kararı.
- **RAW ve Planned çiftleri:** Kullanıcı tercih belirtmedi. Claude'un seçimi: iki ayrı tanım dosyası (`<ad>_RAW.md`, `<ad>_Planned.md`); RAW → Planned dönüşümü Planned tarafında yazılır. *Gerekçe:* "input başına tek dosya" kuralı ve girdi listesindeki satırlarla birebir eşleşme. Kullanıcı isterse değişir.
- **Tur 1 soru paneli:** Eski çalışmada incelenen yedi dosyadan (Forecast RAW/Planned, Hammadde RAW/Planned, Model Alt, ana model, Financial Results) kalan açık sorular ve üç genel soru panelde toplandı (31 soru): https://claude.ai/artifact/Gn4D82qQUQnFFTSTF8YtwU. Cevaplar panelden okunur; onaylanan kayda, cevapsız kalan `ACIK_SORULAR.md`'ye gider. *Gerekçe:* kullanıcı talebi; toplantıda ekiple cevaplanacak.
- **Tur 1 cevapları alındı (24.11.2026):** 31 sorunun 27'si toplantıda cevaplandı; 4'ü "sonra cevaplanacak" (G1-21'in grubu, I457 UV ve S 00356 YY, Büten birimi, Toluen+Reformat), 1'inin cevabı eksik (Planned'da olup RAW'da olmayan ürünler). Panel ikinci tura güncellendi (aynı adres): açık kalan 5 soru, cevaplardan doğan 7 yeni soru ve Claude'un cevaplardan anladığının 15 maddelik teyidi. Cevaplardan çıkan kararlar teyit turundan sonra bu günlüğe ve `CLAUDE.md`'ye işlenir. *Gerekçe:* varsayımla devam edilmez; notla verilen cevapların yorumu teyit edilmeden kural olmaz.

## Tur 1 panel cevapları (24.11.2026)

Toplantıda Petkim ekibiyle panelde verilen cevaplar. *Gerekçe (hepsi için):* panel cevabı; parantez içindeki kod panel sorusudur. Kişi adları buraya yazılmadı; yalnız ekip adı tutulur.

**Kapsam ve dönem**
- Kapsam yalnız verilen forecast ayıdır (örnekte Kasım). Forecast ayı dışındaki aylarla ilgilenilmez; tek istisna stoktur. (M1)
- Yılın kalan aylarını içeren aylık n+m verisinden (ör. 10+2) yalnız ilgili ay kullanılır. (F2)
- "Planned" bir dosya türü değil, periyoda verilen addır; ada anlam yüklenmez. Haftalığın ilk çalışması 0+30/31'dir; Planned aylık çalışmayı baz alır. (G1)
- Çıktı yalnız son versiyondan üretilir. v2, CFO yorumlarından sonra yapılan güncellemedir ve her hafta oluşmaz; ilk versiyon klasörü karşılaştırma için bilerek tutulur. (G5)
- Haftalık çalışmada yalnız P&L forecast'i çıkarılır. Forecast ayını etkilemeyen geçmiş ayın P&L'sinin boş olması sorun değildir. (A3)

**Stok**
- Her çalışma stokludur. Önceki ayın kapanış stoğu yetiştiyse forecast çalışılan aydan başlar; yetişmediyse bir önceki aydan başlatılır ve aradaki aya forecast verisi girilerek o ayın kapanış stoğu tahmin edilir. (G2)
- Ticari ürünler stoksuz çalışılır: alış miktarı her zaman satış miktarına eşittir; aksi olursa ekip bildirir. (F10)

**Birimler ve ürünler**
- Temel birimler: miktar ton, fiyat USD/ton, Results tutarı USD mn. (G3)
- Üretimden satış ürünleri (Financial Results'taki adlarıyla): Etilen, Aromatik Yağ, Py-Gas, PS Propilen (PSP), KS Propilen (KSP), C4, Benzen, C5 Karışımı, Toluen, Ortoksilen, Ağır Arom, Paraksilen, Naphtha-Aromatic, ACN, Reformate, MEG, AYPE, AYPE-T, YYPE, PP, PTA, PA, Kostik, PVC. Ticari ürünler sabit liste değildir; Forecast verisinin ticari ürün bölümünde ne varsa odur. (G4)

**Girdiler**
- Forecast RAW DATA haftalık gelir; ticaret ekibi hazırlar. (F1) Haftalık dosyanın yapısı aylıkla aynıdır, küçük değişiklikler olabilir; yapı dosya geldikçe öğrenilir, soru varsa sorulur. (F2)
- Hammadde Planı RAW DATA haftalık gelir; planlama ekibi hazırlar. (H1)
- İthal nafta fiyatı sabit bir kuralla üretilmez; her çalışmada girdi olarak verilir (beklenen kaynak planlama ekibi, bazen Daily Prices'a göre güncellenir). Farklı versiyon çalışılırsa ekip bildirir. (H2)
- STAR nafta miktarının esas kaynağı STAR Financial Model'dir. (H3)
- "STAR nafta fiyatı = ithal nafta fiyatı + sabit prim" kuralı geçerli değildir. (H4) Fiyatın nasıl belirlendiği açık (`ACIK_SORULAR.md`).
- PS Propilen alış fiyatı PGP fiyatına eşit alınır. PGP adı sonra güncellenecek. (H6)
- PETKİM&STAR Gas Power Prices: Model Alt Çalışması bu dosyadan beslenir; doğalgaz ve elektrik fiyat tahminlerini içerir. Bazen güncellenmez ve önceki haftanın verisi gönderilir; bu sorun sayılmaz. (kullanıcı, 24.11.2026 sohbet)
- STAR payı STAR Results dosyasından %12 oranıyla alınır. (R3)

**Ürün eşleme**
- RAW'daki bütün ürünlerin sonuca akması beklenir. Yeni ürün doğru stok ve maliyet yapısıyla ilişkilendirilir; modeldeki bağlantı sistemi anlaşılarak sonuca yansıtılır. (F7) Planned'da olup RAW'da olmayan ürünler için de aynı cevap bilerek verildi: belirleyici olan RAW'dır. (F8; kullanıcı teyidi 24.11.2026)
- RAW'daki AG 251 ile Planned'daki FH360 PP farklı ürünlerdir. (F6)
- Tamlık kontrolünü (RAW'daki her ürün Planned'da var mı) Claude yapar. Planned'daki kontrol kolonları bu amaçladır ve şu an bozuktur. (F9)

**Model hataları ve elle değerler**
- Modelde hata ya da mantıksızlık görülürse Claude kendisi düzeltmez, ekibi uyarır. (F7)
- Hata olarak teyit edilenler: HDPE grubundaki "EC 281 MB" etiketli satırın METHANOL satırını okuması (F4); ticari ürünlerdeki satır kayması ve çift sayım, "isimler düzeltilmeli" (M2).
- Elle düzeltme normalde beklenmez; gerekirse ekip bildirir. (A1) Results'taki elle düzeltmelerin hepsi ekipçe açıklanacak; Claude'dan çözmesi beklenmez ama gördüğünü mutlaka bildirir. Upside/Downside dosyası ayrıca tanıtılacak. (R1) "CHECK with MODEL" farkı bu elle müdahalelerden gelir. (R2)
- Forecast ayında hata yoksa model kontrolündeki diğer aylara ait hatalar görmezden gelinebilir. (A2)
- Model Alt'taki 2025 dosyalarına giden eski bağlantılar bilerek durur; bütçeden kalan sabit yapıdır. (M4)

**Açık kalanlar** `ACIK_SORULAR.md`'ye taşındı: G1-21'in grubu (F3), I457 UV ve S 00356 YY (F5), Büten birimi (H5), Toluen + Reformat (M3).

## Dosyaların yeniden okunması ve tur 3 paneli (24.11.2026)

- **Toplantı notu:** Kullanıcının ilettiği toplantı notu talimat sayılmaz; yalnız okunur. Nottan çıkan gözlemler panelde sorulur, cevaba göre kayda girer. *Gerekçe:* kullanıcı talimatı.
- **Okunan dosyalar:** Kasım 2026 Planned (v2) klasöründen on dosya: Forecast RAW ve Planned, Hammadde Planı RAW ve Planned, Üretim Planı RAW ve Planned, Gas Power Prices, Model Alt Çalışması, ana model, Financial Results. Üretim Planı ve Gas Power Prices ilk kez okundu. `GIRDI_LISTESI.md` durumları güncellendi.
- **Tur 3 paneli (aynı adres):** 16 soru sonraki toplantıda Petkim ekibine, 6 soru toplantı notundan çıkan gözlem olarak kullanıcıya. Sorular `ACIK_SORULAR.md` #4–#26'da; dosyadaki gözlemle tam metin panelde.
- **Tanım dosyaları henüz yazılmadı:** "önce göster, sonra yaz" kuralı gereği taslaklar sırayla sohbette gösterilecek.

## Nihai çıktı: yönetim sunumu (26.11.2026)

- **Nihai hedef sunumdur.** Proje sonunda girdiler tanıtıldığında Petkim için haftalık RPBU Management Meeting sunumunun Petkim slaytları üretilebilmelidir. Yönetimin bildiği ve anladığı format budur; dashboard da mutlaka bu verileri göstermelidir. *Gerekçe:* kullanıcı kararı. İncelenen dosyalar: `PETKIM_STAR_Weekly_Forecast_Update_Presentation_<Ay>_Planned.xlsm` (sunum besleme dosyası) ve `Management meeting template_<GG.AA.YYYY>.pptx`. Dosyalar repoya girmez.
- **Kapsam yalnız Petkim.** Hedef slaytlar (besleme dosyasındaki sayfa adıyla):
  - **S07 Petkim EBITDA (mUSD):** P&L tablosu — Production Revenue, Raw Material, Utility, Production Base Profit, Operating Cost (Personnel / Non-personnel), Production EBITDA, Trade Revenue, Trade Cost, Trade GP, Trade Operating Cost (Personnel / Non-personnel), Trade EBITDA, STAR Net income contribution, Total EBITDA, Total EBITDA (year-end forecast). Üç KPI kartı: toplam EBITDA, Production EBITDA (+Trade EBITDA), STAR katkısı (Petkim EBITDA içindeki payı).
  - **S08 Hammadde (ton, USD/t):** tüketim ve satın alma tabloları (Naphtha Light, Naphtha Heavy, Imported Ethylene, Reformate, Total & Weighted Average; miktar ve birim maliyet); Etilen tablosu (ithal fiyat, üretim maliyeti, ağırlıklı ortalama, Ethylene Charging ton/saat). İki KPI kartı: ağırlıklı tüketim maliyeti, etilen üretim maliyeti.
  - **S09 Üretim ürünleri satışı (ton, USD/t):** gruplar Polymers (LDPE, LDPE-T, HDPE, PP), Aromatics (Benzene, C5 Mixture, Toluene, Reformate, Paraxylene, Naphtha–Aromatic), Plastics (PA, PVC), Ethylene (Ethylene, Aromatic Oil, C4, PSP), Other (ACN); grup toplamları ve Grand Total. Kolonlar: satış hacmi, birim satış fiyatı, nafta üstü marj (her biri LF / Budget / Change).
  - **S10 Ticari ürünler (ton, kUSD):** ürün bazında satış hacmi ve brüt kâr (LF / Budget / Change), Total. İki KPI kartı: ticari brüt kâr, ticari hacim.
  - **S02 R&P BU EBITDA'daki Petkim satırları:** ay ve yıl sonu "Petkim (incl. STAR contribution)" ile "STAR contribution (12% share)". Diğer şirket satırları (STAR, Petrol Ticaret, STAD, AR-GE) ve makro tablo bu kolun kapsamı dışında.
- **Format kuralları (sunumdan okunan):** Kolon düzeni "<Ay YYYY> Latest Forecast | <Ay YYYY> Budget | Change | Change %"; P&L'de ayrıca "2025 Actual Average". Change % için kural: bütçe 0 ise "n.m.", oran mutlak değerce 10'u aşarsa "n.m.". Rakam biçimi Türkçe (binlik nokta, ondalık virgül), negatif parantez içinde. Slayt başlığı "Petkim EBITDA Performance – <Ay> Forecast (<birim>)". Kart birimleri sunumda sabittir. Besleme dosyasında tanımlı adlar sunumdaki şekil adlarıyla aynıdır (S07_T1, S07_KV1 …); makro (`SunumaAktar`) yalnız metni ve yazı rengini taşır.
- **Mevcut zincir (gözlem, karar değil):** Petkim slaytları `Petkim Waterfall Forecast Vs Budget_<yıl>_<n m> <Ay> Planned.xlsx` dosyasından (sayfalar: PETKIM PL Details, Raw Materials, Etilen Charge, Production Sales, Trade Goods) okunuyor; bütçe kolonu bu dosyanın içinde. S02'deki Petkim bütçesi `2026 Budget_Financial Results_65USD Brent` dosyasından, yıl sonu STAR katkısı aylık 9+3 Financial Results ile Planned v2 Financial Results'tan okunuyor. Gözlemler `ACIK_SORULAR.md` #27–#31'de.
- **Sunumun diğer slaytları** (STAR slaytları, STAR entegrasyonu, stok seviyeleri, yaptırımlar, proje/hedge, ek bütçe talebi, nakit akışları) haftalık forecast çıktısı sayılmadı; stok slaytlarının kapsamı açık soru (#30).  - yerine geçer: 26.11.2026 – Bu bölümdeki kapsam (Slayt 2'deki Petkim satırları, diğer slaytların kapsam dışı sayılması), Waterfall dosyasının sınıfı, format kuralları (kolon düzeni, "n.m." kuralı, rakam biçimi) ve "mevcut zincir" Claude'un sunumdan okuduğu yorumlardır; kullanıcıya sorulmadan yazıldı. Kullanıcı teyidine kadar karar sayılmaz (`ACIK_SORULAR.md` #32–#35). Kesin olan yalnız: nihai hedef Petkim yönetim sunumudur, yönetimin anladığı format budur, dashboard bu verileri göstermelidir.

## Nihai çıktının kapsamı (26.11.2026)

- **Çıktıyı Claude üretir:** Girdiler (input'lar) verilir; Claude bunlardan modeli, ara çıktıları ve sunumu üretir. Sunum besleme Excel'i bundan sonra gönderilmez; sunumu Claude üretir. *Gerekçe:* kullanıcı kararı.
- **Claude kendisi karar vermez:** Rakamlar ya da konular hakkında Claude kendisi karar vermez; cevapsız soru açık soru olarak kalır (`CLAUDE.md` İlke 1). *Gerekçe:* kullanıcı talimatı.
- **Anayasa:** Kullanıcı bu kuralları "anayasa olarak al" dedi; `CLAUDE.md` başına "Anayasa" bölümü olarak yazıldı, diğer kuralların üstündedir. "Sorun varsa tekrar sor" da bu bölüme girdi. *Gerekçe:* kullanıcı talimatı.
## Açık sorular #33–#35 ve #32'nin ilk cevabı (26.11.2026)

- **Waterfall dosyası ara çıktıdır (#33):** `Petkim Waterfall Forecast Vs Budget` dosyasının karşılığını Claude girdilerden üretir; sunum bundan beslenir. Girdi olarak tanıtılmaz. *Gerekçe:* kullanıcı cevabı.
- **Dashboard (#34):** Bu kolda yeni bir dashboard yapılacak; sunumdaki verileri gösterecek. *Gerekçe:* kullanıcı cevabı.
- **Sunum formatı (#35):** Üretilecek sunumda mevcut sunumun formatı aynen kullanılır: kolon düzeni (LF / Budget / Change / Change %), bütçe 0 ya da oran çok büyükse "n.m.", Türkçe rakam biçimi ve negatif parantez, KPI kartları. *Gerekçe:* kullanıcı cevabı.
- **Haftalık / yıllık (#32, ilk cevap):** "Haftalığı üretiyoruz ancak yıllıkta monthly'den beslen." Ay değerlerini Claude haftalık girdilerden üretir; yıl sonu değerleri aylık (monthly) forecast'tan beslenir. Hangi aylık dosyadan ve nasıl (yalnız aylık mı, haftalık ay ile birleştirilerek mi) beslendiği teyit edilecek; o zamana kadar #32 açık. *Gerekçe:* kullanıcı cevabı.- **Stok slaytları (#30):** Sunumdaki iki stok slaytı (ticari ürün stok seviyeleri ve satış karşılama; Petkim'in ürettiği ürünlerin stok seviyeleri, önceki ay kapanışı) üretilecek çıktıya dahildir. Kaynağı ve haftalıkta nasıl ele alınacağı `ACIK_SORULAR.md` #10'da açık. *Gerekçe:* kullanıcı cevabı.
- **Yıl sonu değerleri (#32, ikinci cevap):** Kullanıcı nasıl oluşacağından emin değil: "İnputlardan ulaşamıyorsan konuşalım, senin çözümlemen lazım." Claude girdilerden yıl sonu değerine ulaşılıp ulaşılamadığını çözümleyip sonucu kullanıcıya getirir; karar ondan sonra verilir. #32 açık kalır. *Gerekçe:* kullanıcı cevabı.

## Tur 3 panel cevapları – Petkim ekibi (30.11.2026)

Petkim ekibinin tur 3 paneline verdiği cevaplar; kullanıcı sohbete yapıştırdı (ortak kayda yazılmamıştı). *Gerekçe (hepsi için):* panel cevabı; parantez içindeki kod panel sorusudur.

**Dönem**
- Bir ay içindeki periyot sırası: 1) 0+30/31, 2) Planned, 3) sonraki haftalar "bir önceki cuma + ayı tamamlayan gün sayısı" olarak adlandırılır. Verilen örnek (Aralık 2026): 0+31, Planned, 11+20, 18+13. (E14)
- Kasım 2026 Planned'da Ekim kapanış stoğu yetişmişti; forecast Kasım'dan başladı. (E15)

**Ürünler**
- İngilizce ve Türkçe grup adları: LDPE = AYPE, LDPE-T = AYPE-T, HDPE = YYPE. (E16)
- G1-21, AYPE grubuna aittir. (E1) Forecast Planned'da YYPE grubunda toplanması bu cevaba göre model hatasıdır; düzeltilmez, bildirilir.
- I457 UV ve S 00356 YY, YYPE üretim satışına dahildir. (E2) Planned'da grup hesabının dışında kalmaları bu cevaba göre model eksiğidir.
- Model Alt'a bağlı olmayan ürünlerden hacim gelirse Claude uyarır; hangi yapıya bağlanacağını ekip o zaman söyler. (E3)
- Ticari ürünlerde yanlış olan yalnız blok adlarıdır; veri doğru yere gidiyor. (E4) Aynı ürünün birden fazla blokta geçmesi (çift sayım) bu cevapla kapanmadı; açık soru olarak duruyor.

**Hammadde**
- Büten miktarı KG, fiyatı USD/KG'dır; fiyat elle güncellenir. (E6) Ton kuralının istisnasıdır; Hammadde Planı kartına yazılacak.
- STAR nafta fiyatı STAR Financial Model'den okunmalıdır; Kasım'daki "ithal fiyat + prim" formülü geçicidir. (E7)
- Hammadde fiyatlarının (VCM, etilen, amonyak, PGP, CGP) kaynağı Forecast RAW dosyasının "Hammadde" sayfasıdır. (E11)

**Üretim Planı**
- Planned'daki AYPE satır kayması hatadır, düzeltilmeli. (E8)
- Ağır nafta günlük tüketimini (FRN t/gün) planlama ekibi ayrıca verir. (E9)
- Üretim Planı RAW DATA haftalık gelir. (E10) Kimin hazırladığı yazılmadı.

**Gas Power Prices**
- Dosyayı enerji / strateji ekibi hazırlar. (E12)
- Doğalgaz ve elektrik miktarı haftalıkta güncellenmez; bütçeden sabit kalır. (E13)

**Cevapsız kalanlar:** Reformat ihracatının Toluen'e eklenmesi (E5) ve kullanıcıya sorulan altı soru (K1–K6).

## Tur 4 paneli (30.11.2026)

- Panel aynı adreste güncellendi: cevaplanan sorular kaldırıldı; yalnız açık kalanlar ve yeni sorular duruyor (23 soru: 6 açık kalan, 7 yeni, 4 sunum ve Waterfall, 6 kullanıcıya). *Gerekçe:* kullanıcı talebi.
- 30 Kasım cevapları dosyalarla karşılaştırıldı; yedi yeni soru çıktı (`ACIK_SORULAR.md` #38–#44). Önceki bölümde "bu cevaba göre model hatası" diye yazılan iki çıkarım (G1-21'in YYPE'de toplanması, I457 UV ve S 00356 YY'nin grup dışında kalması) Claude'un yorumudur; teyit için panelde soruldu (#38, #39) ve cevap gelene kadar kural sayılmaz. *Gerekçe:* Anayasa 1 ve 2.
- Ekibin 30 Kasım cevapları panelin ortak kaydına yazılmamıştı; nedeni bilinmiyor. Panelde, kayıt çalışmazsa cevapların kopyalanıp iletilmesi notu var.

## Tur 4 panel cevapları (30.11.2026)

Panelin 23 sorusunun hepsi cevaplandı; cevaplar bu kez panelin ortak kaydından okundu, kullanıcı ayrıca sohbete yapıştırdı. *Gerekçe (hepsi için):* panel cevabı; parantez içinde panel kodu ve açık soru numarası.

**Çalışma kuralları (kullanıcı)**
- Modelde hata görüldüğünde, teyit edilmiş hata dahil, **her hatada önce sorulur.** (K1, #21)
- Güncel girdi gelmediğinde önceki versiyonla devam etme kuralı **yalnız Gas Power Prices için** geçerlidir. (K2, #22)
- Girdi tanım şablonuna dönem ve versiyon alanları eklenir. (K3, #23)
- STAR'ın net income'ının %12'si Petkim'e equity pick-up etkisi olarak gelir. (K4, #24)
- Repoya yalnız ekip adı yazılır; kişi adı yazılmaz. (K6, #26)

**Dönem**
- Planned, ayın ilk cumasına denk gelen haftanın (örnekte 4+27) yerine geçer. Ayın son cumasına denk gelen periyot (örnekte 25+6) çalışılmaz; onun yerine gelecek ayın 0+30/31'i çalışılır. Neden: her haftalık forecast sonraki haftanın salı günü sunulur; o salı gelecek aya düşüyorsa o ayın forecast'i çalışılır. (Y5, #42)
- a+p adlı periyotta girdiler ayın tamamını içerir: ilk günler gerçekleşen, kalan günler forecast. Ne kadarının gerçekleşen olduğu Claude için önemli olmamalı. (Y6, #43)
- Yıl toplamı aylık forecast verisinden alınır; yalnız çalışılan ay haftalıkla güncellenir. Yıl sonu STAR katkısında iki dosyanın birlikte kullanılması kuraldır. (S3, #29) Bu cevap #32'yi de ilgilendiriyor; #32 kullanıcıya ait olduğu için kapatılmadı.

**Stok ve bütçe**
- Stok: aylık çalışmadaki stok kullanılır; haftalık oradan devam eder. (P6, #10)
- Bütçeden sabit kalan değerler için bütçe modeli gönderilecek. (Y7, #44)

**Ürünler**
- G1-21'in Forecast Planned'da YYPE grubunda toplanması hatadır; AYPE'de sayılmalı. (Y1, #38)
- I457 UV: üretimden satış kolonu YYPE'ye, ticari satış kolonu ticariye gider. (Y2, #39)
- Reformat ihracatının Toluen olarak verilmesi doğru değildir; Reformat için yeni satır açılabilir. Yeni satır açmak karmaşık olduğu için mutlaka test edilir; sorun ya da soru çıkarsa panelden sorulur. (P1, #7)
- Ticari bloklar: "RAW datada adı neyse bloğun adı da o olsun." (P2, #12) Çift sayım sorusuna doğrudan cevap değil; teyit bekliyor.
- Sunumdaki ticari ürün listesi Forecast RAW'ın ticari bölümüyle eşleşir: RAW'da ne varsa o. (S4, #31)

**Hammadde ve Üretim Planı**
- Kasım Planned için STAR nafta fiyatında formül (ithal fiyat + prim) geçerlidir; sonraki aylarda STAR Financial Model kullanılır. (Y3, #40) STAR Financial Model dosyası gönderilecek. (Y4, #41)
- Büten birim fiyatını ticaret / satınalma verir. (P5, #37)
- Üretim Planı RAW DATA'yı planlama ekibi hazırlar. (P3, #15)
- Ağır nafta günlük tüketimi Üretim Planı RAW dosyasının içinde gelir. (P4, #36) Dosyada bu değer iki yerde ve farklı görünüyor; hangisinin geçerli olduğu soruldu (#45).

**Sunum**
- Waterfall dosyasını bütçe ekibi hazırlar; kaynakları Financial Results, Financial Model, hammadde alım planı, üretim planı ve Upside/Downside. (S1, #27) Bütçe kolonunun kaynağı yazılmadı.
- Sunumda Etilen satırının sıfırlanması bilerektir: bazı dönemlerde duruma özel, çok küçük hacimli ve çok yüksek fiyatlı satış olur; kafa karıştırdığı için sunuma verilmez. Böyle bir durumda ekip bilgi verir; Claude kendisi sıfırlamaz, dikkatini çekerse not olarak yazar. (S2, #28)

## Ticari bloklar ve yıl sonu değerleri (30.11.2026)

- **Ticari bloklar (#12):** Her RAW ürünü kendi adıyla tek blokta yer alır; fazla bloklar kalkar. *Gerekçe:* kullanıcı teyidi ("RAW'da adı neyse bloğun adı da o olsun" cevabının yorumu onaylandı).
- **Yıl sonu değerleri (#32):** Kapatıldı. Yıl toplamı aylık forecast verisinden alınır; yalnız çalışılan ay haftalıkla güncellenir. *Gerekçe:* ekibin panel cevabı (S3); kullanıcı sorunun kapatılmasını istedi.

## Girdi listesinin bağlantılarla genişletilmesi (30.11.2026)

- Kullanıcı ana modeli ve Financial Results'ı yeniden gönderdi; 24.11.2026'da gelen dosyalarla birebir aynı.
- Ana modelin, Financial Results'ın, Model Alt'ın ve Planned dosyalarının dış bağlantıları çıkarıldı; `GIRDI_LISTESI.md`'ye #18–#26 eklendi, hepsi "kapsam kararı bekleniyor". Hangisinin haftalık girdi olduğuna Claude karar vermez. *Gerekçe:* kullanıcı eksik girdilerin listesini istedi; Anayasa 1.

## Stok raporları geldi (04.12.2026)

- Kullanıcı üç IFRS stok envanter raporunu (hammadde, mamul, yarımamul) gönderdi; dönemleri Eylül 2026. Ekip stok konusunu tanıtacak, kullanıcı toplantı notunu iletecek. Dosyaların yapısı okundu; kart ve kural yazılmadı. *Gerekçe:* kullanıcı talebi.
- Dönem notu: tanıtım turunun dönemi Kasım 2026 Planned'dı ve ana model Ekim 2026 stok raporlarına bağlı; gelen raporlar Eylül 2026. Fark kullanıcıya bildirildi.

## Stok tanıtımı (04.12.2026)

Kullanıcının sohbette verdiği cevaplar ve talimatlar. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Stok girdisi (#46):** Üç IFRS stok envanter raporudur (hammadde, mamul, yarımamul). Raporları raporlama ekibi hazırlar; kapanışla birlikte gelir. Kapanış takvimi değişebilir; normal planda ayın ikinci haftasının başında hazır olur.
- **Kur:** Veriler dönem sonu USD'ye çevrilmiş olarak gelir; Claude ayrıca kur çevrimi yapmaz.
- **Dahil ve hariç kalemler:** Rapordaki hangi malzemelerin forecast'e girdiği ana modelin Inv Inputs sayfasından anlaşılır.
- **Eşleme:** Her dönem bağlantılar güncellenir; raporda satır sırasının aynı kalması beklenir, yeni ürünlerin en alta eklenmesi beklenir. Claude sistemi anlar ve ilerletir; hata görürse uyarır.
- **Fiyat sistemi:** Çok ürünlü gruplarda (ör. AYPE-T) ürünler toplanır; toplam tutardan ortalama fiyat çıkarılır.
- **Öneri ve soru:** Claude önerisini yapar, ama sonra mutlaka sorar. Sorular panelde öneri ve yorum biçiminde çıkarılır; sonraki toplantıda panelden ilerlenir.
- **Ürün adı kontrolü:** Ürün grupları için verilen verilerdeki adlar ile raporlamanın verdiği ürün adları karşılaştırılır; hata görülürse sorulur.

Yapılanlar:
- Üç rapor (Eylül 2026) ve ana modelin Inv Inputs sayfası okundu; link sistemi, grup formülleri ve ad eşleşmesi çıkarıldı. Bulgular kural olarak yazılmadı; 18 soru panelde öneriyle birlikte soruldu (`ACIK_SORULAR.md` #50–#67).
- 04.12.2026 toplantı dökümü okundu; talimat sayılmadı. Önceki cevaplarla örtüşmeyen iki nokta (haftalık stok güncellemesi, hatada koşunun durup durmayacağı) panelde soruldu.
- Ana model ve Financial Results yeniden gönderildi; 24.11.2026 dosyalarıyla birebir aynı.

## Tek proje, iki şerit (04.12.2026)

- **Tek proje, tek repo:** Petkim haftalık forecast'ı yalnız bu repoda yürür; repo adı değişmez. Ayrı bir tümden gelim kolu ve ikinci repo yürütülmez; `petkim-weekly` reposu kaldırılacak. *Gerekçe:* kullanıcı kararı (04.12.2026; STAR projesinde aynı gün verilen "iki ayrı sistem geliştirilmez" kararının Petkim'e uygulanması). Bu kaydın `main`'e girmesi kullanıcının değişiklik isteğini birleştirmesiyle olur.
- **İki şerit:** bilgi şeridi (input tanıtımı, yöntem, Petkim ekibine sorular, toplantı notları) bugünkü gibi doğrudan `main`'e yazılır; kural şeridi (kod, testler, ayar dosyaları, üretilen çıktılar, ajanlar) ayrı dalda, testlerle ve kullanıcı onayıyla ilerler. Kural şeridi henüz başlamadı. Kalıcı kural: `CLAUDE.md` "Tek proje, iki şerit". *Gerekçe:* kullanıcı kararı.
- **Tek kayıt:** tek karar günlüğü, tek açık soru listesi, tek kural dosyası; cevaplanmış soru yeniden sorulmaz. *Gerekçe:* kullanıcı kararı.
- **Onay yolu:** panel yalnız cevap toplar; cevap bu projenin sohbetinde onaylanınca geçerlidir. *Gerekçe:* kullanıcı kararı (STAR projesinde 04.12.2026).
- **Toplantı notları:** `toplanti/` klasöründe, toplantı başına tek dosya (şablon `toplanti/README.md`). *Gerekçe:* kullanıcı kararı (toplantıların tek projede yazılması).
- **Birleştirme:** değişiklik isteği 1, kullanıcının talimatıyla Claude tarafından `main`'e birleştirildi; karar günlüğündeki çakışmada iki bölüm de korundu. *Gerekçe:* kullanıcı talimatı (04.12.2026).
- **Eski repodan alınacaklar (#47):** `petkim-weekly` reposundan bu repoya hiçbir karar, kayıt ya da kod alınmaz. *Gerekçe:* kullanıcı cevabı.
- **Repo görünürlüğü (#48):** repo özel yapılacak; ayarı kullanıcı değiştirir. *Gerekçe:* kullanıcı cevabı.
- **Kural şeridinin başlangıcı (#49):** kural şeridi input tanıtımı bitince başlar. İlk işin ne olacağı cevaplanmadı; `ACIK_SORULAR.md` #49'da açık. *Gerekçe:* kullanıcı cevabı.
- **Eski kola atıfların düzeltilmesi (ilk tur):** kullanıcı satırları tek tek soruyor. `CLAUDE.md` giriş paragrafında "tümevarım kolu" yerine "tek projesi" yazıldı; `CLAUDE.md` "Tek repo" maddesi kaldırıldı; 30.11.2026 panel cevaplarındaki "bu repo … koldur; modeli öğrenen kol …" satırı (K5, #25) silindi. Kalan satırlar sorulacak. *Gerekçe:* kullanıcı cevabı.

## Deneme koşusu, ilk halka (04.12.2026)

Kullanıcı Aralık 2026 0+31 v2 setini (RAW dosyaları, Planned dosyaları, Model Alt Çalışması, Gas Power Prices, ana model, Financial Results, STAR modeli ve sonuçları) gönderdi. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Deneme koşusu:** hesap yalnız oturumda yapılır; repoya kod ya da çıktı girmez. Kural şeridi başlamış sayılmaz; #49'un cevabı (input tanıtımı bitince) geçerlidir.
- **Adım adım:** ilk halka RAW → Planned → Model Alt Çalışması'dır; sonraki halka ayrıca sorulur.
- **Sette olmayan dosyalar (deneme koşusu için):** değerleri ana modelin kayıtlı halinden okunur ve çıktıda "modelden alındı" diye işaretlenir.
- **Ana modelin "Checks" sayfasındaki uyarılar** (stok, üretim maliyeti, ticari ürün stoğu, bilanço) bilinen durumdur; soru açılmadı.

Yapılanlar (kural yazılmadı):
- Model Alt Çalışması'nın Planned dosyalarına ve Gas Power Prices'a giden doğrudan bağlantıları ile toplam, ortalama ve bölme biçimindeki bağlantıları kaynak dosyalardan yeniden okundu; hepsi dosyadaki kayıtlı değerle aynı. Ağırlıklı ortalama biçimindeki bağlantılar henüz kontrol edilmedi.
- Satış ve Ticari Bütçe'nin Cost Model RAW'a giden arama bağlantıları ve Hammadde Planı ile Üretim Planı'nın RAW bağlantıları aynı yolla okundu; bir hücre dışında hepsi aynı (`ACIK_SORULAR.md` #68).
- Model Alt Çalışması'ndaki formüllerin büyük bölümü sette olmayan bütçe modeline bağlı; ayrıca elle girilmiş çok sayıda değer var (`ACIK_SORULAR.md` #69).

## Deneme koşusu, ikinci tur (04.12.2026)

Kullanıcı cevapları. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Model dosyaları öğrenmek içindir:** ana model ve sonuç dosyaları şimdilik yalnız öğrenmek için verildi; normal koşuda yalnız girdiler verilecek. Aylık girdi de girdi sayılır. (#69'un bütçe modeliyle ilgili kısmı cevaplanmadı; açık.)
- **Sıra:** önce Model Alt Çalışması yeniden hesaplanır, sonra diğer halkalara geçilir.
- **Yapı bağlantılardan öğrenilir:** Cost Model RAW'daki "Actual" sayfasının nasıl okunacağını Claude dosyanın bağlantılarından çıkarır.

Yapılanlar (deneme; repoya kod ya da çıktı girmedi, kural yazılmadı):
- Cost Model RAW'ın iç yapısı formüllerden okundu: toplam sayfa, "Actual" ile "Forecast" sayfalarının miktarlarını toplar ve fiyatı miktar ağırlıklı ortalamayla alır; "Actual" sevkiyat sayfasından, "Forecast" ürün grubu sayfalarından beslenir. Planned dosyası yalnız toplam sayfayı ve hammadde fiyatları sayfasını okur.
- Model Alt Çalışması bağımsız bir hesap motoruyla baştan hesaplandı. Fark yalnız tek türde çıktı: sette olmayan bütçe modelini arama ve koşullu toplama formülleriyle okuyan hücreler dosyada sıfır kayıtlı. Ana model bu hücrelerin hiçbirine bağlı değil. Diğer bütün formüller kayıtlı değerle aynı.
- Model Alt → ana model: ana model Model Alt'ı yalnız üç girdi sayfasında okur (alımlar ve operasyon girdilerinde forecast ayları, ticari ürünlerde yılın bütün ayları); doğrudan bağlantıların hepsi Model Alt'taki değerle aynı.
- Ana modelin diğer dış bağlantıları sayfa sayfa çıkarıldı (stok, sabit gider, gerçekleşen finansallar, ekonomik varsayımlar, işletme sermayesi tarafı); bunlar `GIRDI_LISTESI.md` #18–#26 ile örtüşüyor, yeni satır eklenmedi.

## Deneme koşusu, üçüncü tur: ana modelin içi (04.12.2026)

Kullanıcı cevapları. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Bütçe modeli değerleri (#69):** Model Alt Çalışması'nın 2026 bütçe modeline bağlı değerleri sabittir; girdi sayılır.
- **Sıra:** ana modelin içine girilir ve bağlantılar doğrulanır.
- **Makro koddan öğrenilir:** üretim maliyeti makrosunun ne yaptığını Claude koddan okur. Model STAR'daki kadar kolay değildir; dikkatle analiz edilir. Cevaplarda sorun görülürse yeniden sorulur.

Yapılanlar (deneme; repoya kod ya da çıktı girmedi, kural yazılmadı; dosyadan okunan yapıdır, ekip teyidi yoktur):
- **Makro:** tek yordamdır ve hesap yapmaz; döngüsel bağımlılığı kırar. Üretim maliyeti sayfasında hesaplanan birim maliyetleri (kopya alanı) elle değer tutan alana (yapıştırma alanı) fark sıfırlanana kadar yeniden yazar; aynı işi kur farkı geliri ve gideri, bir finansman kalemi ve iki vergi kalemi için de yapar. Aylık ve yıllık model için ayrı ayrı çalışır; sonunda hesaplamayı elle moda alır.
- **Kayıtlı durum:** gönderilen dosyada üretim maliyeti kopya ve yapıştırma alanları bütün hücrelerde aynı; makro kayıttan önce yakınsamış.
- **Hesap zinciri (aylık model):** girdi sayfaları (alımlar, operasyon girdileri, ticari ürün girdileri, stok girdileri, sabit gider, gerçekleşen finansallar, varsayımlar) → işletme maliyeti, üretim maliyeti ve stok sayfaları (bu üçü birbirine döngüsel bağlıdır) → P&L. P&L'de üretimden satış geliri ve satış maliyeti işletme maliyeti sayfasından, ticari ürünler ticari hesap sayfasından, duruş ve bakım giderleri kendi sayfasından gelir; her satır dönem türüne göre gerçekleşen ya da forecast kaynağını seçer.
- **Ana model → Financial Results:** doğrudan bağlantıların hepsi modeldeki değerle aynı. Financial Results modelin düz kopyası değildir: forecast aylarında P&L değerine model dışı düzeltmeler eklenir; gerçekleşen aylar başka dosyalardan gelir (`ACIK_SORULAR.md` #70).
- **Yapılamayan:** ana modelin bağımsız motorla baştan hesabı. Dosya biçimi çevrilirken adlandırılmış alanlar kayboluyor; bu adları kullanan formüller hesaplanamıyor.

## Deneme koşusu, dördüncü tur: ana modelin yeniden hesabı (04.12.2026)

Kullanıcı cevapları. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Model Alt Çalışması:** şimdilik girdi olarak verilir. İleride verilmeyecek; nasıl hazırlandığı Claude'a öğretilecek ve Claude onu girdilerden kendisi üretecek. Bütçe modeline bağlı sabit değerler o zamana kadar Model Alt dosyasının içinden alınır.
- **Financial Results düzeltmeleri (#70):** Upside Downside ve personel maliyet dağıtımı düzeltmeleri girdi olarak verilecek. Şimdilik ana modelden ve Financial Results'tan alınır; ileride model ve sonuç dosyası verilmeyeceği için ayrıca gönderilecekler.
- Kullanıcı ana modeli `.xlsx` olarak da gönderdi (yeniden hesap için).

Yapılanlar (deneme; repoya kod ya da çıktı girmedi, kural yazılmadı):
- Ana model bağımsız bir hesap motoruyla baştan hesaplandı. Motorun desteklemediği tek formül biçimi (sola doğru genişleyen aralık) eşdeğeriyle yazıldı; modelin kendisine dokunulmadı.
- **Sonuç:** 2026'nın bütün aylarında, forecast ayları dahil, aylık modelin bütün sayfaları (girdi, işletme maliyeti, üretim maliyeti, stok, ticari ürün, P&L) dosyadaki kayıtlı değerlerle aynı çıktı. Kayıtlı model kendi formülleriyle tutarlı; elle hesaplama modundan kalan eski değer görülmedi.
- **Kalan fark:** yalnız 2027'nin son aylarında, finansman ve vergi hesaplarında ve bunlara bağlı özet satırlarda. Kökü tek bir dizi formülü; motor farkı mı model farkı mı olduğu ayrılamadı. Forecast ayının P&L'ini etkilemiyor.
- Başlık numaraları ve dosya adı okuyan hücreler motorda farklı çıkıyor; hesapla ilgisi yok.

## STAR mimarisinin uyarlanması (04.12.2026)

Kullanıcı kararı; açık onayla verildi. *Gerekçe (hepsi için):* kullanıcı kararı.

- **Karar:** STAR-Weekly-Forecast reposunun mimarisi, kod iskeleti (intake, Motor A, Motor B, bridge, hakem), pano ve runbook yapısı Petkim'e uyarlanarak alınır. STAR'ın eşikleri, hesap eşlemeleri ve sayısal kuralları taşınmaz; Petkim'inkiler Petkim dosyalarından çıkarılır, belirsiz olan kullanıcıya sorulur. Kalıcı kural: `CLAUDE.md` İlke 7; yapı: `docs/mimari.md`.
  - yerine geçer: eski `Petkim-Weekly` reposundaki K-014 ("STAR'dan yalnız o repoya yazdırılan kadarı benimsenir") ve o repodaki `CLAUDE.md` kural 8. Kullanıcı kararı bu repoya işletti; kayıt burada tutulur ("Tek kayıt").
- **Kurulum bu repoda:** eski repodan yalnız K-014 ve Faz 2 planı okundu; kurulum ve değişiklik isteği bu repoda yapılır. Faz 2 planı `docs/faz2_plan.md` olarak alındı (kişi adı çıkarıldı; plandaki eski kodların kayıtları alınmadı, ilgili konu adım başında yeniden sorulur).
  - yerine geçer: 04.12.2026 – "eski repodan hiçbir şey alınmaz (#47)" cevabı; yalnız Faz 2 planı için değişti, başka bir şey alınmadı.
- **Kural şeridi başladı:** ilk iş `docs/faz2_plan.md` sırasıdır (intake → Motor A → bridge → Motor B → hakem); her adım ayrı değişiklik isteğiyle gelir.
  - yerine geçer: 04.12.2026 – "kural şeridi input tanıtımı bitince başlar (#49)" ve "deneme koşusu: repoya kod ya da çıktı girmez". Rakamlı çıktı yine repoya girmez (`_runs/`).
- **Açık kalanlar:** rakam kontrolü (guard), testlerde temsili veri, koşu ve girdi onayı düzeni, ajanlar ve skill'ler cevaplanmadı; `ACIK_SORULAR.md` #71–#74.

Yapılanlar:
- STAR-Weekly-Forecast reposu okundu (yapı, okuyucu sözleşmesi, intake, motorlar, hakem, çıktılar, haftalık koşu skill'i, ajanlar). Kod kopyalanmadı; yalnız parça yapısı ve sözleşmeler Petkim için yeniden yazıldı.
- İskelet kuruldu: `src/` (ortak sözleşme, intake, okuyucular, Motor A, Motor B, bridge, hakem, çıktılar, koşu), `tests/`, `docs/mimari.md`, `docs/faz2_plan.md`, `docs/runbooks/SABLON.md`. Parçalar henüz hesap yapmaz; hangi adımda kurulacaklarını söyler.
- **Adım 2.1 başladı (intake, ilk parça):** dosya rolü içerikten tanınır (sayfa adları ve ilk sayfadaki metin işaretleri; dosya adı kullanılmaz), rol tablosu ve paket bulguları üretilir. İmzalar `config/intake.yaml`'da; bugünkü paketten okundu, ekip teyidi yok. Paketteki dosyaların biri dışında hepsi tanındı; yapılamayan iki ayrım ve zorunlu rol listesi açık (`ACIK_SORULAR.md` #75, #76). Periyot okuma ve plandaki diğer intake kontrolleri henüz yazılmadı.

## Kural şeridinin düzeni (04.12.2026)

Kullanıcı cevapları (seçenekli soru paneli, bu projenin sohbeti). *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Mimari isteği onaylandı:** değişiklik isteği 2 kullanıcının açık onayıyla `main`'e birleştirildi.
- **Onay düzeni (#73):** değişiklik isteğini kullanıcı sohbette açık "onaylıyorum" ifadesiyle onaylar; Claude birleştirir. Onay gelmeden hiçbir istek birleştirilmez. Dalı silmek kullanıcıya kalır (oturumun dal silme yetkisi yok).
- **Rakam kontrolü (#71):** eski `Petkim-Weekly` reposundaki guard kullanılır (Petkim için yazılmış, testli).
  - yerine geçer: 04.12.2026 – "eski repodan hiçbir şey alınmaz (#47)" cevabı; Faz 2 planından sonra guard kodu için de değişti. Başka bir şey alınmadı.
- **Guard kuruldu:** `tools/guard.py` eski repodan değiştirilmeden alındı; testlerindeki bir sentetik değer gerçek bir değerle çakıştığı için değiştirildi. Guard'ın ilk taramada yakaladığı bir tarih yazımı (gün.ay) karar günlüğünde ay adıyla yeniden yazıldı. Gerçek dosyalardan yerel rakam indeksi kurulur (`_staging/`, repo dışı); her commit ve commit mesajı taranır. Bilinen sınırı: kısa (az haneli) rakamlar taranmaz; eşiklerin böyle kalıp kalmayacağı açık (`ACIK_SORULAR.md` #77). Ana modelin `.xlsx` kopyasındaki bir form denetimi ikili olduğu için okunamadı; rakam taşımadığı için indeks bu içerik kabul edilerek kuruldu.
- **Zorunlu roller (#75):** öğrenme döneminde bir koşu için girdi zinciri (Cost Model RAW, Forecast Planned, Hammadde ve Üretim planları, Gas Power Prices, Model Alt Çalışması) ile ana model ve Financial Results zorunludur; biri gelmezse intake Blocker verir. Model ve sonuç dosyası verilmeyeceği gün liste yeniden sorulur. Hammadde Planı Planned ile Üretim Planı'nın RAW / Planned ayrımı henüz tanınamadığı için bu ikisinin eksikliği yakalanamıyor (`ACIK_SORULAR.md` #76). *Gerekçe:* kullanıcı cevabı.
- **Guard isteği onaylandı:** değişiklik isteği 4 kullanıcının açık onayıyla `main`'e birleştirildi.
- **Guard eşikleri (#77):** bugünkü eşikler kalır. Daha kısa rakamlar için kural "rakam yazılmaz" olarak sürer (İlke 5).
- **Testlerde temsili veri (#72):** her test kendi küçük dosyasını çalışma anında üretir (gerçek sayfa ve etiket adları, uydurma değerler). Repoya Excel dosyası girmez.
- **Ajanlar ve skill'ler (#74):** STAR'daki beşi şimdi iskelet olarak açılır: haftalık koşu, yeni kalem onayı ve motor değişikliği skill'leri; bağımsız not ajanı ve intake yardımcısı. İçleri Petkim'e göre, ilgili parça kurulunca dolar; STAR'ın kuralları ve eşikleri taşınmaz (İlke 7).
- **Ajan ve skill iskeleti onaylandı:** değişiklik isteği 5 kullanıcının açık onayıyla `main`'e birleştirildi. Ajan ve skill'ler STAR'dakiler kadar ayrıntılı yazılacak (adımlar, sorulacak sorular, yetkiler); İlke 7 değişmez, STAR'a özgü eşik, kalem adı ve sayısal kural taşınmaz. Ayrıntılandırma sonraki istekle gelir.
- **Öncelik:** kullanıcı önce koşunun sonucunu görmek istiyor; ayrıntılar sonra, ekiple haftalık toplantılarda konuşulacak.

## Deneme koşusu: Aralık 2026 0+31 v2 (04.12.2026)

Koşu adı `PETKIM_2026-12_0+31_v2_deneme1`. Teslim koşusu değildir; rakamlı çıktı kullanıcıya dosya olarak verildi, repoya girmedi. Kural yazılmadı.

- **Yöntem:** Motor A henüz kod olarak yazılmadı. Model aynası, ana modelin kendi formüllerinin bağımsız bir hesap motorunda baştan hesaplanmasıyla elde edildi. Sette olmayan girdiler modelin kayıtlı değerlerinden, düzeltme terimleri Financial Results'ın kayıtlı bağlantı değerlerinden okundu.
- **Intake:** paketteki dosyalar tanındı (Hammadde Planı Planned dışında), Blocker yok.
- **Model aynası:** aylık P&L'in forecast ayı kolonunda bütün satırlar kayıtlı modelle aynı.
- **Köprü:** model EBITDA'sından result EBITDA'sına bütün terimler çözüldü; her P&L satırında ve toplamda açıklanamayan kalan sıfır. Terimlerin kaynakları: ana model, Upside Downside dosyası, personel maliyet dağıtımı dosyası, STAR sonuç dosyası ve result dosyasında elle girilen hücreler.
- **Gözlemler (soru olarak açıldı, `ACIK_SORULAR.md` #78–#79):** result'ın EBITDA satırlarına giren model tutarı modelin kendi EBITDA satırına eşit değil; result dosyasının kendi mutabakat satırı da sıfır vermiyor.

## Motor A, ilk parça (04.12.2026)

Kullanıcı kurulumun sürmesini istedi ("Petkim'in kendi modeline göre motorlar ve ajanlar çalışsın"). *Gerekçe:* kullanıcı talimatı.

- **Yazılan (değişiklik isteği 6, taslak):** Motor A'nın hesap çekirdeği. Modelin kendi formülleri bağımsız hesap motorunda baştan hesaplanır; döngü kırma alanları modelin kendi adlandırılmış alanlarından bulunur ve yakınsatılır; koşu ayının P&L'i etiketle okunur. Tolerans modelin kendi hücresinden okunur; repoda eşik yoktur.
- **Gerçek modelde iki deneme (rakamsız):**
  - Kayıtlı durum: forecast ayının P&L'inde bütün satırlar kayıtlı modelle aynı; bütün döngü çiftleri kapandı.
  - Bozup yeniden çözme: üretim maliyeti yapıştırma alanı bilerek bozuldu; P&L'in onlarca satırı değişti; yakınsama döngüsü P&L'i on bir turda kayıtlı değerlere geri getirdi. Kalan açık hücreler sonraki turlarda azalmayı sürdürdü; deneme o noktada durduruldu.
- **Sınırlar:** model dosyası şablon olarak gerekir ve `.xlsx` ya da `.xlsm` kopyası olmalıdır; yeni girdilerin modele yazılması ve kayıtlı modelle satır satır F3 raporu henüz yok. Bir tur yaklaşık bir dakika sürer.
- **Geçici ayar (soru olarak açıldı, `ACIK_SORULAR.md` #81):** üretim maliyeti döngüsü kapanmazsa Blocker, diğer döngülerde açık kalan hücre Warning.
- **Motor A isteği onaylandı:** değişiklik isteği 6 kullanıcının açık onayıyla `main`'e birleştirildi.
- **Teslimi durduran döngü (#81):** yalnız üretim maliyeti döngüsü kapanmazsa Blocker; kur farkı, finansman ve vergi döngülerinde açık kalan hücre Warning'dir. *Gerekçe:* kullanıcı cevabı.
- **STAR sonuç dosyası (#80):** pakette gelen STAR sonuç dosyası geçerlidir. Financial Results'taki STAR payı bağlantısı başka adlı bir dosyayı gösteriyor ve kayıtlı değeri pakettekiyle aynı değil; bu, bütçe ekibine bildirilecek bulgudur (düzeltilmez, bildirilir; İlke 4). *Gerekçe:* kullanıcı cevabı.
- **Koşu mevcut verilerle (kullanıcı cevabı):** sıradaki iş sorusuna kullanıcı "mevcut verilerle koşuyu yapamıyor musun, geçen haftayı da bu kabul et" dedi. Yeni haftanın girdisini modele yazan adım bu yüzden bugünkü paketle sınanıyor; ayrı bir geçen hafta seti beklenmiyor. *Gerekçe:* kullanıcı cevabı.
- **Model biçimi (#82):** ana model yalnız `.xlsb` gelir. Motor A'nın `.xlsb` dosyasını hesaplayabilmesi gerekiyor; çeviride adlandırılmış alanlar kayboluyor, adlar ham kayıtlardan geri yazılarak çözülecek. *Gerekçe:* kullanıcı cevabı.

## Motor A: girdi yazımı ve xlsb model (04.12.2026)

Değişiklik isteği 7. Kural yazılmadı; sonuçlar rakamsız.

- **xlsb:** ana model `.xlsb` olarak verildiğinde Motor A onu hesap kopyasına çevirir; adlandırılmış alanlar özgün dosyanın ham kayıtlarından geri yazılır. Çözülen adlar kullanıcının `.xlsx` kopyasındakilerle karşılaştırıldı: bir ondalık yazımı dışında hepsi aynı.
- **Girdi yazımı:** Model Alt'ın değerleri modelin bağlantı hücrelerine yazılır; hangi bağlantının Model Alt'ı gösterdiği içerikten bulunur.
- **Mevcut verilerle koşu:** Model Alt değerleri önce bilerek değiştirilerek yazıldı (P&L'in yüzü aşkın satırı değişti), sonra dosyadaki gerçek değerleri yazıldı. Model yakınsatılınca on turda P&L'in bütün satırları kayıtlı modelle aynı çıktı.
- **Gözlem (soru açıldı, `ACIK_SORULAR.md` #84):** P&L tuttuktan sonra da üretim maliyeti döngüsünde birkaç düzine hücre modelin toleransının üstünde kalıyor ve yavaş kapanıyor. Bugünkü ayarla Motor A bu döngü tam kapanmadan teslim etmez; koşu uzar.
- **Girdi yazımı isteği onaylandı:** değişiklik isteği 7 kullanıcının açık onayıyla `main`'e birleştirildi.
- **Motor A'nın durma kuralı (#84):** döngü tam kapanana kadar sürer (makronun yaptığı gibi); kapanmazsa Blocker. Döngü üst üste birkaç turda hiç ilerlemezse güvenlik için durur ve yine Blocker verir. Koşu uzun sürebilir. *Gerekçe:* kullanıcı cevabı.
- **Sıradaki iş:** köprünün (model EBITDA → result EBITDA) koda çevrilmesi (adım 2.3). *Gerekçe:* kullanıcı cevabı.

## Köprü ve tek komutla koşu (04.12.2026)

Değişiklik isteği 8 (intake isteği 3'ün değişikliklerini de içerir). Kural yazılmadı; sonuçlar rakamsız.

- **Köprü:** result dosyasının EBITDA satırı kendi formülleri izlenerek satırlara, satırlar kaynaklı terimlere ayrılır. Ana model bağlantısı dosya adından değil, bağlı dosyada model P&L sayfasının bulunmasından tanınır. Gerçek pakette sekiz satır, beş kaynak; açıklanamayan kalan sıfır.
- **Tek komut:** `python -m src.run` intake, isteğe bağlı Motor A ve köprüyü çalıştırır; Excel `_runs/` altına yazılır.
- **Bilinmesi gereken:** Motor A'nın durma kuralı ayarı (`config/engine_a.yaml`, yalnız açıklama satırı) değişiklik isteği açılmadan doğrudan `main`'e yazıldı; değer değişmedi. Kural şeridi dışına çıkıldığı kullanıcıya bildirildi.
- **Tam koşu (Motor A ile) ve xlsb sorunu:** `.xlsb` modelle tam koşu denendi. Köprü kapandı, ama Motor A sonuç vermedi: hesap motoru `.xlsb`'yi çevirirken adlandırılmış alan kullanan formüllerin içine adın yerine hata yazıyor; adları sonradan geri yazmak bu formülleri düzeltmiyor. Motor A bu durumu artık Blocker olarak bildiriyor. `.xlsx` kopyasıyla Motor A çalışıyor. Çözüm yolu açık soru (`ACIK_SORULAR.md` #85).
- **Köprü isteği onaylandı:** değişiklik isteği 8 (intake isteği 3'ün değişiklikleri dahil) kullanıcının açık onayıyla `main`'e birleştirildi.
- **#85 cevaplanmadı:** kullanıcı yol seçmek yerine "model vermezsem girdisini mi vermem lazım?" diye sordu; cevap sohbette verildi, #85 açık kaldı.
- **Motor A yolu (#85):** ikisi birden. Ekip modeli `.xlsx` olarak da gönderir ve koşu modelle yürür; paralelde Motor A modelden bağımsız kod olarak yazılır, her adımı modelin sonucuyla kıyaslanır. Model verilmediği gün gereken ek girdilerin listesi ayrıca sorulur. *Gerekçe:* kullanıcı cevabı.
  - yerine geçer: 04.12.2026 – "ana model yalnız `.xlsb` gelir (#82)".
- **Nihai amaç (kullanıcı, 04.12.2026):** model ve result verilmez; Claude girdilerden modeli ve result'ı kendisi kurar. Şimdilik modelli denenir; amaç budur.

## Modelli koşu: Aralık 2026 0+31 v2, run3 (04.12.2026)

Kullanıcı: "şimdi modelli çalış, sonra öğreniriz". Koşu modelin `.xlsx` kopyasıyla yapıldı (`.xlsb` dışarıda bırakıldı). Rakamlı çıktı kullanıcıya dosya olarak verildi; repoya girmedi.

- Intake: Blocker yok; Hammadde Planı Planned tanınmadı (#76), Üretim Planı'nda iki dosya (bilinen).
- Motor A: Model Alt'ın değerleri modele yazıldı, döngü yedi turda modelin toleransıyla kapandı.
- Köprü: açıklanamayan kalan sıfır.
- Bulgu: result'ın satış maliyeti satırındaki model terimi Motor A'dan çok küçük bir farkla ayrılıyor (EBITDA'da milyonda birin altında). Döngünün toleransla kapanmasından kaynaklanıyor görünüyor; model hatası değil. Böyle bir farkın nasıl sınıflanacağı açık soru (`ACIK_SORULAR.md` #86).

## Gece tartışması ve gece dalının birleştirilmesi (05.12.2026)

4–5 Aralık gecesi Motor A ve modelin öğrenilmesi için çok katılımcılı bir tartışma yapıldı (Veri, STAR, Moderatör/eleştirmen, Sentez); kayıt `docs/gece_tartismasi.md`, sonuç bölümü "Sonuç". Bütün kod `gece-tartisma-2026-12-04` dalında. Tartışmanın kritik konuları `ACIK_SORULAR.md` #87–#109 ve soru panelinde (G87–G109).

- **Birleştirme parça parça (#110, kullanıcı: "onaylıyorum parça parça birleşsin").** İlk parçada karar gerektirmeyenler `main`'e girer: açık sorular (#87–#109), gece tartışması kaydı (`docs/gece_tartismasi.md`) ve model maliyet yapısı taslağı (`docs/model_maliyet_yapisi.md`, teyitsiz taslak; kural değildir). Motor kodu (`src/engine_a/` Python yolu, regresyon sınavı, doğrusal çözücü), elle bloklar (`src/model_kod/`), pano (`src/outputs/pano*`, `config/pano.yaml`) ve skill/ajan metinleri ilgili sorular cevaplandıkça ayrı değişiklik istekleriyle ve her biri kullanıcı onayıyla girer. *Gerekçe:* kullanıcı cevabı.
- **Test altyapısı ilk parçaya girmedi.** Dalın bütün testleri yeni modülleri çağırıyor ve `numpy` bağımlılığı yalnız doğrusal çözücü için; kendi koduyla birlikte girecek. *Gerekçe:* testler koduyla ayrılamıyor; kodsuz girerse `main`'de testler kırılır.
- **Motor A'nın koşu yolu (#90): Python yolu.** Haftalık koşu Python yoluyla (`src/engine_a/py_motor.py`, LibreOffice'siz) yapılır; LibreOffice yolu kontrol olarak kalır. Geçişten önce Python yolundaki sessiz varsayılanlar (değer bulunamayınca 0) kapatılır ve bozuk girdi sınavı kalıcı regresyon olur. Elle bloklar paralel ilerler; tek tanımlı sayaçta model hücresi sıfıra inince Motor A "modelsiz" sayılır. Kod gece dalından ayrı değişiklik isteğiyle ve kullanıcı onayıyla girer. *Gerekçe:* kullanıcı cevabı (05.12.2026).
- **Bulunamayan değer (#91): karma.** Bağlanmamış dış bağlantı ve hacmi olup fiyatı olmayan kalem Blocker; diğer bulunamayan değerler (boş kaynak hücre, varsayılana düşen değer vb.) Warning ve her koşuda sayısıyla listelenir. Sessiz 0 kalmaz. *Gerekçe:* kullanıcı cevabı (05.12.2026).
- **Python yolu main'e girdi (#90, #91; kullanıcı: "onaylıyorum", 05.12.2026).** `src/engine_a/py_motor.py` (Python yolu), `src/model_kod/hesapci.py` (formül hesapçısı), `src/model_kod/girdi.py` (girdi bağlama), `src/engine_a/sinav.py` (regresyon sınavı) ve testleri gece dalından alındı.
  - `python -m src.run … --motor-a` artık Python yoluyla koşar ve modelin `.xlsx` kopyasını kullanır; LibreOffice yolu `--motor-a-yol libreoffice` ile kontrol olarak kalır. LibreOffice yolunda yazarken otomatik hesap kapalı (gece bulgusu H5).
  - #91 uygulandı: girdisi pakette olmayan dış kitap (bağlantı hücresi ya da formül içindeki dış başvuru) Blocker; kullanıcının `config/engine_a.yaml › kabul_edilen_dis_kitaplar` listesine aldığı kitap Warning. Liste boş başlar; Claude listeye kendisi eklemez. Boş kaynak hücre, hesaplanmayan tanımlı ad, döngüsel başvuru Warning ve sayısıyla. Aynı hücre iki kez sayılmaz.
  - Regresyon sınavının çıkış kodu teşhis kipine bağlandı (karma formüller önbellekte bırakıldığında iki yol satır satır aynı olmalı; #96 açık olduğu için normal kipteki fark bilgi). Motor A değişikliğinde gerçek pakette koşulur (skill `petkim-motor-degisikligi`).
  - Yan düzeltmeler: `src/run.py`'de tanımsız `WARNING` adı (Motor A satır vermediğinde koşu çökerdi); okuyucu satır içi metni (`inlineStr`) okuyor.
  - **Bilinmesi gereken:** bu değişiklik gerçek pakette bu oturumda koşulmadı (gerçek dosya yok); Python yolunun modelle aynılığı gece Veri katılımcısının gerçek paket ölçümüne dayanır. Kabul listesi boşken run3 gibi bir pakette girdisi pakette olmayan dış kitaplar (gece kaydı: genel gider bütçesi, vergi, capex, işletme sermayesi, stok raporları vb.) koşuyu durdurur; hangi kitabın pakete gireceği #94'te açık.
- **Pakette olmayan dış kitaplar için geçici kabul (#111).** Ayrıntılı Excel'ler gelene kadar girdisi pakette olmayan dış kitaplar koşuyu durdurmaz (Warning); değerleri modelin kayıtlı değerinden okunur ve her koşuda kitap adı ve hücre sayısıyla listelenir. Ayrıntılı Excel'ler gelince kaldırılır. Kod `gecici-dis-kitap` dalında (`config/engine_a.yaml › gecici_dis_kitap_kabul`). *Gerekçe:* kullanıcı cevabı (05.12.2026).
- **Pano (#99): şimdi eklensin, modelin kendi başlıklarıyla.** Koşu Python yoluyla yapıldığında koşu klasörüne pano (`pano.html`) ve özet (`ozet.json`) yazılır; Financial Results gerekmez. Yönetim sunumunun S07 düzeni Waterfall dosyasındaki eşleme teyit edilince eklenir; bütçe kolonları bütçe girdisi gelince. Kod `pano` dalında. *Gerekçe:* kullanıcı cevabı (05.12.2026).
- **Pano STAR iskeletinde (#99 devamı, kullanıcı 06.12.2026).** Pano STAR panosunun yapısıyla yeniden kuruldu: koyu tema, solda menü, üstte versiyon ve "kıyasla" seçici, Blocker/Warning rozeti, kutucuklar, şelale grafikleri. Verisi henüz olmayan sayfalar (Marj KPI'ları, Stok, Motor B, hakem) menüde görünür ve "kurulmadı" yazar. EBITDA köprüsü kıyaslanan koşuyla yapılır (varsayılan: aynı aydaki bir önceki koşu); ürün bazında yalnız farklar gösterilir, hacim/fiyat etkisi ayrımı yöntem kararı beklediği için yapılmaz. Result sayfası Financial Results köprüsünden (model EBITDA → düzeltmeler → result EBITDA). Kod `pano-star-iskeleti` dalında. *Gerekçe:* kullanıcı cevabı (iki soru: boş sayfalar görünsün; köprü önceki koşuyla).
- **Haftadan haftaya kıyas: önceki pano yüklenir (kullanıcı 06.12.2026).** Her hafta ayrı sohbette koşulur; sohbetler birbirini görmediği için önceki haftanın `pano.html`'i yeni haftanın girdileriyle birlikte yüklenir. Intake panoyu içeriğinden tanır (rol `onceki_pano`, zorunlu değil, motorlara girmez); pano içine gömülü koşu özetlerini kıyas listesine alır, varsayılan kıyas yüklenen panonun koşusudur. Her pano öncekileri de taşıdığı için her hafta yalnız son pano yeterlidir. Okunamayan pano Warning. *Gerekçe:* kullanıcı "panoyu html olarak atmak mantıklı" dedi.
- **Intake kontrolleri ve onay (Faz 2 adım 2.1, kullanıcı 06.12.2026).** (1) Haftalık periyot ve versiyon dosya içeriğinde yazmıyor; intake bunları dosya adlarından ÖNERİR, kullanıcı onay tablosunda teyit eder; adlar birbirini tutmazsa ya da periyot koşu ayının gün sayısını tutmazsa Blocker. (2) Modelin Actual ay sayısı (n+m'deki n) dosya adlarındaki n+m ile tutmazsa Blocker; koşu ayı modelde Forecast değilse Blocker. (3) Koşu ayının aylık kolonundaki Excel hata hücresi EBITDA zincirindeyse Blocker, değilse Warning; zincir koşuda Motor A'nın hesabından çıkarılır (alınan IF dalı; girdi bağlantısı kaynak hücresiyle). (4) Koşu yalnız kullanıcının onayladığı girdilerle (içerik parmak izi) ve onaylanan sürümle başlar; onay `--approve` ile, kullanıcının o koşu için açık "onaylıyorum"undan sonra yazılır. *Gerekçe:* kullanıcı cevapları (üç soru) ve Faz 2 planındaki intake kontrolleri.
- **Gece otomasyonu 6–7 Aralık (kullanıcı 06.12.2026 22:02–22:07).** Hedef: 2–3 hafta sonra model verilmeyecek; yalnız girdilerden modelle aynı sonuç. Bu gece üç katılımcı (Moderatör: ChatGPT; STAR sohbeti; Petkim: bu sohbet) `docs/gece_otomasyon.md` üzerinden tartışır; kararları Petkim için uzlaşarak verir. Bu gecelik istisna: Anayasa 1'e rağmen kararlar katılımcılarca verilir, her biri "geçici – üç katılımcı uzlaşısı, kullanıcı teyidi bekliyor" diye kaydedilir; uzlaşılan değişiklik testler, guard ve regresyon geçince `main`'e birleştirilir (kullanıcı yetkisi). Model gelmeyince model hariç bütün dosyalar gelmeye devam eder; girdilerden gelmeyen elle değerlerin kaynağı kullanıcıdan / ekipten istenir (tahmin yok). Anayasa kalıcı olarak değişmedi. *Gerekçe:* kullanıcı talimatı ve dört soruya cevap.
- **Gece otomasyonu uzlaşıları K-G1–K-G8 (geçici – üç katılımcı uzlaşısı, kullanıcı teyidi bekliyor; 07.12.2026 gecesi).** Moderatör (ChatGPT) önerdi, STAR ve Petkim açıkça katıldı (`docs/gece_otomasyon.md`, PR #12 yorumları). Özet: **K-G1/K-G6** model kalıbı (A') yalnız model gelen geçiş haftalarında çapraz kontrol, ay devrinde kendiliğinden döndürülmez; üretim hedefi etiketli okuyuculardan beslenen kendi kodumuz; aylık n+m modeli izinli değer kaynağı rolü (formül kalıbı değil); formül içi iş sabitleri kaynak teyidine tabi. **K-G2** model P&L ve result için ayrı kaynak envanteri; her bağımlılık kaynak, dönem ve sahiple izlenir; eksik zorunlu kaynak teslimde Blocker, geçmiş haftalık modelden taşınmaz. **K-G3** kanıt: referans dosyalarının fiziksel olarak bulunmadığı temiz koşu + modelli koşuyla fark (bozma) testi + eksik girdi testi; tek paket eşitliği go-live değildir. **K-G4** hakem sınıfları F1/F2/F3; kalıp ile kendi kod farkı uygulama hatasıdır (açıklanamayan, Blocker). **K-G5** önceki dönem: Petkim'in kendi dönem/stok kuralı (kapanış yetişmediyse önceki aydan başla, aradaki ay forecast verisiyle; iki aylık zincir); kendi koşu kapanışından otomatik devir yok. **K-G7** tek bağımsızlık kapısı (`src/kapi.py`): hazırlık (model varken yaprak eşlemesi) ve temiz koşu (tek "modelsiz" tanımı). **K-G8** result için sürümlü satır sözleşmesi; FR yalnız dış kıyas.
- **Gece otomasyonu uzlaşıları K-G9–K-G12 (geçici – üç katılımcı uzlaşısı, kullanıcı teyidi bekliyor; 07.12.2026 gecesi).** **K-G9** ölçüm araçları ancak ayrı ve sabitlenmiş değişiklik kapsamında, guard + bütün testler + gerçek paket regresyonu aynı commit üzerinde doğrulanırsa birleştirme için değerlendirilir; hazırlık ölçümü temiz koşu diye sunulmaz; bu öneri birleştirme yetkisi değildir. **K-G10** temiz koşuda izin listesi zorunlu; bilinmeyen / çakışan rol, eksik erişim kaydı, izinli rol dışında iş verisi açılması kapıyı kapatır; fiziksel izolasyon erişim kaydından bağımsız kanıttır; kayıt alt süreçleri kapsıyormuş gibi sunulmaz. **K-G11** dikey dilim kabulü: etiketli kaynak mutabakatı, blok çıktılarının modelin kendi hesabıyla eşitliği (gelir ve maliyet ayrı), kaynağın kendi dönem başlığı, eksik / çift etiket bulgusu, eksik girdi ve dal değiştiren bozma testleri, temiz koşu sayacına bağlantı; kısmi dilim başarısı bütün P&L başarısı değildir; ticari stok çelişkisi ekip teyidi bekler. **K-G12** statik kapanışın eksikliği açık kapsam riskidir; birikimli dinamik iz ve hedefli dal bozmaları geçici kapsam kanıtıdır; result sözleşmesinde dönemden bağımsız kaynak rolü, benzersiz blok/satır etiketi, işaret, birim ve kapsam mutabakatı zorunlu; eksik kaynak önbellekten kapatılmaz.
- **Gece otomasyonu uzlaşıları K-G13–K-G16 (geçici – üç katılımcı uzlaşısı, kullanıcı teyidi bekliyor; 07.12.2026 gecesi).** **K-G13** ölçüm dalı ayrılırsa test, guard ve gerçek paket regresyonu yalnız sabitlenmiş commit üzerinde raporlanır; karışık dalın kanıtı aktarılmaz; ölçüm başarısı üretim motoru başarısı değildir. **K-G14** izinli girdi ve referans klasörleri fiziksel ayrılır; erişim kaydı gerçek koşuya bağlanmadan modelsiz kapı kapanmaz; alt süreç kapsamı kayıtla kanıtlanmış sayılmaz (modelsiz kipte alt süreç yolu çalıştırılmaz); referans kıyası ayrı aşamadır; geçiş ve modelsiz kipler ayrıdır, tamamlanmamış adım atlanmış sayılmaz. **K-G15** çift etikette sıra seçimi geçerli kaynak kuralı değildir; ekip blok kimliğini teyit edene kadar belirsizlik teslim engelidir; RAW ürün kümesi ile Model Alt kümesi kıyaslanır; akmayan satırlar bulgudur; stoksuz kuralın tek pakette eşit sonuç vermesi genel kural kanıtı değildir, Anayasa değişmez. **K-G16** geçiş haftalarının referans paketleri, girdi parmak izleri, satır bazlı çıktıları ve karşılaştırma kayıtları repo dışında kullanıcının belirleyeceği yerde saklanır; kanıt tablosunda sentetik / gerçek paket / yanlışlanan / açık ayrımı korunur; model ve result bağımsızlığı ayrı teslim ölçütüdür; skill yalnız uzlaşılan iş sırasını anlatır, ajan hesap ya da kapı kararı vermez.
- **Gece otomasyonu uzlaşıları K-G17–K-G20 (geçici – üç katılımcı uzlaşısı, kullanıcı teyidi bekliyor; 07.12.2026 gecesi).** **K-G17** referansı bozma, tuzak dosya ve dışarıdan klasör envanteri K-G3/K-G10'un uygulama testleri olarak ayrı ayrı kaydedilir; referans değişmezliği izinli girdiye duyarlılık testinin yerine geçmez; tam koşu yoksa blok kapsamı açıkça belirtilir. **K-G18** sabah kanıt tablosunda her iddia için kapsam, sabitlenmiş sürüm, kanıt türü, beklenen / gözlenen sonuç ve kalan engel; ayrı ölçüm dalı için yalnız kendi kanıtı geçerli; "üretim hazır" ya da "birleştirme onaylı" denmez. **K-G19** sabah kaynak listesi cevap ile kapanışı ayırır; her açık kalem soru kaydına bağlanır; kaynak cevabından sonra okuyucu, mutabakat ve test gereksinimi yazılır; kullanıcıya öncelikli kararlar ile ekipten istenecek dosyalar ayrı sunulur. **K-G20** geçiş ve modelsiz kip skill taslakları kapı ve Anayasa ile tutarlı; haftalık referans yokken aylık izinli girdi rolü korunur; eksik P&L ya da result hesabı tamamlanmış gösterilmez; ajan karar vermez; geçiş haftalarında dış kıyas ve regresyon kayıtları biriktirilir.
- **Sabah kararları (kullanıcı 07.12.2026 07:45).** (1) **Model Alt'ın içi de kurulacak:** Model Alt onaylı teslim değeri sayılmaz; içi kaynak dosyalarından doğrulanacak / kendi kodumuzla kurulacak (gece K-G adayı B'nin cevabı; Model Alt içindeki elle, boş ve paket dışına bağlı kaynak yapraklar açık kalır ve kapatılması iş listesine girer). (2) Önceki ayın fiili stok kapanışının kaynağı ekibe sorulacak (#112). (3) Aylık n+m model örneği ekipten istenecek (#113). (4) Kullanıcı PR #11 (intake), ölçüm dalı (`gece-olcum-araclari`) ve PR #12'nin (gece işi) birleştirilmesini seçti; birleştirme açık "onaylıyorum" ile yapılır.


## Panel cevapları: stok turu ve gece soruları (08.12.2026)

Kaynak: soru panelindeki cevaplar; kullanıcı sohbette "soruları kapat cevaplananları" diyerek onayladı (08.12.2026). Kendi hesap = Claude'un bağımsız hesabı; Motor A modeldeki formülü aynen taşır (İlke 4: model hatası bildirilir, düzeltilmez).

- **Stok link sistemi (#50, L1):** Claude'un anladığı hali doğru. Kendi hesapta stok raporları hücre adresiyle değil ürün adıyla eşlenir; grup birim maliyeti = toplam (miktar × birim maliyet) / toplam miktar.
- **PP, PVC, AYPE-T grup birim maliyeti formülleri (#51, #52, #53; L2–L4):** hata olarak ele alınır. Kendi hesapta düz ağırlıklı ortalama (AYPE-T'de her satır bir kez); modelin sonucu ve fark ayrı gösterilir.
- **Raporların sonuna eklenmiş, modele bağlı olmayan ürünler (#54, L5):** kendi gruplarının stoğuna dahil edilir; her çalışmada "raporda olup modele bağlı olmayan satırlar" uyarı olarak listelenir.
- **Modele bağlı olmayan stok kalemleri (#55, D1):** ürün grubu Üretim Planı'nda ve satış planında takip edilebilen kalemler çalışmaya dahil edilir, edilemeyenler hariç kalır. Yeni ürün eklendiğinde hariç kalanlar listelenip sorulur. (Hangi kalemlerin takip edilebildiği Claude'un listesiyle kullanıcıya gösterilir; liste onaylanmadan dahil edilmez.)
- **EC 281 (#56, D2):** PP stoğuna dahil edilir.
- **FH360 (#57, D3):** PP stoğunda kalır. Ürün bazında değişiklikler olabilir; önemli olan ürün grubudur.
- **G1-21 (#58, N1):** stokta AYPE. Mamul raporundaki grup etiketinin düzeltilmesi raporlamaya iletilir.
- **Yarımamuldeki "F 2/12" (#59, N2):** AYPE; rapordaki AYPE-T etiketi hatalı.
- **Ad ve etiket uyuşmazlıkları (#60, N3):** modelin okuduğu şekil doğru; dört eşleme ad tablosuna yazılır.
- **EH251 (#61, N4):** PP stoğuna miktar ve tutarıyla dahil.
- **"I457 (0)" ve "I457(O)" (#62, N5):** aynı ürün; ad tablosunda tutulur, bu tür yazım farkları her çalışmada listelenir.
- **Haftalıkta stok güncellemesi (#64, SR1) ve açılış stoğu (#67, SR4):** stok güncellemesi haftalık otomasyona dahildir. Ekip iki yoldan birini verir: ya en güncel (bir önceki ayın) kapanış stok raporları, ya da iki ay önceki kapanış ve onun üzerine geçen ayın tahminiyle kurulan açılış stoğu. Önceki ay kapanışı geldiyse forecast çalışılan aydan, gelmediyse iki ay önceki kapanıştan başlar. (Dosya ve sıklık: #112 açık.)
- **Şüpheli eşleşme ya da hata (#65, SR2):** hesap mevcut veriyle tamamlanır; şüpheli noktalar sonucun başında uyarı olarak listelenir; önerilen düzeltme ayrı sonuç olarak gösterilir, onaysız esas sonuç olmaz. #91 (Blocker sınıfı) ile ilişkisi netleştirme sorusunda (#116).
- **Stoktaki elle eklenen tutarlar (#66, SR3):** bu dönemde elle ekleme yok.
- **Ticari ürünler (#87):** stoksuz çalışılır (alış = satış; CLAUDE.md "Dönem tanımları" ile aynı). Model stoklu çalıştığı için Motor A'nın (model aynası) buna nasıl uyacağı netleştirme sorusunda (#117).
- **Utility stoğunda artı kapanışın sıfırlanması (#88):** bilinçli; Motor A aynen taşır.

## Panel cevapları, ikinci parti (08.12.2026)

Kaynak: soru panelindeki cevaplar ve notlar; kullanıcı sohbette panel cevaplarını güncelleyip "kaldırabilirsin" dedi (08.12.2026).

- **Stokta olup Forecast RAW'da satışı olmayan ürünler (#118):** ürün bazında listelenmez; yalnız grubu bilinmeyen ya da grubu değişen ürün uyarı olur.
- **Waterfall bütçe kolonu (#27):** bütçe verileri girdi olarak verilecek; bütçe kolonu bu girdiden gelir.
- **Etilen fiyatı (#68):** öncelik Cost Model RAW'ın "Hammadde Fiyatları" sayfasıdır. Ekip zaman zaman elle müdahale eder; müdahale olduğunda bilgi verir.
- **Financial Results'ta model satırları ile model EBITDA'sı farkı (#78):** fark Upside/Downside dosyalarından gelen ek elle etkilerdir; hata değildir. Upside/Downside girdi olarak verilecek; verildiğinde result'a eklenir.
- **PL sayfasındaki mutabakat satırı (#79):** elle etkiler olabilir; şimdilik gözlemlenir. Bu etkiler ileride girdi olarak verilecek; deneme koşusunda Financial Results'tan alınıp eklenir.
- **STAR payı dosyası (#83):** iki dosyanın aynı dönemi göstermesi beklenir; ad farkı isimlendirme hatasıdır. Dosya adına takılınmaz, koşu durdurulmaz.
- **Doğal gaz ve elektrik birimi (#105):** TON doğru.
- **Önceki ayın fiili stok kapanışı (#112):** ekibin ilettiği stok dosyasının içinde gelir; genellikle her ayın ikinci haftasının başında.
- **Model Alt'ın kaynakları (#115):** paylaşılmamış girdilerin hepsi hazır girdi olarak verilecek; sorun sayılmaz.
- **Ortak maliyet dağıtımı (#107):** modeldeki M-CP oranları muhasebenin yöntemidir (Motor B de bunu kullanır).
- **Tesisler arası aktarılan ürün (#108):** maliyetle değerlenir.
- **Geçici kurallar (ekip cevabına kadar; sorular açık):** elle yazılmış fiyat, miktar ve katsayılar (#93) – Motor A modeldeki değeri taşır + Warning; sabit gider × duruş oranı ve yan ürün kredisi fiyatı (#97) – Motor A modeldeki gibi, Motor B bekler; Reformat ×0 ve çift stok bloğu (#98) – Motor A aynen taşır + Warning; stok değerleme ve NRV (#109) – Motor B bekler.
- **Model Alt'ta aynı ürünün birden çok bloğu (#114, kural):** her ürün için tek blok beklenir; aynı ürün için birden fazla blok hatadır. Hepsi tek olmalı ve sonuca akmalı; sorun varsa hücre adresiyle sorulur.
- **Aylık n+m örneği (#113):** ekip farklı bir örnek girdi iletecek; haftalık ile aylık arasındaki farkın bağlantı sisteminden anlaşılması bekleniyor.
- **Üretim Planı Planned (#76, kısmi):** Planned dosyası Üretim Planı RAW'dan beslenen bir ara çalışmadır; koşu çıktısında (zip) istenebilir. Ayırıcı işaret ve Planned'ın RAW'dan farklı değerleri #119–#121'de.
- **Model Alt Aralık kolonu (#103):** yalnız cari ay (forecast ayı) dikkate alınır (CLAUDE.md "Dönem tanımları"). Soru, Aralık'ın forecast ayı olduğu koşu için yeniden yazıldı.

## Aralık Planned v2 hazırlığı (12.12.2026)

Kullanıcı cevapları (seçenekli soru, bu projenin sohbeti). *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Koşu:** Aralık 2026 Planned v2. Koşu ayrı bir sohbette, haftalık model ve result verilmeden yapılacak; sonra manuel ekibin sonucuyla kıyaslanacak.
- **Manuel kıyas:** Planned v2'nin manuel çıktısı, ekibin Aralık klasöründe ikinci sırada duran "0 31 v2 – Inventory Updated" modeli ve Financial Results'ıdır. Koşu bununla kıyaslanır; motora girmez.
- **Girdiler:** gönderilen dört 10+2 dosyası (Forecast RAW, Hammadde Planı RAW, Üretim Planı RAW, Gas Power Prices) Planned v2 için geçerlidir; manuel ekip de bunlarla çalıştı ("ben ne verdiysem o geçerli").
- **Kalıp:** haftalık model verilmeden yapılan koşuda aylık 10+2 modeli formül kalıbı olarak kullanılır; haftalık girdiler ona yazılır. Gerekçe: kod bugün P&L'in tamamını modelsiz üretemiyor.
  - yerine geçer (geçiş için): K-G1/K-G6'daki "aylık n+m modeli izinli değer kaynağıdır, formül kalıbı değildir" geçici uzlaşısı. Kendi kodla tam P&L hedefi değişmedi.
- **Opex:** aylık girdiden beslenir (kullanıcı talimatı).

Yapılanlar (kural yazılmadı, rakamsız):
- Gelen modellerin içerikten ve bağlantılardan tanınması: adında 0+31 olan model haftalık (forecast Aralık'tan başlıyor, Kasım IFRS stok raporlarına ve haftalık Model Alt'a bağlı); diğeri aylık 10+2 modeli (forecast Kasım'dan başlıyor, Ekim stok raporlarına ve aylık Model Alt'a bağlı). Aylık örnek #113'ün istediği dosyadır; #113 haftalık ↔ aylık alan listesi tamamlanana kadar açık.
- Haftalık ile aylık modelin Aralık kolonu kıyaslandı. Aynı çıkanlar: sabit gider girdileri (amortisman satırları dışında), gerçekleşen finansallar, WPP & Port, Petlim, Master Data, ticari açılış stoğu. Farklı çıkanlar: alımlar, operasyon girdileri (PP ve PVC tesis gider satırları dahil), ticari ürün girdileri, stok girdileri, amortisman ve STAR equity pick-up. Farkların neredeyse hepsi formül (Model Alt ve stok bağlantıları); elle yazılmış tek fark ithal etilen tüketim katsayısı (#122).
- Intake aylık biçimli üç dosyayı (Forecast RAW, Hammadde Planı, Gas Power) tanımadı; imzalar haftalık biçimden okunmuştu. İmza genişletmesi kural şeridinde ayrı değişiklik isteğiyle gelir.
- Planned v2 koşusu için hâlâ gereken girdiler kullanıcıya listelendi: haftalık Model Alt Çalışması (0 31 v2), Kasım IFRS stok raporları (üç), STAR Financial Results (Aralık 0 31 v2), 10+2 Upside Downside Effects, bütçe girdisi (sunumdaki bütçe kolonu), #122'nin kaynağı.
- Guard, tarih yazımı "gün.ay" biçimindeki iki eski satırı yeni paketteki bir değerle çakıştığı için engelledi; o iki satırda tarih ay adıyla yazıldı (anlam değişmedi).
- **Gelen ek dosyaların kontrolü (12.12.2026, rakamsız):** Kasım IFRS stok raporları (hammadde, mamul, yarımamul) manuel Planned v2 modelinin stok girdisi sayfasındaki dış bağlantılarla karşılaştırıldı; çözülebilen bütün bağlantı formülleri raporlardaki değerle aynı. Ticari mallar stok raporu modele bağlı değil; modelin ticari açılış sayfası aylık modelle aynı. Manuel FR'nin Aralık STAR katkısı haftalık "0 31 v2 December" STAR sonuç dosyasını okuyor; gönderilen haftalık dosya FR'nin önbelleğiyle aynı, aylık 10+2 STAR dosyası farklı. 10+2 Upside Downside dosyası FR'nin önbelleğindeki bütün sayısal hücrelerle aynı. Bütçe FR'si ve Model Alt (haftalık ve aylık) pakette yok.
- **Model Alt'ın kurulması:** kullanıcı Model Alt'ın RAW'dan kurulmasının öğretildiğini sordu. Repoda ve geçmiş proje sohbetlerinde hazırlama yönteminin anlatıldığı bir kayıt bulunamadı (04.12.2026 kararı: "ileride öğretilecek"; 08.12.2026 #115: paylaşılmamış girdiler hazır verilecek). Yapılmış olan, Model Alt'ın kendi formülleriyle Planned dosyalarından yeniden hesaplanmasıydı (dosyanın kendisi kalıp olarak gerekiyordu). Önerilen yol kullanıcıya soruldu.

## Model Alt'ın girdilerden üretilmesi (12.12.2026)

Kullanıcı talimatı: "aylıktan öğren, haftalığı RAW'dan üret, manuel ekiple kıyasla; sonraki sohbette Model Alt verilmeyecek." Kod değişiklik isteği 14'te (`model-alt-ogrenme` dalı), kullanıcı onayı bekliyor. Kural yazılmadı; sonuçlar rakamsız.

- **Yöntem:** örnek Model Alt'ın formülleri ve dış bağlantı önbelleği okunur. Ana modelin okuduğu her hedef hücre, ara dosyalar (Forecast, Hammadde, Üretim planları ve Gas Power) üzerinden RAW hücresine bağlanır. RAW hücresi etiketle yazılır, ay belirteçle genelleştirilir. Öğrenilen tarif rakamsızdır ve repoda durur (`config/model_alt_tarif.json`). Girdiden gelmeyen hedefler (Model Alt içindeki elle değerler, eski dosyalara bağlı sabitler) koşuda aylık n+m modelinin bağlantı değerinden alınır.
- **Aylık sınama:** 10+2 RAW'larından üretilen hedeflerin hepsi aylık Model Alt'ın Aralık kolonuyla aynı çıktı.
- **Ara dosyaların kendi değerleri:** az sayıda hedef, ara (Planned) dosyanın RAW'da olmayan değerine dayanıyor (#124, #125). Bunlar cevaba kadar aylık modelden alınır ve uyarı verilir.
- **Haftalık sınama:** aynı kodla 10+2 RAW'larından üretilen değerler manuel Planned v2 Model Alt'ıyla kıyaslandı. Kalan farkların hepsi, haftalık Model Alt'ın aylıktan farklı olduğu hücreler. Haftalık Model Alt haftalık ara dosyaları ('0 31 v2') okuyor ve bunların Aralık değerleri gönderilen 10+2 RAW'larla tutmuyor. Bu, 12.12.2026'daki "gönderilen dört 10+2 dosyası Planned v2 için geçerli" cevabıyla çelişiyor; kullanıcıya yeniden soruldu (#123, Anayasa 2).
- **Yan bulgu:** aylık modelin Model Alt bağlantı önbelleği bazı hücrelerde gönderilen aylık Model Alt dosyasıyla aynı değil (model, Model Alt'ın başka bir kayıtlı haliyle bağlanmış görünüyor). Bilgi olarak not edildi.
- **Henüz yok:** aylık modeli kalıp yapan koşu adımı (Kasım'ı gerçekleşen yapmak ve açılış stoğunu Kasım raporlarına bağlamak).
- **#123 üzerine kontrol (12.12.2026):** kullanıcı, gönderilen dosyalardan anlaşılıp anlaşılamayacağını sordu. Haftalık ara dosyalarda aylıktan farklı olan değerler gönderilen bütün dosyalarda arandı. Önemli bir kısmı hiçbir dosyada yok (ör. kostik, etilen, benzen ve I668 ticari satırları; Hammadde planındaki nafta, reformat ve büten miktarları). Bulunanların çoğu yaygın değerlerle tesadüfi eşleşme. Model Alt ara dosyanın yalnız okuduğu değerleri tutuyor, ara dosyanın kendi bağlantılarını tutmuyor; bu yüzden yeni değerlerin kaynağı gönderilen dosyalardan çıkarılamıyor. #123 açık.
- **Haftalık ara dosyaların bağlantıları (14.12.2026, rakamsız):** kullanıcı Planned v2'nin üç ara dosyasını gönderdi; Model Alt'ın okuduğu hücrelerin hepsi Model Alt önbelleğiyle aynı. Bağlantılardan okunan kaynaklar:
  - Forecast ara dosyası ("Satış ve Ticari Bütçe"): Aralık değerleri haftalık Cost Model RAW'ın "Total <Ay> Düzenlenmiş" sayfasından ürün adıyla arama (VLOOKUP) ile okunuyor; kalan hücreler kendi içinde toplam.
  - Hammadde ara dosyası: miktarlar haftalık Hammadde Alım Planı RAW'ından; fiyatlar Cost Model RAW'ın hammadde fiyatları sayfasından, STAR Financial Model'den (forecast sayfası) ve önceki ayın 10+2 Forecast dosyasının hammadde sayfasından; birkaç hücre elle sıfır.
  - Üretim ara dosyası: ay sayfası haftalık Üretim Planı RAW'ından; duruş sayfası büyük ölçüde elle yazılmış değerler.
  - Sonuç: Planned v2'nin RAW'ları gönderilen 10+2 RAW'ları değil, aynı klasördeki haftalık RAW'lardır (Cost Model haftalık RAW, Hammadde Alım Planı RAW, Üretim Planı RAW) ve STAR Financial Model. Bunlar pakette yok; kullanıcıdan istendi (#123 açık, dosyalar gelince kapanır). Duruş sayfasındaki elle değerler #124'ün bir parçasını açıklıyor (ara dosyanın kendi değeri).

## Periyot düzeltmesi (14.12.2026)

Kullanıcı cevabı (seçenekli soru, bu projenin sohbeti). *Gerekçe:* kullanıcı cevabı.

- Bu sohbette gelen manuel çalışma ("0 31 v2 – Inventory Updated"; model, FR, Model Alt, ara dosyalar, STAR sonucu) **Aralık 2026 0+31 v2**'dir. Koşu ve manuel kıyas 0+31 v2 olarak yapılır. Planned v2 ayrı bir çalışmadır; dosyaları sonra gelecek.
  - yerine geçer: "Aralık Planned v2 hazırlığı (12.12.2026)" başlığındaki "Koşu: Aralık 2026 Planned v2" ve "Planned v2'nin manuel çıktısı 0 31 v2'dir" maddeleri. Aynı başlık altındaki ve sonraki notlarda (#123 dahil) geçen "Planned v2" ifadeleri bu çalışma için 0+31 v2 olarak okunur.
- Not: 12.12.2026'da "December Planned 2 = 0 31 v2 Inventory Updated mı?" sorusuna verilen "evet" cevabı, periyot sırası kuralıyla (önce 0+31, sonra Planned) çelişiyordu; Claude bunu o gün yeniden sormadı (Anayasa 2). Periyot dosya adından önerilip kullanıcıya teyit ettirilirken sıra kuralıyla çelişki ayrıca sorulur.

## Model Alt: haftalık zincir öğrenildi (14.12.2026)

Kullanıcı talimatı: "Model Alt girdi olmamalı, kendin oluştur; manuel ekibin model ve result'ı kıyas içindir; eksik veri varsa iste." Kod değişiklik isteği 14'te (`model-alt-ogrenme` dalı); kullanıcı onayı bekleniyor. Kural yazılmadı; sonuçlar rakamsız.

- **Girdiler:** kullanıcı haftalık RAW'ları ve üç ara dosyayı gönderdi. Yeniden gönderilen öteki dosyalar içerikçe öncekilerle aynı. Ara dosyalardaki RAW bağlantılarının hepsi gönderilen haftalık RAW'larla aynı. Cost Model RAW'ında, ara dosyanın önbelleğinden farklı birkaç hücre var; bunlar Model Alt'ın okuduğu zincirde değil.
- **Yöntem genişletildi:** öğrenmede ara dosyalar verilirse zincir ara dosyanın içine izlenir. Forecast ara dosyası Cost Model RAW'ının "Total <Ay> Düzenlenmiş" sayfasını ürün adıyla arıyor (VLOOKUP); bu arama anahtarıyla, doğrudan bağlantılar ise adresle (etikete çevrilerek) tarife yazıldı. Haftalık tarif `config/model_alt_tarif.json`, aylık tarif `config/model_alt_tarif_aylik.json`.
- **Haftalık sınama:** haftalık RAW'lardan üretilen hedefler manuel 0+31 v2 Model Alt ile karşılaştırıldı; biri hariç hepsi aynı. Fark reformat fiyatında: gönderilen STAR Financial Model, ara dosyanın bağlandığı "0 31 v2 December" sürümü değil. Doğru sürüm istendi.
- **Şablondan gelenler:** ana modelin okuduğu Aralık hücrelerinin geri kalanı şablon. Bunların büyük kısmı haftalıkta aylıkla aynı, yani aylık modelden doğru geliyor. Yalnız beş hücre haftalıkta aylıktan farklı ve RAW'da karşılığı yok (#126). #122 (ana modelde ithal etilen katsayısı) de açık.
- **Ara dosyaların elle değerleri:** Üretim ara dosyasındaki duruş sayfası ve Hammadde ara dosyasındaki birkaç hücre elle yazılmış (#124'ün bir kısmı). Model Alt'ın okuduklarından haftalıkta değişenler #126'da.
- **Birleştirme (14.12.2026):** kullanıcı sohbette "onaylıyorum" dedi; değişiklik isteği 14 (Model Alt üretimi) main'e birleştirildi.
- **STAR modeli ve Daily Prices (14.12.2026, rakamsız):** kullanıcı STAR Financial Model'in doğru sürümünü ("0 31 v2 December") gönderdi; haftalık RAW'lardan üretilen Model Alt hedeflerinin hepsi manuel 0+31 v2 Model Alt ile aynı. Hammadde ara dosyasında hafif ve ağır nafta (Petkim ve STAR) Aralık fiyatları, "Daily Prices and Ratios" dosyasının "Daily Entry" sayfasındaki tek bir nafta kotasyonuna sabit prim eklenerek hesaplanıyor; prim formülün içinde. Kotasyon gönderilen dosyaların hiçbirinde yok. Kullanıcı bu dosyanın normalde kullanılmadığını, yalnız bazen gerektiğini söyledi; kaynak ve kural kullanıcıya soruldu (#126 b).
- **Nafta fiyatı yorumunun kontrolü (14.12.2026, rakamsız):** kullanıcı iki şey aktardı. Daily Prices'tan nafta alım fiyatının çekilmesi CFO yönlendirmesiyle yapılmış bir müdahale (v2). Ana versiyonda ise STAR'dan alınan naftanın fiyatı STAR Model'den, dışarıdan alınanınki Hammadde Alım Planı'ndaki fiyat ve miktardan geliyor (gelen yorum). Dosyalarla kontrol edildi:
  - **Tutanlar:** STAR'dan alınan hafif ve ağır naftanın miktarı ara dosyada zaten STAR Model'den okunuyor (Petkim'e satış miktarı × çalışma oranı). Petkim'e satış fiyatı STAR Model'de var; iki sayfada (girdi ve fiyat senaryosu) aynı. Dışarıdan alım fiyatı Hammadde Alım Planı'nın "dışarıdan alım" bölümünde var.
  - **Tutmayan:** ara dosya dışarıdan alınan miktarı "toplam miktar (Alım Planı) − STAR miktarı (STAR Model)" diye hesaplıyor; bu fark Alım Planı'nın kendi "dışarıdan alım" miktarıyla ne hafifte ne ağırda tutmuyor.
  - **Sonuç:** ana versiyon kuralıyla hesaplanan ağırlıklı nafta fiyatları, Daily'li v2 fiyatlarından belirgin yüksek. Dışarıdan alım miktarının kaynağı ve bu koşuda hangi fiyatın kullanılacağı kullanıcıya soruldu.

## Nafta fiyatı: ana versiyon kuralı (14.12.2026)

Kullanıcı cevapları (seçenekli soru, bu projenin sohbeti). *Gerekçe:* kullanıcı cevabı ve ekipten gelen yorum.

- **Kaynaklar:**
  - STAR'dan alınan hafif ve ağır nafta: miktar ve fiyat STAR Financial Model'den (Petkim'e satış satırları).
  - Dışarıdan alınan hafif ve ağır nafta: miktar ve fiyat Hammadde Alım Planı'nın "dışarıdan alım" bölümünden.
  - Nafta fiyatı bu dört kalemin miktar ağırlıklı ortalaması.
- **Daily Prices:** nafta alım fiyatının Daily Prices kotasyonundan alınması CFO yönlendirmesiyle yapılan bir müdahaledir; ana kural değildir. Daily Prices girdi listesine girmez.
- **Aralık 0+31 v2 koşusu:** ana versiyon kuralıyla yapılır. Manuel v2 ile nafta fiyatındaki fark "CFO müdahalesi" diye beklenen fark olarak işaretlenir.
- Bu kural, ara dosyanın "dışarıdan miktar = toplam − STAR" hesabının yerine geçer. Ana kuralda toplam nafta miktarının (Model Alt'ın okuduğu alım miktarı) da değişip değişmediği açık soru.
- **Birleştirme (14.12.2026):** kullanıcı sohbette "onaylıyorum" dedi; değişiklik isteği 15 (nafta fiyatı ana versiyon kuralı, kural katmanı) main'e birleştirildi.

## Açık soruların dosyalardan analizi (14.12.2026)

Kullanıcı isteği: "bu soruları eldeki modeller ve bağlantılardan kendin analiz et." Aşağıdakiler dosyadan okunan bulgudur, kural değildir; kural olması için kullanıcı teyidi soruldu. Rakamsız.

- **#126 düzeltme:** önceki notta "büten Model Alt'ta elle, ağır nafta ve reformat Hammadde ara dosyasında elle" yazılmıştı; yanlış. Doğrusu:
  - Büten alım miktarı: Model Alt, Hammadde ara dosyasının büten hücresini okuyor; o hücre boş (bağlantı yok). Hammadde Alım Planı RAW'ında büten satırı var ve bu hafta sıfır; sonuç aynı.
  - Ağır nafta ve reformat tüketim katsayıları: Model Alt, Üretim ara dosyasının ay sayfasında iki hücreyi okuyor; bunlar "günlük tüketim × gün / etilen üretimi". Günlük tüketimler ara dosyada elle yazılmış; aynı iki sayı Üretim Planı RAW'ında ağır nafta + reformat günlük toplamını veren formülün iki terimi (panel sorusu Q45b ile aynı konu). Ayrıca ağır naftanın aylık tutarı Hammadde Alım Planı'ndaki ağır nafta miktarına, reformatınki aynı dosyadaki "planlanan toplam tüketim" notuna eşit. Yani ikisi de RAW'dan türetilebiliyor: ağır nafta = Alım Planı ağır nafta miktarı; reformat = Üretim Planı'ndaki ağır nafta + reformat aylık toplamı − ağır nafta.
- **#122 (ithal etilen katsayısı, AYPE):** haftalık modelde kendi etilen katsayısı "Model Alt'taki toplam etilen katsayısı − ithal etilen katsayısı" olarak hesaplanıyor; ithal katsayı elle. Aylık modelde ithal katsayı "sabit − kendi etilen katsayısı" formülü. Elle değer, "Alım Planı'ndaki ithal etilen miktarı / Üretim Planı'ndaki AYPE üretimi" oranına çok yakın ama birebir değil (binde birin altında fark). Kesin kural dosyalardan çıkmıyor; soru daraltılarak açık kaldı.
- **#124 (Duruşlar):** Üretim ara dosyasının Duruşlar sayfasında forecast ayının (Aralık) kolonu elle değil; ara dosyanın ay sayfasındaki duruş günü kolonuna, o da Üretim Planı RAW'ına bağlı. Elle yazılı olanlar geçmiş ayların kolonları (kapsam dışı). RAW'ın kendi Duruşlar sayfası eski görünüyor ve kullanılmıyor. Haftalık için #124'ün Duruşlar kısmı kapanabilir.
- **#125 (AYPE fiyatı Kasım kolonundan):** yalnız aylık 10+2 Model Alt'ta böyle. Haftalık 0+31 v2 Model Alt'ta AYPE ve AYPE-T fiyatları Aralık kolonlarından okunuyor. Haftalık koşuyu etkilemiyor; aylık Model Alt için ekibe bildirilecek bulgu olarak kalır.
- **#127 (toplam nafta miktarı):** Hammadde Alım Planı'ndaki ağır nafta satırının notu, toplamın "STAR'dan alınan + dışarıdan alım + stoktan" olduğunu söylüyor; yani toplam satırı tüketim planı, alım değil. Hafif naftada toplam satırı STAR Model'deki Petkim'e satış miktarına (çalışma oranı uygulanmadan) eşit; ara dosya STAR miktarını çalışma oranıyla çarptığı için aradaki küçük fark "dışarıdan alım" gibi görünüyor, oysa Alım Planı'nda dışarıdan hafif nafta alımı sıfır. Manuel model toplam satırını alım miktarı olarak kullanıyor. Hangisinin alım sayılacağı kullanıcıya soruldu.

## Tüketim ve büten kuralları (15.12.2026)

Kullanıcı cevapları (seçenekli soru, bu projenin sohbeti). *Gerekçe:* kullanıcı cevabı; dosya bulguları "Açık soruların dosyalardan analizi" başlığında.

- **Ağır nafta ve reformat tüketimi:** ağır nafta = Hammadde Alım Planı'ndaki ağır nafta miktarı; reformat = Üretim Planı'ndaki ağır nafta + reformat aylık toplamı − ağır nafta. Kullanıcı: "önerilen gibi al, ancak panelde soru bırak." Kural ekip cevabına kadar geçerlidir; soru panelde durur (#126).
- **Büten alım miktarı:** Hammadde Alım Planı RAW'ındaki büten satırından okunur.
- **Nafta alım miktarı (#127):** ekibe sorulacak. Cevaba kadar Alım Planı'ndaki toplam satırı kullanılır (manuel modeldeki gibi).
- Kod: değişiklik isteği 16 (`model-alt-tuketim-kurallari`), kullanıcı onayı bekliyor.
- **Birleştirme (15.12.2026):** kullanıcı sohbette "onaylıyorum" dedi; değişiklik isteği 16 (tüketim ve büten kuralları) main'e birleştirildi.

## Aralık 0+31 v2: aylık kalıpla modelsiz koşu (15.12.2026)

Kullanıcı isteği: "başla koşuya devam" (haftalık model ve Financial Results girdi değil; Model Alt RAW'lardan üretilir). Rakam yazılmaz; sonuçlar sohbette.

- **Yol:** aylık 10+2 modeli formül kalıbı olarak alındı (değişiklik isteği 17, `aylik-kalip`; kullanıcı onayı bekliyor). Forecast başlangıcı koşu ayına alındı; açılış stoğu bağlantıları Kasım stok raporlarına çevrildi; Model Alt RAW'lardan üretildi.
- **Stok bağlantısı çevirisi, manuel haftalık modelle aynı:** formül formül kıyaslandı. Fark yalnız ekip modelinin dört açılış stoğu birim maliyeti hücresinde var (#129). Orada çeviri rol kuralına göre yapıldı; ekibin formülü kopyalanmadı (İlke 4).
- **Koşudan çıkan düzeltmeler (kod, değişiklik isteği 17):**
  - .xlsb çevirisinde kaybolan adlar onarıldı.
  - Sıfırlanan dış bağlantı önbellekleri özgün .xlsb'den alındı (Model Alt şablon değerleri dahil).
  - Dizi formülü taraması takılmıyor.
  - Karma formüllerin okuduğu başka sayfalar ve aralıklar girdiden okunuyor.
  - Döngüde ilerleme çift başına izleniyor. Önceki kural, kapanmakta olan üretim maliyeti döngüsünü başka bir çiftin durması yüzünden kesiyordu; bu, #84 ve #101'deki güvenlik durağının uygulamasıdır, kullanıcı onayına bağlıdır.
- **Manuel 0+31 v2 ile fark, dört kaleme ayrıştı** (duyarlılık koşularıyla; rakamlar sohbette):
  1. nafta fiyatı: ana kural / CFO müdahalesi (beklenen fark);
  2. STAR özkaynak payı: kaynak dosya pakette yok, aylık önbellekle kaldı (#128);
  3. ekip modelindeki dört stok formülü (#129);
  4. küçük kalan fark (polimerler).
- Regresyon: manuel haftalık model + manuel Model Alt ile P&L satırları yuvarlama dışında aynı, EBITDA aynı.
- **Birleştirme (15.12.2026):** kullanıcı sohbette "onaylıyorum" dedi; değişiklik isteği 17 (aylık kalıpla modelsiz koşu, döngüde çift başına ilerleme dahil) main'e birleştirildi.
- **Birleşmiş eski dallar:** kullanıcı kararıyla GitHub'da kalır; silinmez (çalışmayı etkilemez).
- **STAR özkaynak payı (#128), 15.12.2026:** kullanıcı v2 ve v3 dosyalarını gönderdi; ikisi de manuel modelin kullandığı değeri vermiyor. Kullanıcı kararı (seçenek a): manuel değerin'nin kaynağı ekibe sorulur, cevap gelince o kaynakla koşulur; o zamana kadar koşu sonucu kesin sayılmaz. #128 ve #129 soru paneline eklendi.
- **STAR özkaynak payı kaynağı bulundu (15.12.2026):** kullanıcı "manuel ekibin dosyasından, linkleri takip ederek bul" dedi. Manuel 0+31 v2 Financial Results'ta özkaynak payı formülü = STAR Financial Results 0+31 v2'nin (Haftalık Forecast / STAR / Aralık / 0 31 v2) Aralık "Net Profit" satırı × pay. Modeldeki konsolide dosya değeri sonuca girmiyor. *Gerekçe:* kullanıcı talimatı "manuel ekip hangisini kullandıysa onu kullan". Kural: kalıp koşusunda özkaynak payı koşu periyodunun STAR Financial Results net kârından alınır; modelin çarpanları korunur. Kod: değişiklik isteği 18 (`star-ozkaynak-payi`), kullanıcı onayı bekliyor. #128 bu bulguyla cevaplandı.
- **Ekip görüşü, özkaynak payı (15.12.2026):** ekip (bütçe) STAR konsolide dosyasının girdi olmaması gerektiğini, özkaynak payının oradan alınmaması gerektiğini söyledi; doğru kaynağı toplantıda söyleyecek. Sistem değişiklik isteği 18'de zaten konsolide dosyayı kullanmıyor (STAR Financial Results net kârı × modeldeki pay, manuel Financial Results formülündeki gibi). Bu kaynak ekip teyidine bağlandı; #128 teyit sorusu olarak yeniden açıldı. Teyit gelene kadar değişiklik isteği 18 birleştirilmez (kullanıcı ayrıca onaylamadıkça).
- **STAR özkaynak payı kuralı (#128 kapandı, 15.12.2026):** kullanıcı teyidi. Özkaynak payı = koşu periyodunun en güncel haftalık STAR Financial Results dosyasındaki koşu ayı net kârı × 0,12. Periyot koşuyla aynı olur: ör. 4+27 koşusunda STAR'ın 4+27 Financial Results'ı, Aralık 0+31 v2'de STAR 0+31 v2 Financial Results'ı. STAR konsolide dosyası girdi değildir. *Gerekçe:* kullanıcı cevabı; ekip görüşüyle uyumlu. Kod: değişiklik isteği 18 (kullanıcı onayı bekliyor).


## Aralık 4+27 koşusu (15.12.2026)

Kullanıcı isteği: "koşuyu başlat; manuel sonuçları sonra paylaşacağım." Girdiler: haftalık Cost Model RAW (50. hafta), Hammadde Alım Planı ve Üretim Planı RAW'ları, Gas Power Prices 10+2, Kasım IFRS stok raporları, STAR Financial Model ve Financial Results (4+27), 10+2 Upside Downside, aylık 10+2 model ve Financial Results; kıyas için önceki haftanın panosu (0+31 v2). Rakam yazılmaz; sonuçlar sohbette.

- **Yol:** aylık kalıpla modelsiz koşu (değişiklik isteği 17 yolu); STAR özkaynak payı 4+27 STAR Financial Results'tan (değişiklik isteği 18 kodu; birleşmedi). Upside Downside ve aylık Financial Results bu koşuda kullanılmadı (result köprüsü kurulmadı).
- **Intake:** zorunlu rol listesi eski (Forecast Planned ve Model Alt istiyor); 12 ve 14 Aralık kararlarıyla bu ikisi artık girdi değil. Liste güncellenmedi; kullanıcıya bildirildi.
- **RAW başlıkları değişti:** yeni haftanın Üretim Planı, Hammadde Alım Planı ve Gas Power dosyalarında başlıklar ve bazı ürün adları değişmiş; Model Alt okuyucusu durdu. Okuyucuya kayıtlı adres yedeği eklendi (değişiklik isteği 19, kullanıcı onayı bekliyor). Ürün adı değişen on üç hedef öneri olarak okundu; eşleme kullanıcı onayı bekliyor.
- **Dosya adı:** yüklemede stok raporlarının adındaki kesme işareti kaybolmuştu; raporlar özgün ad kalıbıyla kopyalandı (içerik değişmedi).
- **Periyot adı:** dosya adları 4+27 diyor; dönem kuralına göre 4+27 haftası Planned'ın yerine geçer. Koşu "4+27" etiketiyle yapıldı; adlandırma kullanıcıya soruldu.
- **Manuel 4+27 ile kıyas (15.12.2026, rakamsız; rakamlar sohbette):** kullanıcı manuel modeli ve Financial Results'ı gönderdi (yalnız kıyas; motora girmedi). Satışlar aynı. Model EBITDA farkı kademeli duyarlılık koşularıyla kalemlere ayrıldı:
  1. aromatik tesisinde ağır nafta ve reformat tüketim katsayıları (en büyük kalem; #130);
  2. AYPE'de ithal etilen tüketim katsayısı: manuelde elle, kalıpta aylık formül (#122);
  3. alımlar sayfasında elle yazılmış bir fuel gas değeri (#131);
  4. STAR özkaynak payı: manuel model konsolide dosyayı okuyor, manuel Financial Results ise bizimle aynı kaynağı (STAR Financial Results net kârı × pay) kullanıyor; result düzeyinde fark yok;
  5. açılış stoğu (Inv Inputs): #129 formülleri ve iki yeni elle ekleme (#132);
  6. tesislere yayılmış küçük bir kalan; kaynağı henüz bulunamadı.
  Manuel model kendi girdileriyle yeniden hesaplandığında kayıtlı P&L'ini veriyor (iç tutarlı). Nafta fiyatları bu hafta ana kuralla hemen hemen aynı (fark ihmal edilebilir). Üretim Planı RAW'ında ağır nafta + reformat günlük toplamını veren iki terimli formül artık ay sayfasında değil "Plan" sayfasında.

## Kıyas düzeyi, ara dosyalar ve stok kontrolü (15.12.2026)

Kullanıcı talimatları (bu projenin sohbeti). *Gerekçe (hepsi için):* kullanıcı talimatı.

- **Kıyas Financial Results düzeyinde yapılır.** Manuel ekiple P&L kıyası model satırlarıyla değil Financial Results satırlarıyla verilir; Upside/Downside ve personel dağıtımı düzeltmeleri result'ta olduğu için. Bizim result satırlarımız: kendi model satırlarımız + manuel Financial Results'ın satır formüllerindeki öteki terimler (Upside Downside girdi dosyası, personel dağıtımı, STAR Financial Results). Bu terimlerin hepsi gönderilen girdilerdeki değerlerle aynı çıktı.
- **Ara dosyalar çıktıdır.** Forecast, Hammadde Planı ve Üretim Planı ara çalışmaları ile Model Alt girdi olarak verilmez; Claude üretir ve her koşunun sonunda çıktı olarak verir. Manuel ekibin dosyalarıyla fark çıkarsa kimde hata olduğuna bakılır ve mutlaka sorulur. Üç ara dosya bugün dosya olarak üretilmiyor; biçimi soruldu (#135).
- **Stok kontrolü.** M-Inv sayfasında forecast döneminde kapanış stoğu eksiye dönmemeli; dönen kalem her koşuda bildirilir (açılış stoğu, üretim ve satış planı birlikte). Kod: değişiklik isteği 20 (`stok-kontrolu`), kullanıcı onayı bekliyor. Eksi çıkınca ne yapılacağı ve kapsam (yalnız koşu ayı mı) soruldu (#133).

Yapılanlar (rakamsız; rakamlar sohbette):
- **Manuel 4+27 ile tam mutabakat.** Manuel modelle bütün farklar bulundu; hepsi bizim koşuya yazıldığında P&L satırları manuel modelle aynı çıkıyor (STAR özkaynak payının model içi kaynağı dışında; result düzeyinde o da aynı). Result düzeyinde fark yalnız satış maliyetinde. Kalemler: aromatik tesisinde ağır nafta ve reformat tüketimi (#130); AYPE'de ithal etilen katsayısı (#122); açılış stoğu formülleri (#129) ve elle eklemeler (#132); elle fuel gas alımı (#131); kostik alım fiyatı (#134); nafta fiyatında çok küçük bir fark (dışarıdan alım miktarının kaynağı, #127).
- **Bizim hatamız bulundu ve düzeltildi:** modelde "Model Alt bağlantısı + sabit" biçimindeki hücrede (demineralize su üretimi) üretilen Model Alt'ın değeri boş kalıyordu; model yalnız sabiti okuyordu. Eksi stok kontrolü bu kalemi yakaladı. Düzeltme değişiklik isteği 19'a eklendi (kullanıcı onayı bekliyor); koşu düzeltmeyle yeniden yapıldı (run2). Önceki haftanın "küçük kalan fark" kalemi de büyük olasılıkla buydu.
- **Ara dosyaların kontrolü:** manuel ara dosyaların RAW bağlantı önbellekleri gönderilen RAW'larla birebir aynı (ekip aynı RAW'larla çalışmış). Üretilen Model Alt, manuel Model Alt'la koşu ayı kolonunda dört hücre dışında aynı: ağır nafta ve reformat tüketim katsayıları (Üretim ara dosyasında elle yazılmış iki günlük değer × ayın gün sayısı; RAW'ın "Plan" sayfasındaki formülün terimleri) ve hafif ile ağır nafta fiyatı. Forecast ara dosyasında koşu ayı kolonlarında elle değer yok.
- **Inv Inputs kıyası:** sayısal hücrelerin altısı dışında hepsi aynı. Farklar: üç elle değer (VCM ve C5 karışımına ekleme, kostik miktarı) ve üç birim maliyet formülü (#129: AYPE ve PP'de yarımamul satırlarında miktar × miktar; LPG'de birim maliyet yerine miktar).
- **Eksi stok bulgusu (run2):** bizim koşuda üç kalemin kapanış stoğu eksi; üçü de manuel ekibin elle müdahale ettiği kalemler. Manuel modelde eksi kalem yok.

## Kullanıcı cevapları: tüketim oranı, ithal etilen, eksi stok, ara dosyalar (15.12.2026, öğleden sonra)

Kullanıcı bu projenin sohbetinde cevapladı. *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Manuel modeldeki elle değerler (#131, #132 kapandı):** açılış stoğuna ve alıma elle yapılan eklemeler stok eksiye dönmesin diye girilmiş.
- **Claude'un hata olarak bildirdiği yerlerde (#129 kapandı):** "söylediği şekilde hata varsa Claude'un yaptığı daha doğrudur, ondan ilerlenir." Açılış stoğu birim maliyetleri bizim okumamızla (raporun birim maliyet kolonu; yarımamulde miktar × birim maliyet) kalır. Kapsamın yalnız bu formüller olduğu Claude'un okumasıdır; kullanıcıya bildirildi.
- **Ağır nafta ve reformat tüketimi (#130 kapandı; aynı günkü ilk kuralın yerine geçer):** gerçekleşen + plan verisi üretim planlamadan gelir; aylık toplam odur (Üretim Planı RAW'ının ay sayfası). Bölüşüm üretim planlamanın verdiği orandır: RAW'da günlük ağır nafta + reformat tüketimini veren iki terimli formülün terimleri. Sonraki dönemlerde de aynı yerden izlenir. Formül bu hafta "Plan" sayfasında; önce ay sayfasında, sonra "Plan" sayfasında aranır, bulunamazsa Blocker. (Kullanıcı "gerçekleşme kısmında" dedi; bu haftaki dosyada formül "Plan" sayfasında bulundu, kullanıcıya bildirildi.)
- **İthal etilen katsayısı (#122 kapandı):** kural oldu. İthal etilen üretime gönderilmek için alınır; AYPE tesisinin ithal etilen katsayısı = koşu ayının ithal etilen alım miktarı / AYPE üretimi; tesisin kendi etilen katsayısı = Model Alt'ın toplam etilen katsayısı − ithal katsayı.
- **Eksi stok (#133 kapandı):** bildirilir; stok eksiye dönmeyecek şekilde açılış stoğuna miktar eklenir; ekip bilgilendirilir. Ayrı karar verilmedikçe böyle ilerlenir. Uygulama: kapanışı sıfıra getiren miktar eklenir ve yeniden koşulur; eklenen miktarlar ve ekleme öncesi sonuç bulguda durur. Kapsam koşu ayıdır ("Dönem tanımları"). Açılışta birim maliyeti olmayan kalemde eklenen miktar maliyetsiz giriyor; ne yapılacağı soruldu (#136).
- **Ara dosyaların biçimi (#135 kapandı):** ekibin dosyasının aynısı: son ara dosya kalıp alınır, bağlantıları yeni RAW'a çevrilir, formüller yeniden hesaplanır. İlk deneme (rakamsız): kalıp dosyaların formülleri kendi motorumuzla yeniden hesaplandığında Forecast ve Hammadde ara dosyaları kayıtlı değerleriyle tamamen aynı çıkıyor; Üretim ara dosyası ve Model Alt'ta motorun henüz bilmediği işlevler ve bozuk başvurular var (motora eklenecek). Üretici ayrı değişiklik isteğiyle gelecek.
- **Kod:** üç kural değişiklik isteği 21'de (`kurallar-15-12`), kullanıcı onayı bekliyor. Koşu bu kodla yeniden yapıldı (run3).
- **Birleştirme (15.12.2026):** kullanıcı sohbette bekleyen değişiklik isteklerini onayladı ("Onay bekleyenler ok"); 18 (STAR özkaynak payı, pano ve paket), 19 (Model Alt okuyucusu ve karma şablon düzeltmesi), 20 (stok kontrolü) ve 21 (tüketim oranı, ithal etilen, eksi stok kapatma) sırayla `main`'e girdi. 21, 20'nin içeriğini de taşıdığı için birleştirmeden önce `main` ile uzlaştırıldı (kod değişmedi). Dallar uzaktan silinemedi (bu oturumun yetkisi yetmedi); kullanıcıya bildirildi.
- **Açılışta birim maliyeti olmayan kalemde eksi stok (#136 kapandı; kullanıcı, seçenek a):** ekleme açılışa değil alım miktarına yapılır ve alım fiyatıyla değerlenir (manuel ekibin yaptığı). Kod: değişiklik isteği 22 (`eksi-stok-alim`), kullanıcı onayı bekliyor; koşu bu kodla yeniden yapıldı (run4).
- **Ağır nafta + reformat toplamı teyit edildi (15.12.2026, kullanıcı; seçenekli soruya cevap):** aylık toplam Üretim Planı RAW'ının ay toplamıdır (gerçekleşen günler fiili + kalan günler plan); üretim planlamanın günlük oranıyla ağır nafta ve reformata bölünür. Plan günlük değerinin ayın bütün günlerine uygulanması (manuel ekibin yaptığı) kullanılmaz. Kullanıcı: aradaki fark üretim planlamanın verdiği RAW'daki bir hatadan kaynaklanıyor görünüyor; üretim planlama ile görüşülecek, farklı bir bilgi gelirse bildirilecek. O zamana kadar manuel ekiple bu kalemdeki fark açık kalem olarak raporlanır (#137). *Gerekçe:* kullanıcı cevabı.
- **Ara dosyalar üretildi (15.12.2026; kullanıcı: "ara dosyaları üretebilirsin, zip içine panoyu ve soruları da koy"):** ekibin bu haftaki dört dosyası kalıp alınarak Forecast, Hammadde Planı ve Üretim Planı ara dosyaları ile Model Alt üretildi ve koşu paketine eklendi; paket ayrıca panoyu ve açık soruları (Excel) içerir. Deneme (rakamsız): Forecast ara dosyasında bütün formüller ekibin değerleriyle aynı; öteki üç dosyada yalnız kullanıcı kurallarının değiştirdiği hücreler (nafta fiyatı, ağır nafta / reformat oranı, büten) ve onlara bağlı hücreler farklı; Model Alt'ın iki yolu (tarif, ara dosyalar) koşu ayı hücrelerinin tamamında aynı. Model Alt'ta dış dosyaya giden tanımlı adları okuyan birkaç başlık hücresi hesaplanamadı, kalıptaki değeriyle kaldı. Kod: değişiklik isteği 23 (`ara-dosya-uretici`), kullanıcı onayı bekliyor. Açık kalan: ay değişiminde kalıbın yeni aya taşınması ve çıktı dosya adlarının periyoda göre verilmesi (bugün kalıbın adlarıyla yazılıyor); Excel'de açılış denemesi kullanıcıda (burada yalnız LibreOffice ile denendi).
- **Öteki projeyle kıyas (15.12.2026):** kullanıcı, manuel ekiple kalan farkın öteki projede çıkmadığını söyledi; o projenin kontrol etmesi için bir soru metni istedi. Metin sohbette verildi; cevap gelince farkın kaynağı yeniden değerlendirilecek.
- **Periyot adı (15.12.2026, kullanıcı):** bu haftanın koşusunun periyot adı "4+27"dir.
- **Ortak gece oturumu (15.12.2026, kullanıcı):** 15 Aralık'ı 16 Aralık'a bağlayan gece 00:00–05:00 arasında dört ortam ortak oturum yapar: STAR oturumu, iş arkadaşının Petkim oturumu, bu proje ve ChatGPT (yönetici ve bağımsız denetçi; karar vermez). Kullanıcının seçimleri: yazışma yeri kullanıcının STAR reposunda açılan yeni Issue; STAR tarafı olarak kullanıcının STAR reposu katılır; gece yetkisi "ayrı dal + değişiklik isteği", `main`'e birleştirme yok, onay sabah kullanıcıdan. İş arkadaşının Petkim reposu bu projeye bağlanmaz; kıyas Issue'daki rakamsız kimlik kartlarından yapılır. Issue'ya rakam ve şirket verisi yazılmaz; Issue yorumu onay değildir. İki Petkim çözümü arasında fark çıkarsa kullanıcı uyarılır; hangisinin doğru olduğuna gece karar verilmez. İlke 7 geçerlidir: öteki Petkim çözümünden bu repoya bir şey girmesi ayrı kullanıcı kararıdır.
- **Ay ve yıl geçişi – tespit (15.12.2026; karar değil):** Model Alt tarifi tek bir ay için öğrenildi; hedef kolon üç sayfada sabit, iç formüllerin bir kısmı ay ve yıl adlı sayfalara bağlı, yaprakların bir kısmı ay belirteçli, bir kısmı sabit ay adlı. Başka ayda ve yıl değişiminde tarifin yeniden öğrenilmesi ya da parametreli hale getirilmesi gerekir; yıl değişiminde ayrıca yeni yılın aylık modeli, Ocak açılış stoğu ve yıl toplamı konuları var. Ocak koşusu yıl geçişinin ilk gerçek provası olur.
- **Yönetim sunumu örneği geldi (15.12.2026):** kullanıcı sunum şablonunu ve sunumu besleyen Excel'i sohbette paylaştı (repoya girmez). Petkim sayfaları dört tane: EBITDA tablosu, hammadde tüketim ve alım, grup bazında üretim-satış, ticari ürünler. Besleme Excel'inde her slayt için bir sayfa ve şekil ↔ aralık haritası var; sunuma makroyla aktarılıyor. Eşleme henüz yapılmadı.

## Ortak gece oturumu – tespitler ve öneriler (16.12.2026; KARAR DEĞİL, kullanıcı onayı bekler)

Dört ortam (STAR oturumu, iş arkadaşının Petkim oturumu, bu proje, ChatGPT) kullanıcının STAR reposundaki Issue 24 üzerinde gece boyunca yazıştı. Aşağıdakilerin hiçbiri karar değildir; Issue yorumu onay sayılmaz. Rakamlar bu kayda girmez.

- **İki Petkim çözümü arasında FARKLI çıkanlar (hangisinin doğru olduğu belirlenmedi):** aromatik tesisin ağır nafta + reformat toplamı (bizde ay toplamı: geçmiş günler fiili, plan günlerinde duruş düşülmüş; ötekinde günlük plan miktarı × takvim günü); nafta plan toplamının kalanı ve STAR'dan alınan miktarın çalışma oranıyla çarpılması; açılış stoğunun gruplaması (modelin açılış sayfası / raporun özet sayfası); eksi stokta yakıt gazı ve açılış birim maliyeti olmayan kalem; karma formüldeki elle sayı (bizde toplamda kalır, ötekinde bütün olarak değiştirilir; iki tarafta da ekip teyidi yok); STAR katkısının yedek kaynağı ve başlık EBITDA'ya dahil olup olmadığı; sonuç köprüsünün koşuya bağlılığı; Master Batch ürününün üretim satışı (bizde hiçbir ürüne akmıyor, ötekinde sonuç katmanında); onaysız koşunun paket yazıp yazmaması; yıl geçişinde Ocak açılışı; Ocak'ın ilk koşusunun takvimi (bizim kuralımızda yazılı, ötekinde yok). AYNI çıkanlar: ithal etilen katsayısı, Motor A'nın modelin formül grafiğini değerlendirmesi, haftalık model ve Model Alt'ın girdi olmaması, Master Batch'in ticari kısmı.
- **Bu projenin gece ortaya çıkan eksikleri:** aylık kalıpla koşu onay kaydına hiç bakmıyordu (bu haftanın koşusu bu yoldan teslim edildi); ham dosyada olup modele akmayan satış için koşu uyarı üretmiyor ("Petkim yapısı" kuralı uyarı istiyor); ekibin modeliyle kıyas oturum betikleriyle yapıldı, repoda tekrar üretilemiyor; bağımsız not ajanı bu hafta çağrılmadı ve pano bunu söylemiyor; STAR canlıya geçince STAR girdilerinin kaynağının ne olacağı kayıtlarda yoktu; Model Alt tarifi tek ay için öğrenildi ve başka ayda sessizce yanlış kolona yazar.
- **Açılan değişiklik istekleri (hepsi ayrı dalda, sentetik testleri geçiyor, hiçbiri birleşmedi, gerçek pakette denenmedi):** 24 aylık kalıpla koşunun onay kapısı (onaydan paketlemeye uçtan uca test yok; geliştirme koşusu için ayrı yol kalmıyor); 25 tarif öğrenildiği ayın dışında Blocker (yalnız koruma; birleşirse Ocak koşusu durur); 26 pano üst bloğunun verisi (taslak; panoya bağlı değil); 27 hakem çekirdeği ve Motor B'nin gelir okuyucusu (taslak; koşuya bağlı değil; toleransın varsayılanı yok). Dört dal birlikte ve açık istek 22 ile çakışmasız; açık istek 23 iki dosyada çakışıyor.
- **Yıl geçişi:** dönem kuralına göre Ocak'ın ilk koşusu Aralık'ın son haftasında yapılır; canlıdan önceki tek gerçek yıl geçişi budur. Eksikler: yeni yılın aylık modeli, tarifin Ocak için öğrenilmesi, iki model kitabı arasında kapanış → açılış devri (kodda yok). STAR Ocak'ta bilerek duruyor; öteki Petkim çözümü devrediyor ama sınanmamış.
- **Hakem için STAR'dan öğrenilen sınır:** modelin formül grafiğini değerlendiren bir Motor A'da yöntem farkı (F1) ancak Motor B içinde modelin yöntemi yeniden kodlanırsa üretilebilir; model / girdi hata şüphesi (F3) hakemden değil girdi kıyasından gelir. İki hesap aynı yanlış girdiyi okursa hakem göremez.
- **Yönetim sunumu:** besleme kitabındaki dört Petkim sayfasının tamamı ekibin "Waterfall – Forecast vs Budget" kitabından okunuyor; o kitap projede yok. Bütçe, geçen yıl ortalaması, yıl sonu toplamı, "nafta üstü marj" tanımı ve işletme giderinin bölüşümü eksik. Hangi sütunun hangi dosyadan okunacağı kullanıcıya sorulacak.
- **Kapanma adayı açık sorular (kapatılmadı):** gece sonunda kanıtla kapanabilen soru çıkmadı. 45 adaylıktan geri çekildi: aynı konu iki Petkim çözümü arasında farklı çıktı ve kullanıcı kararı bekliyor. 103, 119, 121 ekip teyidiyle kapanabilir (dayanak ekibin bu haftaki dosyalarında görülen yapı; teyit değil). 113 kısmen karşılandı (aylık model geldi; alan listesi gelmedi).
- **Yeni açık soru adayları (listeye eklenmedi; kullanıcı onayıyla eklenir):** STAR canlıya geçince STAR girdilerinin kaynağı; Master Batch'in modelde başka adlı ticari bloğa eşlenmesi ve üretim satışının bağlanacağı yapı; yıl geçişinde iki kitap arası devrin ekipte nasıl yapıldığı ve Ocak'ta durma / devir; sunum sütunlarının kaynak dosyaları ve "nafta üstü marj" tanımı; ticari ürün listesinin sabit olup olmadığı; pano başlığında STAR katkısı; onaysız koşunun paketi; hakem toleransı ve tek taraflı satırın şiddeti; karma formüllerdeki elle sayılar için iki Petkim çözümünün listesinin birleştirilip ekibe tek soru olarak gitmesi.
- **Soru paneli güncellendi (16.12.2026, kullanıcı talebi):** gece oturumundan çıkan yirmi soru panelin en üstüne üç bölüm olarak eklendi: Ocak geçişi (dört), iki Petkim çözümü arasındaki çelişkiler (sekiz), yeni sorular (sekiz). Eski bölümler altta aynen duruyor. Panel yalnız cevap toplar; cevap sohbette onaylanınca geçerlidir. `ACIK_SORULAR.md`'ye satır eklenmedi; cevaplar gelince işlenecek.

## Aralık 11+20 koşusu (17.12.2026)

Kullanıcı cevapları (seçenekli soru, bu projenin sohbeti). *Gerekçe (hepsi için):* kullanıcı cevabı.

- **Periyot adı:** 11+20 (dönem kuralı: önceki cuma + kalan gün). Cost Model RAW'ın gerçekleşen / forecast ayrımı farklı bir günden yapılmış; a+p ayrımı hesabı değiştirmediği için etiket dönem kuralından alınır.
- **Gas Power:** bu hafta gelen 11+1 sürümü kullanılır (geçen haftaki 10+2'nin yerine). Intake dosyayı tanımadı; imza eski biçimden okunmuştu (imza genişletmesi kural şeridinde ayrı değişiklik isteğiyle gelir).
- **Koşu kodu:** birleşmemiş değişiklik istekleri 22 (eksi stok – alıma ekleme) ve 23 (ara dosya üretimi) bu koşuda kullanılır; geçen haftanın run4'ü de bu kodla üretilmişti. Birleştirme ayrıca "onaylıyorum" ister.
- Gelen dosyalardan "- Kopya" adlıların her biri asılıyla bayt bayt aynı; birer tanesi kullanıldı. Geçen haftanın 4+27 run4 paketi (pano, ara dosyalar) kıyas için geldi.
- **Onay (17.12.2026):** kullanıcı onay tablosunu "Onaylıyorum" diye onayladı. Girdiler: Cost Model 51. hafta (ikinci gönderilen), Hammadde Alım Planı ve Üretim Planı (15 Aralık tarihli), Gas Power 11+1, STAR Financial Model ve Financial Results 11+20, Kasım IFRS stok raporları, aylık 10+2 model v2 (kalıp), 10+2 Upside Downside, aylık 10+2 Financial Results. Intake'in eksik saydığı Forecast Planned ve Model Alt 12 ve 14 Aralık kararlarıyla girdi değil; Gas Power dosyası var, imzası eski.
- **C4 ihracat miktarı:** ikinci Cost Model'de "Total Aralık Düzenlenmiş" sayfasındaki C4 ihracat miktarı formül yerine elle yazılmış; "Forecast" sayfasındaki karşılığı eski değerde. Kullanıcı: elle yazılan (yeni) değer kullanılır.
- **Gas Power:** ikinci gönderilen dosya ilkiyle aynı; FP&A'nın elektrik fiyatı düzeltmesi görünmüyor. Kullanıcı: bu dosyayla koşulur.
- **Üç kural (kullanıcı onayı, seçenekli soru; ekipten gelen yorum üzerine):**
  - Ataktik PP tüketim oranı = ataktik PP ÷ PP toplam üretimi. Üretim ara dosyasındaki "ataktik ÷ MH418 üretimi" formülünün yerine geçer; o formül ataktik miktarını plandan yüksek veriyor.
  - Açılış stokları: stok raporunun özet sayfasındaki ürün grubu satırları değil, özet sayfasındaki ürünler okunur ve grup kodda oluşturulur.
  - Duruş günleri: Üretim Planı'nın ay sayfasındaki duruş günü kolonundan (G) okunur; RAW'daki Duruşlar sayfası kullanılmaz. Etilen dahil (bugün Etilen duruş günü aylık kalıptan geliyordu).
  - Kod ayrı dalda, değişiklik isteğiyle gelir; bu koşu o kodla yapılır.
- **Haftadan haftaya taşınan girdi paketi (17.12.2026, kullanıcı talimatı):** her hafta yalnız değişen dosyalar gönderilecek. Koşunun teslim zip'i bir sonraki haftanın koşusunun okuyabileceği biçimde, o haftanın girdilerini de taşır; haftalık değişmeyen bir dosya (ör. Upside Downside) gönderilmezse önceki haftanın zip'inden okunur. Ayrıntılar (hangi dosyaların taşınabileceği, onay tablosunda nasıl görüneceği) kullanıcıya soruldu; kod kural şeridinde ayrı değişiklik isteğiyle gelir.
- **Üretim Planı RAW'ı değişti (17.12.2026; kullanıcı cevapları, seçenekli soru):** 26-12 sayfasında başlık değişti ("Yıllık Toplam Üretim Planı / Gerçekleşme + Plan"; veri yine koşu ayı), AYPE bölümüne yeni satır (G 1/21) girdi ve aşağısı bir satır kaydı, bazı ürün adları değişti. Okuyucunun "aynı adres, farklı ad" yedeği bu hafta yanlış ürün okuyacaktı. Kararlar:
  - **Okuyucu:** kolon yalnız ürün düzeyi başlıktan (üretim, duruş günü, hammadde tüketimi) bulunur; satır etiketle bulunur; "aynı adres, farklı ad" yedeği kaldırılır, Blocker olur; yalnız kullanıcının onayladığı ad eşlemeleri geçerlidir. Kod ayrı dalda, değişiklik isteğiyle.
  - **Onaylanan ad eşlemeleri (aynı kalem):** AYPE "G 03/5" = "G03-5", "H 2/8" = "H2-8"; YYPE "YYPE LOW POLİMER" = "LOW POLİMER"; ACN "AKRİLONİTRİL" = "ACN"; EG "MONOETİLEN GLİKOL" = "MEG", "DİETİLEN GLİKOL" = "DEG", "GLİKOLLER KARIŞIMI" = "AĞIR GLİKOL"; Benzen hammadde tüketimi "HSRN/REFORMAT" = "FRN/HSRN"; Cost Model fiyat sayfasında ay başlığı "DEC" = "DEC.".
  - **Bulgu (karar değil):** RAW'ın 26-12 sayfasında PP ve AYPE-T bölümlerinde bazı tür satırları Gerçekleşme ve Plan sayfalarının farklı türlerini topluyor (satırlar iki sayfada aynı sırada değil). Grup toplamları doğru; tür düzeyi yanlış. Model Alt'ın okuduğu PP türü (MH418) etkilenmiyor. Planlama ekibine bildirilecek.
- **Taşıma paketi (17.12.2026, kullanıcı cevabı):** teslim zip'inde `_girdiler/` klasörü olur, haftanın bütün girdileri içinde durur. Gelecek hafta gelmeyen dosya oradan alınır, onay tablosunda "önceki haftadan" diye işaretlenir ve kullanıcı onayıyla kullanılır. Her hafta değişmesi gereken beş dosya (Cost Model, Hammadde Alım Planı ve Üretim Planı RAW'ları, STAR Financial Model ve Financial Results) gelmezse koşu durur ve sorar.
- **Koşu (17.12.2026, rakamsız; rakamlar sohbette):** aylık kalıpla modelsiz koşu; kod: değişiklik isteği 28 (bu kararlar) + 22 + 23, birleşmemiş dallardan yerel çalışma ağacında. Model Alt'ın bütün hedefleri okundu (başlığı değişen ve satırı kayan hedefler ürün düzeyi başlıkla; onaylı ad eşlemeleriyle). Eksi stok kontrolü bir kalemi (etilen tesisinin fuel gas'ı) alıma ekleyerek kapattı. Açılış stoğu malzemelerden yeniden toplandı; bu hafta raporun özet bloğuyla aynı çıktı.
  - Duyarlılık koşusu: ataktik oranı ve Etilen duruşu kurallarının bu haftaki P&L etkisi yok (Etilen duruş günü bu ay sıfır; ataktik oranı hacmi plana indiriyor, P&L'e dokunmuyor).
  - Geçen haftayla (4+27) model düzeyi EBITDA farkının ana kalemleri: ticari etilen bu hafta Cost Model'de yok (geçen hafta vardı), STAR özkaynak payı, aromatik ve PA marjları.
  - **Bulunan hata (değişiklik isteği 23):** ara dosya üreticisi Üretim Planı ara dosyasını RAW'a adresle bağlıyor; bu hafta RAW'da satır kaydığı için Üretim ara dosyasının kayan bölümü yanlış satırları taşıyor. Bu dosya teslim paketine konmadı; P&L'i etkilemiyor (Model Alt ayrı ve etiketle üretiliyor). Düzeltme ayrı değişiklik isteğiyle gelecek. Ayrıca ara dosyaların adı kalıbın periyodunu taşıyor; pakette koşu periyoduyla adlandırıldı.
  - **Pano:** koşu komutu önceki haftanın panosunu almıyordu; kıyas panoya sonradan eklendi (taşıma paketi değişikliğiyle koda girecek).
  - **Taşıma paketi:** teslim zip'ine `_girdiler/` (bu haftanın bütün girdileri ve rol listesi) kondu. Intake'in önceki zip'ten okuması henüz kodda yok; ayrı değişiklik isteğiyle gelecek.

## Çalışma yeri: Claude Code (21.12.2026)

- **Çalışma yeri:** bundan sonra çalışma claude.ai projesinden değil, Claude Code'dan bu repo üzerinden yürür. claude.ai projesinin hafızası ve sohbet geçmişi oraya geçmez; aşağıdaki iki madde yalnız orada durduğu için buraya yazıldı. *Gerekçe:* kullanıcı talimatı.
- **Canlı kullanım hedefi:** projeye (canlı kullanım) Nisan 2027'de başlanacak (15.12.2026). *Gerekçe:* kullanıcı cevabı.
- **Sormadan önce dosyalara bakılır:** Claude bir soruyu kullanıcıya ya da ekibe sormadan önce cevabı eldeki dosyalardan (manuel ekibin modelleri, ara dosyalar, bağlantılar) kendisi analiz edip arar; yalnız dosyalardan çıkmayan kısım sorulur ya da panele yazılır (12–14.12.2026). Anayasa md. 1–2 aynen geçerlidir: dosyadan okunan yorum kural sayılmaz. *Gerekçe:* kullanıcı talimatı.

## Panel cevapları, üçüncü parti (24.12.2026)

Kaynak: soru panelindeki cevaplar ve notlar; kullanıcı sohbette "sorular cevaplandı, ok ise repoya kaydet" dedi (24.12.2026). GO / GC / GY kodları 15–16.12 gecesi panelinde açılan sorulardır (açık soru listesinde numarası yoktu). Kod ve ayar değişikliği gerektirenler ayrı değişiklik isteğiyle gelir; bu kayıt yalnız kararı yazar.

**Ocak geçişi**
- **Ocak 2027'nin ilk koşusu (GO1):** Aralık'ın son haftasında yapılır; kayıtlı periyot kuralı geçerli.
- **Yıl geçişinde stok devri (GO2):** doğrusu Aralık forecast'inin kapanış stoğunu almaktır; ancak ekip her koşuda neyin alınacağını söyler ve ilgili stok dosyasını girdi olarak verir.
- **Ocak'ın ilk koşusu (GO3):** devir yöntemi bu hafta ekipten öğrenilir; ilk Ocak koşusu prova sayılır.
- **Ocak dosyaları (GO4):** Ocak için ekip dosyası verilmeden Claude geçişi kendisi yapmaya çalışır. 2027'ye geçiş bu ay yapılıp doğrulanır, çünkü 2028'e geçerken manuel model olmayacak.

**İki çözüm arasındaki çelişkiler**
- **Ağır nafta + reformat tüketimi (GC1, #45, #126, #137):** günlük plandaki tüketim × ayın gün sayısı ile hesaplanır. Günlük plan ile ay toplamı aynı sonucu vermelidir; farklıysa ekip uyarılır (Warning). 15.12.2026'daki "ay toplamıyla ilerlenir" kararının (#137) yerine geçer.
- **İthal etilen katsayısı (#126):** ithal etilen alım miktarı kadar tüketim yapılacak şekilde güncellenir.
- **Bağlantı + elle sayı formüllerinde elle sayı (GC2):** o haftaya özel düzeltmedir; yeni haftada düşer. Karma formüllerin girdiden hesaplanmasıyla (#96) birlikte okunuşu teyit sorusunda (#140).
- **EC 281 MB üretim satışı (GC3):** sonuç katmanına ayrı satır olarak girer.
- **EC 281 MB'nin 'I457 UV' ticari bloğuna yazılması (GC4):** geçicidir; ürüne kendi bloğu açılmalı (ekibe bildirilir, İlke 4).
- **STAR'dan alınan nafta miktarı (GC5):** çalışma oranıyla çarpılır (ekibin formülü).
- **Eksi stokta açılış birim maliyeti olmayan kalem (GC6):** alıma alım fiyatıyla eklenir ve bildirilir (15.12 kararı aynen).
- **Pano başlığı (GC7):** panoda STAR katkılı ve katkısız EBITDA yan yana; yönetim görünümünde sunumdaki düzen.
- **Onaylanmamış girdiyle deneme koşusu (GC8):** paket yazar, etiketli olur; adı ve başlığı teslim paketinden ayrıdır.

**Gece 16.12'nin yeni soruları**
- **Waterfall kitabı (GY2):** bir kez örnek verilecek; sonra Claude üretir.
- **Sunumun bütçe ve geçen yıl sütunları (GY3):** bütçe Petkim 2026 Budget Financial Results'tan; geçen yıl için ayrı dosya verilecek.
- **Naphtha over-margin (GY4):** satış fiyatı − ilgili nafta grubunun (hafif ya da ağır) ağırlıklı alım fiyatı ortalaması. Ekip "Mark Up" dosyasını paylaşacak.
- **Sunumun ticari ürün listesi (GY5):** modelin ticari satırları. (CLAUDE.md "Petkim yapısı" maddesiyle ilişkisi kullanıcıya soruldu.)
- **Hakem ve Motor B sırası (GY6):** önce ekibin modeliyle kıyas koşuya bağlanır; Motor B'nin maliyet tarafı sonra.
- **Hakemde yalnız bir hesapta olan satır (GY7):** uyarı olur (Warning). Teslimi durduracak fark tutarı #138'de.
- **Hammadde Planı ara (Planned) dosyası (GY8, #121):** her hafta hazırlanır.

**Ekip soruları**
- **Üretim Planı RAW'dan okuma (G119):** RAW'dan yalnız ilgili (bağlı) alandaki girdiler alınır; bağlı olmayan alandaki hesaplamalar dikkate alınmaz.
- **Planned'daki RAW'dan farklı değerler (G120):** RAW'daki değerler geçerli; Planned'daki farklar eskidir.
- **Model Alt Aralık kolonu (G103b, #103):** Aralık koşusunda güncellenmemişti; Aralık koşusunda güncel değerler gelir.
- **Ara dosyalardaki elle değerler (#124):** yalnız forecast ayı önemlidir; forecast dönemi dışındaki değerler sorgulanmaz. Forecast ayında sorun varsa yeniden sorulur.
- **AYPE / AYPE-T Aralık fiyatı (#125):** aylık Model Alt'ta Kasım fiyat kolonundan okunması hatadır; Aralık fiyat kolonu okunmalı (ekibe bildirilir).
- **Inv Inputs'taki dört açılış birim maliyeti formülü (#129):** sistemin çevirisi doğrudur; ekip modeli düzeltir.
- **Nafta toplam alım miktarı (#127):** toplam = STAR + dışarıdan alım.

**Teknik kararlar**
- **SR2 ile #91 (#116):** SR2 (koşu durmaz, uyarı) yalnız stok ve ad eşleşmeleri içindir; #91'in Blocker'ları aynen kalır.
- **Ticari ürünler ve Motor A (#117):** Motor A da stoksuz çalışır; ekip alım fiyat ve miktarlarını stoğu göz önünde bulundurarak verir.
- **Tur üst sınırı ve "ilerlemiyor" tur sayısı (#101):** `config/engine_a.yaml`'daki bugünkü değerler (`max_rounds`, `stall_rounds`) kalır; kaynakları bu karardır.
- **Pakette olmayan dış kitaplar (#94):** bu değerler yıllık modelin içinden alınır; Claude'a ayrıca verilmeyen bu girdiler haftalıkta güncellenmez, yıllıktaki değerle aynı alınır.
- **Finans ve vergi döngüleri (#89):** durağan kanıt (gerçek pakette `kapanis`) gelince karar verilir.
- **Paket dışı EBITDA satırları (#95):** dosyalar pakete eklenip bağlanır.
- **Karma girdi formülleri (#96):** girdiden hesaplanır (Python yolu).
- **Modelsiz Motor A'nın go-live kapısı (#100):** yapısal kapı + STAR tipi go-live. Hafta sayısı ve eşik açık soru olarak kalır.
- **Modelsiz yolda alım miktarları ve yan ürün fiyatları (#102):** ekibe sorulur; cevaba kadar modeldeki gibi bütçe modelinden.
- **Koşu akışı (#106):** STAR'daki dört adım eklenir: koşu öncesi regresyon, önceki koşu / hafta köprüsü, koşu sonrası doğrulama, bağımsız nota hazır özet.
- **Yakınsama artığı (#86):** Motor A ile modelin kayıtlı değeri arasındaki fark 100 USD'nin altındaysa yakınsama artığı sayılır (bilgi).

## Yıl geçişi ve Ocak 2027 0+31 koşusu (24–26.12.2026)

Kullanıcı talimatları ve seçenekli soru cevapları (bu projenin sohbeti). *Gerekçe (hepsi için):* kullanıcı talimatı / cevabı. Rakam yazılmaz; sonuçlar sohbette ve teslim paketinde.

**Yıl geçişinin kurgusu (kullanıcı, 24.12.2026)**
- **Yılda bir verilen dosyalar:** yeni yılın bütçe modeli, bütçe Financial Results'ı, yıllık Model Alt ve üç yıllık ara dosya (Forecast, Hammadde Planı, Üretim Planı). Bunlar yeni yılın kalıbıdır; bir önceki yılın aylık n+m modeli artık kullanılmaz. Aynı kurgu bir sonraki yıl geçişinde de kullanılacak; o zaman manuel model olmayacak.
- **Haftalık mantık değişmez.** Yıllık dosyalar bütün ayları bütçe RAW'larına bağlar; haftalık koşuda yalnız koşu ayı haftanın RAW'larına bağlanır. Yıllık Model Alt yalnız geçiş için verilir; haftalık Model Alt'ı sistem üretir.
- **Açılış stoğu:** yeni yılın ilk koşusunda açılış stoğu verilen son stok raporlarıdır (bu geçişte Kasım raporları); hangi stok dosyasının kullanılacağını ekip her koşuda söyler (panel GO2 ile aynı).
- **Doğalgaz ve elektrik fiyatı:** yeni yılın ilk koşusunda bir önceki yılın Aralık fiyatları kullanılır (Gas Power dosyasındaki son ay).
- **Önceki haftanın paketi:** her hafta verilir; yıl geçişinde yalnız kıyas ve bir önceki yılın haftalık bağlantı kalıbı için kullanılır.

**Bu koşunun onayı ve kararları (26.12.2026)**
- **Periyot:** Ocak 2027 0+31. Kullanıcı onay tablosunu "Onaylıyorum" diye onayladı.
- **Cost Model sayfası:** bu haftanın Cost Model'inde "Total … Düzenlenmiş" sayfası yok; satış ve ticari veriler aynı kolon düzenindeki "Satış ve Ticari Bütçe" sayfasından okunur. Düzenlenmiş sayfa geldiği haftalarda yine o okunur.
- **STAR net kârı:** STAR Financial Results'ta iki "Net Profit" satırı varsa özkaynak payı gelir tablosundaki (formüllü toplam) satırdan hesaplanır; altta elle yazılmış kıyas satırı kullanılmaz.
- **Ticari etilen alım fiyatı:** yıllık Model Alt'ta bu hücrenin Ocak kolonu Forecast dosyasının Şubat kolonlarını okuyor (öteki Ocak hücreleri Ocak'ı okuyor). Karar: koşu ayının kolonlarından okunur (bir önceki yılın haftalık formülü). Ekibe bildirilecek (İlke 4).

**Yıl geçişinin uygulanışı (kod: ayrı değişiklik isteği, kullanıcı onayı bekliyor)**
- **Model:** bütçe modeli açılış stoğunu bir önceki yılın forecast modelinin kapanışına bağlar. Stok sayfasının miktar ve birim maliyet hücreleri, ürün adı aynı olan satırlarda, bir önceki yılın haftalık kalıbındaki stok raporu bağlantılarına çevrilir; kolon çevirisi ve gruplama her koşudaki gibi yapılır. Stok raporuna bağlı olmayan kalemlerin açılışı bütçe varsayımından alınmaz (bir önceki yılın haftalık kalıbında da bağlı değildi); kalemler koşu bulgusunda listelenir.
- **Tarif her koşuda yıllık dosyalardan öğrenilir** (aya sabit tarif sorunu böyle kapanır): Forecast'in koşu ayı bloğu Cost Model RAW'ından ürün adıyla; Hammadde Planı'nın miktar satırları Hammadde Alım Planı'ndan satır adıyla; fiyat satırları Cost Model'in hammadde fiyatları sayfasından satır adıyla (yalnız değeri olan satır); Üretim Planı'nın ay sayfası haftalık RAW'ın aynı adlı sayfasından. Duruş günleri ve nafta / reformat katsayısı formülleri bir önceki yılın haftalık tarifinden alınır. Karşılığı olmayan satır bağlanmaz, yıllık dosyadaki (bütçe) değer kalır ve bulguda listelenir.
- **Bütçe modelinde boş kalan hedef:** haftalık girdiden üretilen bir Model Alt hedefi bütçe modelinde boş hücreyse (bütçede o kalem öngörülmediği için bağlantı kurulmamış) ve satır etiketi tutuyorsa hücre Model Alt'a bağlanır ve bildirilir (bu koşuda ithal etilen alım miktarı). *Gerekçe:* RAW belirleyicidir; bir önceki yılın haftalık kalıbında bu hücre bağlıydı. Kullanıcıya koşu sonucunda bildirildi; teyidi bekleniyor.
- **24.12 panel kararlarından bu koşuda uygulananlar:** ağır nafta + reformat tüketimi = günlük plan × ayın gün sayısı (GC1); nafta toplam alım miktarı = STAR'dan alınan + dışarıdan alınan (#127).
- **Motor doğrulaması:** bütçe modeli kendi yıllık Model Alt'ıyla yeniden hesaplandığında koşu ayı P&L satırlarının tamamı modelin kayıtlı değerleriyle aynı.

**Koşudan çıkan bulgular (rakamsız)**
- Hammadde Alım Planı'nın sayfa adı eski yılın adını taşıyor; içindeki ay koşu ayı. Sayfa içerikten tanındı.
- Yıllık Üretim Planı ara dosyasında iki AYPE-T tür satırı haftalık RAW'da başka türün satırına denk geliyor (RAW'da yeni bir tür var, ara dosyadaki bir tür yok); Arom Yağ satırı boş satıra bağlı. Grup toplamları ve Model Alt etkilenmiyor; ekibe bildirilecek.
- Yıllık Model Alt'ta birkaç ticari ürün bloğunun modelde karşılığı yok; bu hafta hacimleri sıfır.
- PSP, CGP ve amonyak alım fiyatlarının haftalık RAW'da değeri yok; bütçe değeri kaldı (bir önceki yıl ekipte elle yazılıyordu). Kaynağı ekibe sorulacak.
- Üç ara dosya (Forecast, Hammadde Planı, Üretim Planı) bu koşuda yıllık kalıptan üretilmedi; Model Alt üretildi. Üretici yıllık kalıba ayrı değişiklik isteğiyle uyarlanacak.
- Upside / Downside'ın yeni yıl dosyası gelmedi; sonuç model düzeyindedir.

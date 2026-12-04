# Açık Sorular

Cevabı henüz verilmemiş konular. Soru numaraları sabittir (#1–#3 24.11.2026'da; #4–#6, #8, #9, #11, #13, #14, #16–#20 ile #7, #10, #15, #21–#26, #28, #29, #31, #36–#44 ile #12, #32 30.11.2026'da; #46, #47, #48, #49, #69, #70, #71, #72, #73, #74, #75, #77, #80, #81, #82, #84 04.12.2026'da cevaplandı ve çıktı). Soruların dosyadaki gözlemle birlikte tam metni soru panelindedir: https://claude.ai/artifact/Gn4D82qQUQnFFTSTF8YtwU. Cevaplanan soru buradan çıkar; sonucu `KARAR_GUNLUGU.md`'ye (karar) ya da ilgili `inputs/<dosya_adı>.md`'ye (input bilgisi) yazılır.

**Etiketler:** `[Kullanıcı]` = kullanıcıyla cevaplanacak · `[Petkim ekibine sorulacak]` = Petkim ekibiyle birlikte cevaplanacak.

| # | Soru | Etiket | İlgili input | Açılış tarihi |
|---|---|---|---|---|
| 27 | `Petkim Waterfall Forecast Vs Budget` dosyasında bütçe kolonunun kaynağı ne? (Dosyayı bütçe ekibinin hazırladığı ve kaynakları 30.11.2026'da cevaplandı.) | [Petkim ekibine sorulacak] | Waterfall dosyası, Sunum | 26.11.2026 |
| 45 | Üretim Planı RAW'da ağır nafta ile Reformat'ın günlük tüketim ayrımı iki yerde ve farklı görünüyor: ay sayfasındaki toplam t/gün hücresinin içindeki iki bileşen ile "Nafta" sayfasındaki tüketim satırları. Hangisi geçerli? | [Petkim ekibine sorulacak] (planlama) | Üretim Planı RAW | 30.11.2026 |
| 50 | Stok link sisteminin Claude'un anladığı hali doğru mu; kendi hesapta hücre adresi yerine ürün adıyla eşleştirme ve düz ağırlıklı ortalama kullanılsın mı? (panel L1) | [Petkim ekibine sorulacak] | Stok raporları, ana model | 04.12.2026 |
| 51 | PP grup birim maliyeti formülü (bir satırda çarpma yerine çıkarma; yarımamul PP satırlarının tutara girmemesi) hata mı? (panel L2) | [Petkim ekibine sorulacak] | Ana model | 04.12.2026 |
| 52 | PVC birim maliyeti formülünde paydanın miktar yerine birim maliyet toplamı olması hata mı? (panel L3) | [Petkim ekibine sorulacak] | Ana model | 04.12.2026 |
| 53 | AYPE-T formülünde üç satırın tutarda iki kez sayılması hata mı? (panel L4) | [Petkim ekibine sorulacak] | Ana model | 04.12.2026 |
| 54 | Raporların sonuna eklenmiş, modele bağlı olmayan ürünler (yarımamulde G03-21T ve G1-21; mamulde H2-8 2-2 AYPE) stoğa dahil edilmeli mi? (panel L5) | [Petkim ekibine sorulacak] | Stok raporları | 04.12.2026 |
| 55 | Modele bağlı olmayan stok kalemleri (3. kalite, masterbatch, utility satırları, bazı hammaddeler vb.) bilerek mi hariç? (panel D1) | [Petkim ekibine sorulacak] | Stok raporları | 04.12.2026 |
| 56 | EC 281 stokta masterbatch grubunda ve modele bağlı değil; Forecast'te satış satırı var. Stoksuz mu çalışılacak? (panel D2) | [Petkim ekibine sorulacak] (ticaret) | Stok raporları, Forecast | 04.12.2026 |
| 57 | FH360 stokta var ve PP'ye bağlı, Forecast RAW'da yok. Nasıl ele alınacak? (panel D3) | [Petkim ekibine sorulacak] (ticaret) | Stok raporları, Forecast RAW | 04.12.2026 |
| 58 | G1-21 stokta hangi gruba girecek? (Mamul raporunda grup etiketi AYPE-T, yarımamulde AYPE; ekip AYPE demişti.) (panel N1) | [Petkim ekibine sorulacak] (ticaret) | Stok raporları | 04.12.2026 |
| 59 | Yarımamul raporundaki "F 2/12" satırı AYPE mi, AYPE-T mi? (panel N2) | [Petkim ekibine sorulacak] (ticaret) | Yarımamul stok raporu | 04.12.2026 |
| 60 | Yarımamul raporunda adı ile kullanımı farklı dört satırda (ftalik anhidrit / paraksilen, reformat / rafinat, MB-F07 / MB-F05, propan p.gas / PP p.gas) modelin okuduğu şekil doğru mu? (panel N3) | [Petkim ekibine sorulacak] | Yarımamul stok raporu, ana model | 04.12.2026 |
| 61 | Yarımamuldeki EH251 (raporda grubu "Other") PP stoğuna dahil mi? (panel N4) | [Petkim ekibine sorulacak] | Yarımamul stok raporu | 04.12.2026 |
| 62 | Forecast RAW'daki "I457 (0)" ile raporlardaki "I457(O)" aynı ürün mü? (panel N5) | [Petkim ekibine sorulacak] (ticaret) | Forecast RAW, stok raporları | 04.12.2026 |
| 63 | Büten: stok raporunda ton ve ton başına maliyet; Hammadde Planı'nda KG ve Model Alt'ta çok daha düşük bir USD/KG alış fiyatı. Fark neden? (panel B1) | [Petkim ekibine sorulacak] (planlama) | Hammadde stok raporu, Model Alt | 04.12.2026 |
| 64 | Haftalıkta stok nasıl güncellenecek? (30.11 panel cevabı "aylık çalışmadaki stoktan devam"; 04.12 toplantı dökümü "haftalık otomasyona dahil".) (panel SR1) | [Petkim ekibine sorulacak] | Stok raporları | 04.12.2026 |
| 65 | Şüpheli eşleşme ya da hatada hesap dursun mu, yoksa mevcut veriyle tamamlanıp uyarı mı verilsin? (30.11 "her hatada önce sor"; 04.12 dökümü "koşu devam etsin, uyarı verilsin".) (panel SR2) | [Kullanıcı] | Genel | 04.12.2026 |
| 66 | Toplantı dökümünde geçen "modeldeki manuel artı tutarlar" hangi sayfada? (Inv Inputs'ta elle eklenmiş tutar görülmedi.) (panel SR3) | [Petkim ekibine sorulacak] | Ana model | 04.12.2026 |
| 67 | Ekim 2026 stok raporları gönderilecek mi? (Model Ekim'e bağlı; gelenler Eylül.) (panel SR4) | [Kullanıcı] | Stok raporları | 04.12.2026 |
| 68 | Forecast dosyasının "Hammadde" sayfasında etilenin Aralık fiyatı Cost Model RAW'ın "Hammadde Fiyatları" sayfasına bağlı, ama dosyada kayıtlı değer RAW'daki değerle aynı değil. Hangisi geçerli? | [Petkim ekibine sorulacak] (ticaret) | Forecast Planned, Cost Model RAW | 04.12.2026 |
| 76 | Intake iki ayrımı içerikten yapamıyor: Üretim Planı'nda RAW ile Planned (sayfa yapıları aynı görünüyor) ve Hammadde Planı Planned (sabit bir işaret bulunamadı). Bu dosyaları birbirinden ayıran kalıcı işaret ne? | [Petkim ekibine sorulacak] (planlama) | Üretim Planı, Hammadde Planı | 04.12.2026 |
| 78 | Financial Results'ta EBITDA'yı oluşturan satırlara ana modelden giren tutarların toplamı, modelin kendi EBITDA satırına eşit değil. Aradaki fark hangi kalemlerden oluşuyor ve bilerek mi dışarıda? | [Petkim ekibine sorulacak] (bütçe) | Financial Results, ana model | 04.12.2026 |
| 79 | Financial Results'ın PL sayfasındaki mutabakat satırı (model EBITDA'sı eksi result EBITDA'sı, Upside Downside etkileri ve personel dağıtımıyla) forecast ayında sıfır vermiyor. Bu satır hangi farkı gösteriyor? | [Petkim ekibine sorulacak] (bütçe) | Financial Results | 04.12.2026 |
| 83 | Financial Results'taki STAR payı satırı pakettekinden başka adlı bir STAR sonuç dosyasına bağlı ve kayıtlı değeri pakettekiyle aynı değil (kullanıcı: paketteki doğru). Bağlantı güncellenecek mi; sonuç bu farktan etkileniyor mu? | [Petkim ekibine sorulacak] (bütçe) | Financial Results, STAR Financial Results | 04.12.2026 |
| 85 | Motor A `.xlsb` modelle henüz çalışmıyor (çeviride ad kullanan formüller bozuluyor). Seçenekler: formülleri `.xlsb`'nin ham kayıtlarından okuyup onarmak (iş uzun, sonucu kesin değil); ekipten modeli `.xlsx` olarak da kaydetmesini istemek; Motor A'yı modelden bağımsız kendi koduyla yazmak (Faz 2'nin hedefi, en uzun yol). Hangisi? | [Kullanıcı] | Ana model, Motor A | 04.12.2026 |


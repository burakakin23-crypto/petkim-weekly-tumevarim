# Girdi Kontrol Listesi

Petkim forecast zincirine giren dosyaların listesi. Tanıtım sırasında hiçbir input atlanmasın diye tutulur. Başlangıç listesi devir paketindeki input kataloğundan alındı (24.11.2026); liste henüz ana modelin dış bağlantılarıyla doğrulanmadı. Dosyanın ne olduğu ve nasıl kullanıldığı burada değil, `inputs/` altındaki tanım dosyasında yazar; bu liste yalnız ad, katman ve durum tutar.

**Durum:** ✅ tanım dosyası var ve dosyayla doğrulandı · 🔍 dosya geldi, analiz edildi, tanım bekliyor · ⏳ dosya bekleniyor · ❔ kapsam kararı bekleniyor

| # | Input (devirdeki adıyla) | Katman | Durum | Tanım dosyası |
|---|---|---|---|---|
| 1 | Forecast / Cost Model RAW DATA | RAW | 🔍 | – |
| 2 | Forecast Planned (`Satış ve Ticari Bütçe`) | Planned | 🔍 | – |
| 3 | Hammadde Planı RAW DATA | RAW | 🔍 | – |
| 4 | Hammadde Planı Planned | Planned | 🔍 | – |
| 5 | Model Alt Çalışması | Konsolidasyon | 🔍 | – |
| 6a | Üretim Planı RAW DATA | RAW | 🔍 | – |
| 6b | Üretim Planı Planned | Planned | 🔍 | – |
| 7 | PETKİM&STAR Gas Power Prices | Input | 🔍 | – |
| 8 | Ana model (`Budget_Model_Planned.xlsb`) | Model | 🔍 (yalnız dönem ve stok bağlantısı okundu) | – |
| 9 | Financial Results Planned | Çıktı | 🔍 (yalnız sayfa ve bağlantı listesi okundu) | – |
| 10 | IFRS Hammadde / Mamul / Yarımamul stok envanter raporları | Stok | 🔍 (04.12.2026: Eylül 2026 raporları ve Inv Inputs bağlantıları analiz edildi; sorular `ACIK_SORULAR.md` #50–#67. Ana model Ekim 2026 raporlarına bağlı) | – |
| 11 | STAR Financial Model (Hammadde Planned'a STAR verisi) | Harici model | ⏳ (gönderilecek) | – |
| 12 | Rapor 42 maliyet raporları, SATIŞLAR | Raporlama | ⏳ | – |
| 13 | Results düzeltme dosyaları (Upside Downside Effects, Personnel CC Chargeback, STAR Results) | Results | ⏳ (Upside/Downside ayrıca tanıtılacak) | – |
| 14 | 2026 Budget Model 65 USD Brent | Bütçe | ⏳ (gönderilecek) | – |
| 15 | Petkim Waterfall Forecast Vs Budget (`… <Ay> Planned.xlsx`) | Ara çıktı (Claude üretir) | – (girdi değil; `KARAR_GUNLUGU` #33 cevabı; içerik soruları `ACIK_SORULAR.md` #27) | – |
| 16 | Sunum besleme dosyası (`PETKIM_STAR_Weekly_Forecast_Update_Presentation_<Ay>_Planned.xlsm`) ve Management meeting sunumu (`.pptx`) | Çıktı (Claude üretir) | 🔍 (26.11.2026 incelendi; örnek olarak tutulur, besleme dosyası bundan sonra gönderilmez; `KARAR_GUNLUGU` "Nihai çıktının kapsamı") | – |
| 17 | Ağır nafta günlük tüketimi (FRN t/gün) | – | – (ayrı girdi değil; Üretim Planı RAW'ın içinde gelir, 30.11.2026) | – |
| 18 | Economic Assumptions (ana modelin bağlandığı ekonomik varsayımlar dosyası) | Varsayım | ❔ | – |
| 19 | STAR Consolidated EBITDA & Net Income (ana modelin bağlandığı aylık STAR konsolide dosyası) | Harici model | ❔ | – |
| 20 | Ticari Ürünler Mali Tablosu (Financial Results'ın bağlandığı aylık dosyalar) | Raporlama | ❔ | – |
| 21 | BU Report WP ve BU Financial Performance Report (gerçekleşen aylar) | Raporlama | ❔ | – |
| 22 | Aylık forecast Financial Results (yıl toplamı buradan alınır) | Aylık çalışma | ❔ | – |
| 23 | Petkim 2026 Budget Financial Results (bütçe karşılaştırması) | Bütçe | ❔ | – |
| 24 | Daily Prices and Ratios (Hammadde Planı Planned'ın bağlandığı fiyat dosyası) | Fiyat | ❔ | – |
| 25 | Opex ve personel dosyaları (Opex Bütçe Konsolide, Personel Bütçesi Maliyet Dağılım, Genel Gider Bütçesi, HR Forecast) | Opex | ❔ | – |
| 26 | Bilanço ve nakit tarafı dosyaları (Capex Input, Kredi Raporu, NWC, Taxation, Other Income/Expense, teşvik, yükümlülükler, Konsolide Finansal Tablolar, Net Debt) | Bilanço / nakit | ❔ | – |

**24.11.2026:** Kasım 2026 Planned (v2) klasöründen on dosya geldi ve okundu (#1–#9). Tanım dosyaları "önce göster, sonra yaz" kuralıyla sırayla yazılacak. Dosyaların birbirine bağlandığı klasörler karışık görünüyor (ilk versiyon, v2 ve 0+30 klasörleri); çıktı için belirleyici olan son versiyondur (`KARAR_GUNLUGU` "Tur 1 panel cevapları").

**30.11.2026:** #18–#26 ana modelin, Financial Results'ın, Model Alt'ın ve Planned dosyalarının dış bağlantılarından çıkarıldı. Hangilerinin haftalık girdi olduğu sorulmadı; hepsi "kapsam kararı bekleniyor". Bağlantılarda ayrıca çok eski dosyalara giden kalıntılar var; listeye alınmadı.

**Not:** "Katman" sütunu devirdeki gözlemdir; her input tanıtılırken teyit edilir. Ana model ve Financial Results'ın input mu çıktı mı sayılacağı henüz karara bağlanmadı.

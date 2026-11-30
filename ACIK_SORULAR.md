# Açık Sorular

Cevabı henüz verilmemiş konular. Soru numaraları sabittir (#1–#3 24.11.2026'da; #4, #5, #6, #8, #9, #11, #13, #14, #16–#20 30.11.2026'da cevaplandı ve çıktı). Soruların dosyadaki gözlemle birlikte tam metni soru panelindedir: https://claude.ai/artifact/Gn4D82qQUQnFFTSTF8YtwU. Cevaplanan soru buradan çıkar; sonucu `KARAR_GUNLUGU.md`'ye (karar) ya da ilgili `inputs/<dosya_adı>.md`'ye (input bilgisi) yazılır.

**Etiketler:** `[Kullanıcı]` = kullanıcıyla cevaplanacak · `[Petkim ekibine sorulacak]` = Petkim ekibiyle birlikte cevaplanacak.

| # | Soru | Etiket | İlgili input | Açılış tarihi |
|---|---|---|---|---|
| 7 | Toluen ihracat miktarına Reformat ihracatı eklenir kuralı geçerli mi? | [Petkim ekibine sorulacak] | Model Alt Çalışması | 24.11.2026 |
| 10 | Stok girdisi otomasyonda nasıl ele alınacak (haftalıkta mı güncellenir, aylık çalışmadan mı gelir)? | [Petkim ekibine sorulacak] | Stok raporları | 24.11.2026 |
| 12 | Ticari ürünlerde aynı ürün birden fazla blokta geçiyor (bir ürün iki, bir ürün üç blokta). Blok adlarının yanlış olduğu teyit edildi; çift sayım var mı, hangi blok kalmalı? | [Petkim ekibine sorulacak] | Model Alt Çalışması | 24.11.2026 |
| 15 | Üretim Planı RAW DATA'yı kim hazırlıyor? (Haftalık geldiği teyit edildi.) | [Petkim ekibine sorulacak] | Üretim Planı RAW | 24.11.2026 |
| 21 | Modelde bariz hata görüldüğünde ne yapılacak: yalnız bildirmek mi, kendi hesabında doğru mantığı kullanıp farkı ayrı göstermek mi? (Panel cevabı ile toplantı notu örtüşmüyor.) | [Kullanıcı] | Genel | 24.11.2026 |
| 22 | Güncel girdi gelmediğinde önceki versiyonla devam etme kuralı (hangi versiyonun kullanıldığını yazarak) bütün girdiler için geçerli mi? | [Kullanıcı] | Genel | 24.11.2026 |
| 23 | Girdi tanım şablonuna dönem ve versiyon alanları eklensin mi? | [Kullanıcı] | Genel | 24.11.2026 |
| 24 | STAR payı %12 hangi tutara uygulanıyor ("netting üzerinden")? | [Kullanıcı] | Financial Results | 24.11.2026 |
| 25 | Toplantı notundaki iki yaklaşımdan hangisi bu repo, hangisi `petkim-weekly`? | [Kullanıcı] | Genel | 24.11.2026 |
| 26 | Repoya kişi adı yazılsın mı, yalnız ekip adı mı? | [Kullanıcı] | Genel | 24.11.2026 |
| 27 | `Petkim Waterfall Forecast Vs Budget` dosyası sunumun doğrudan kaynağı; girdi listesinde yok. Kim hazırlıyor, Financial Results'tan mı besleniyor, bütçe kolonunun kaynağı ne? | [Petkim ekibine sorulacak] | Waterfall dosyası, Sunum | 26.11.2026 |
| 28 | Sunum besleme dosyasında Ethylene satırının LF hacmi ve fiyatı formülde `*0` ile sıfırlanmış. Bilinçli bir müdahale mi, gerekçesi ne? | [Petkim ekibine sorulacak] | Sunum besleme dosyası | 26.11.2026 |
| 29 | Yıl sonu STAR katkısı (S02) aylık 9+3 Financial Results ile Planned v2 Financial Results'ın karışımından hesaplanıyor. Kural bu mu, haftalıkta hangi dosyalar esas? | [Petkim ekibine sorulacak] | Financial Results, Sunum | 26.11.2026 |
| 31 | S10'daki ticari ürün listesi Waterfall dosyasının sabit satırlarından geliyor (kaynakta bir satır atlanmış; "Etylene" yazımı). Liste Forecast RAW'ın ticari bölümüyle mi eşleşmeli? | [Petkim ekibine sorulacak] (ticaret) | Waterfall dosyası, Forecast RAW | 26.11.2026 |
| 32 | Yıl sonu (FY) Petkim değerleri nasıl oluşacak? Ay değeri haftalıktan üretilir; yıl sonu için kullanıcı "aylıktan (monthly) beslen" dedi ama yöntemden emin değil. Claude girdilerden yıl sonuna ulaşılıp ulaşılamadığını çözümleyip kullanıcıyla konuşacak. | [Kullanıcı] (Claude çözümleme getirecek) | Sunum, aylık forecast | 26.11.2026 |
| 36 | Ağır nafta günlük tüketimi (FRN t/gün) planlama ekibinden hangi dosyayla ve ne sıklıkla geliyor? | [Petkim ekibine sorulacak] (planlama) | Üretim Planı Planned | 30.11.2026 |
| 37 | Büten birim fiyatını (USD/KG) kim veriyor, ne sıklıkla güncelleniyor? | [Petkim ekibine sorulacak] | Hammadde Planı, Model Alt | 30.11.2026 |
| 38 | G1-21 AYPE ise, Forecast Planned'da YYPE grubunda toplanması hata mı, bilerek mi? | [Petkim ekibine sorulacak] (ticaret) | Forecast Planned | 30.11.2026 |
| 39 | I457 UV için hangi satış YYPE'ye, hangisi ticariye gidecek? (Model Alt'ta yalnız ticari bloğu var.) | [Petkim ekibine sorulacak] (ticaret) | Forecast RAW, Model Alt | 30.11.2026 |
| 40 | Kasım Planned'da STAR nafta fiyatı için formül mü geçerli sayılmalı, STAR Financial Model mi? | [Petkim ekibine sorulacak] (planlama) | Hammadde Planı Planned | 30.11.2026 |
| 41 | STAR nafta miktarı ve fiyatı nasıl gelecek: STAR Financial Model dosyası mı, yalnız değerler mi, STAR kolundan mı? | [Petkim ekibine sorulacak] | STAR Financial Model | 30.11.2026 |
| 42 | Periyot sırasında ayın ilk ve son cumaları (örnekte 4+27 ve 25+6) çalışılıyor mu? | [Petkim ekibine sorulacak] | Genel | 30.11.2026 |
| 43 | a+p adlı periyotta girdiler ilk a gün için gerçekleşen veri mi içerir, yoksa ayın tamamı için forecast mi? | [Petkim ekibine sorulacak] | Genel | 30.11.2026 |
| 44 | Bütçeden sabit kalan değerler (doğalgaz ve elektrik miktarı gibi) nasıl verilecek: bütçe modeli mi, liste mi? | [Petkim ekibine sorulacak] | Bütçe modeli, Model Alt | 30.11.2026 |

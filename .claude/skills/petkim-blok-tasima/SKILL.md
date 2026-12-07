---
name: petkim-blok-tasima
description: Petkim modelinin bir hesap bloğunu (ticari, stok, alım, üretim maliyeti, ...) modelin hücrelerinden okumaktan çıkarıp girdi dosyasından etiketle okuyan kendi koduna taşırken kullan. Okuyucu → mutabakat → modelin kendi hesabıyla kıyas → eksik / çift etiket → bozma → referansı bozma → kapı sayacı sırası. TASLAK (gece otomasyonu 07.12.2026, geçici uzlaşı; kullanıcı teyidi bekliyor).
---
# Petkim blok taşıma (taslak)

Ölçütler bu dosyada değil, karar günlüğünde: **K-G11** (dilim kabulü), **K-G15** (çift etiket), **K-G17** (referans / duyarlılık testleri
ayrı), **K-G7 / K-G10 / K-G14** (kapı, izin listesi, erişim). Bu skill yalnız sırayı tutar; kural koymaz. Kod değişikliği olduğu için
`petkim-motor-degisikligi` iş sırası (dal → test → guard → regresyon → değişiklik isteği → kullanıcı onayı) da geçerlidir.

## Sıra
1. **Çift etiket taraması** (okuyucudan önce): kaynak sayfada aynı etiket birden çok satırda mı? Varsa bulgu; sıra seçimi kaynak kuralı
   değildir (K-G15). Hangi blok geçerli – ekip sorusu.
2. **Etiketli okuyucu:** girdileri modelin bağlantı hücresinden değil, paketteki dosyadan etiketle oku; ayları kaynağın KENDİ dönem
   başlığından bul (kolon harfi modelden alınmaz); her değer dosya / sayfa / hücre / etiket taşır; beklenen etiket yoksa `varsayilan`
   (sessiz sıfır yok).
3. **Mutabakat (Ö7):** okuyucunun her değeri = modelin aynı yaprak için bağlantıdan okuduğu değer (eşit / toplam). Model gidince bu kanıt
   alınamaz; model varken her okuyucu için alınır.
4. **Modelin kendi hesabıyla kıyas:** bloğun çıktıları (gelir ve maliyet AYRI) modelin kendi hesapladığı hücrelerle; aynı fonksiyonun iki
   çağrısı kanıt sayılmaz.
5. **Bozma (duyarlılık):** okuyucunun gerçekten okuduğu satıra yönelik, dal değiştiren bozmalar (satış sıfır, alış artışı, önceki aydan
   devir); bozuk girdiyle iki yol (modelin formülleri ve kendi kod) yine aynı.
6. **Referansı bozma / modelsiz hesap yolu:** bloğun hesabı model dosyası açılmadan çalışır (erişim kaydı: yalnız izinli roller); modelle
   kıyas ayrı adımdır. Sınanan bağımlılık kapsamı yazılır (ör. "girdi okuması ve gelir / maliyet; açılış hariç").
7. **Kapı:** `kapi.temiz_kosu(..., kapsam=<bloğun hedef satırları>, tam_hedef=<koşunun bütün hedefleri>)` → bloğun sonucu `blok_temiz`
   alanındadır; "modelsiz" yalnız kapsam tamsa. Açık sınıflar (kaynak yok, belirsiz, varsayılan, model hücresi) sabah listesine gider.
8. **Regresyon:** kanıt komutu (Python yolu bütün P&L satırları, elle bloklar, köprü kalanı sıfır) okuyuculu ve okuyucusuz.

## Öğrenilenler (ticari dilim, 07.12.2026 gecesi)
- Sayaç okuyucusuz koşuda da saymalı: ticari girdilerin model hücresinden okunması önce sayaca hiç girmiyordu (sayaç düzelince yükseldi).
- Bozma okuyucunun okuduğu satıra yöneltilmeli: çift etiketli satırın ilkine yazılan bozma hiçbir yere akmadı (Model Alt'ta akmayan satır bulgusu).
- "Sonuç aynı" ancak modelin kendi hücresiyle kanıttır.
- Açılış stoğu kaynağı pakette yoksa blok `kaynak_yok` ile açık kalır; kural teyidi (ticari stoksuz mu) ekip sorusudur, kendiliğinden sıfırlanmaz.
- Yıl sınırı: okuyucu ayı koşu yılında arar; koşu ayı yılın ilk ayıysa önceki ay bulunamaz (Blocker, güvenli taraf) – açık konu.

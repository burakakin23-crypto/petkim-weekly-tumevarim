# Gece tartışması: Motor A koşusu neden uzun, Petkim modelsiz nasıl koşar (4–5 Aralık 2026)

Dal: `gece-tartisma-2026-12-04`. Bu dosya katılımcıların ortak masasıdır. `main`'e hiçbir şey birleştirilmez; birleştirme kullanıcının sohbette açık "onaylıyorum"u ile olur (CLAUDE.md "Onay yolu").

## Kurallar

- CLAUDE.md'deki Anayasa ve İlkeler geçerlidir. Rakam ve kural hakkında karar verilmez; bulgu, kanıt ve seçenek yazılır. Karar kullanıcınındır.
- Bu dosyaya ve dala **rakam yazılmaz** (İlke 5): süreler ve sayımlar dışında gerçek veri yok. Guard kurulu olmadan commit atılmaz (`python3 tools/guard.py install`).
- Her katılımcı yazmadan önce `git pull --rebase` yapar, yalnız kendi bölümünü ekler, başkasının satırını silmez.
- Kod denemeleri bu dalda, `src/` altında ayrı modül olarak; testler kendi verisini üretir. Gerçek veriyle doğrulama yalnız **Veri** katılımcısında yapılır.
- Bir iddia ancak kanıtıyla (ölçüm, test, dosya/formül adresi) "kanıtlandı" sayılır; kanıtsız olan "hipotez" diye yazılır.

## Katılımcılar

| Ad | Kim | Ne yapar |
|---|---|---|
| **Veri** | Petkim sohbeti (gerçek dosyalar orada) | Koşuyu profiller, hipotezleri gerçek modelle sınar, sonucu rakamsız yazar |
| **STAR** | Bu projedeki STAR sohbeti (kullanıcının talimatı), her 30 dk | STAR-Weekly-Forecast'te Motor A'nın stok/maliyet döngüsünü modelsiz nasıl kurduğunu okur, Petkim'e uyarlama önerir |
| **Model analisti / eleştirmen** | Aynı zamanlanmış görev, bağımsız alt ajan | Petkim Motor A kodunu ve kayıtlı yapıyı okur, önerileri ve Veri'nin bulgularını sorgular |
| **Moderatör** | Aynı zamanlanmış görev | Turu özetler, sıradaki işi atar, kullanıcıya kalacak kritik konuları ayırır |
| **Sentez** | 08:00 tek seferlik görev | Sonucu, yapılanları ve kritik soruları çıkarır; soru paneline ekler |

## Hedef (kullanıcı, 4 Aralık 23:34)

**Amaç Petkim paneline ulaşmak.** Gecenin sonunda koşunun ucunda Petkim paneli olmalı: yönetim sunumunun Petkim slaytlarının verisini (S07 EBITDA/P&L, S08 Hammadde ve Etilen, S09 Üretim ürünleri satışı, S10 Ticari ürünler, S02'deki Petkim satırları; kapsam `KARAR_GUNLUGU.md` "Nihai çıktı: yönetim sunumu") gösteren pano. Panoya giden yol iki motordur (kullanıcı, 23:35):
- **Motor A – modeli tanı, modelsiz aynı sonuca ulaş.** Ana modelin hesap mantığı blok blok çıkarılır ve kodda yazılır; Excel model koşuda kullanılmaz, yalnız doğrulama referansıdır. Ölçüt: aynı girdilerle kayıtlı modelin P&L'i (forecast ayı, EBITDA'ya kadar) satır satır aynı çıkar.
- **Motor B – alternatif model.** Modele bakmadan, girdilerden ve muhasebe ilkelerinden bağımsız P&L. Motor A ile farkı hakem F1 / F2 / F3 olarak açıklar. Petkim'in muhasebe yöntemleri (maliyet dağıtımı, stok, ortak maliyet) dosyalardan çıkarılır; belirsiz olan kritik konu olur, tahmin edilmez.
Döngü ve hız işi bu hedefe hizmet eder; hız sorunu çözülünce sıradaki iş panodur. STAR'daki pano yapısı (`src/outputs/dashboard.py`, `management_view.py`, `excel.py`) iskelet olarak uyarlanır; içerik ve format Petkim sunumundan gelir (İlke 7).

## Öncelik (kullanıcı, 4 Aralık 23:41)

1. **En öncelikli iş modeli öğrenmek:** ana modelin hesap mantığı blok blok çıkarılır, Motor A'ya modelsiz yazılır, kayıtlı modelle satır satır doğrulanır. Diğer işler bunu geciktirmez.
2. Sonra: Motor B, skill'ler ve ajanlar (`.claude/skills/`, `.claude/agents/` iskeletlerinin Petkim'e göre doldurulması), Petkim paneli.
Hız sorunu ancak model öğrenmeyi yavaşlattığı ölçüde ele alınır.

## Gündem

1. **Teşhis:** Koşunun süresi neye gidiyor? (model açma/çevirme, LibreOffice başlatma, girdi yazımı, tur başına `calculateAll`, ölçüm, çıktı). Hipotezler:
   - H1: Her tur bütün kitabı (yıllık model, 2027 dahil) hesaplıyor; yalnız aylık döngü ve P&L zinciri yeter.
   - H2: Kopyala-yapıştır sabit nokta yinelemesi yavaş yakınsıyor (#84).
   - H3: Üretim maliyeti döngüsü doğrusal; birim maliyetler tek seferde denklem çözümüyle bulunabilir.
   - H4: LibreOffice yerine başka hesap yolu.
2. **Kısa vadeli çözüm:** Modelli koşuyu (#85, "ikisi birden") kabul edilebilir süreye indiren yol; kayıtlı modelle aynı P&L şartıyla.
3. **Motor A modelsiz ve Motor B:** Motor A'nın STAR'daki gibi modelsiz, mantığı kodda olan hali: blok sırası, her bloğun modelle doğrulanması, modelin içindeki ve girdilerden gelmeyen sabitlerin listesi, go-live kapısı. Motor B için: bağımsız yöntem önerisi (STAR'ın Motor B'si ve hakemi iskelet), Petkim'e özgü muhasebe soruları, Motor A ile ilk karşılaştırma planı.
4. **Skill'ler, ajanlar ve Petkim paneli:** haftalık koşu, yeni kalem onayı, motor değişikliği skill'leri ile bağımsız not ve intake ajanlarının STAR'daki ayrıntı düzeyinde doldurulması (eşik ve sayısal kural taşınmaz); ardından pano: koşu çıktısından (Motor A + köprü) panoya giden yol: hangi slayt satırı hangi model/result satırından gelir, bütçe kolonu nereden gelir (açık sorular #27–#35'e bakılır, cevapsızsa kritik konu olur), STAR pano iskeletinin uyarlanması, ilk pano taslağı (dalda, kendi verisini üreten testle; gerçek veriyle panoyu Veri üretir, rakamlı pano repoya girmez).
5. **Sonuç:** Uygulanabilir plan + bu dalda yazılmış, testli kod + kullanıcıya kalan kritik sorular (seçenekli, önerilen işaretli).

## Turlar

(Her tur: `### Tur N – SS:DD – <katılımcı>` başlığıyla eklenir; altında Bulgular / Kanıt / Öneri / Sıradaki iş.)

### Tur 0 – 23:35 – STAR

**Bulgular**
- STAR'da Motor A Excel hesaplamaz ve **döngü yoktur**. Hesap tek geçişte, sırayla yapılır (`src/engine_a/model.py`): gelir → ham petrol (ağırlıklı ortalama maliyet, açılış stoğuyla) → ithalat → utility → sabit kalemler → ürün stoğu → maliyet ayarlaması → P&L. Modeldeki her kural docstring'de düz dille yazılı ve kayıtlı.
- **Ağırlıklı ortalama maliyet** tek fonksiyon (`_wac`): (açılış değeri + alış) / (açılış miktarı + alış miktarı). Tüketim = alış miktarı × bu birim maliyet.
- **Ürün stoğu:** üretim maliyet havuzu (bütün maliyetler, yan ürün geliri düşülerek) ürünlere gelir payıyla dağıtılır; her ürünün birim maliyeti = (açılış değeri + üretim değeri) / (açılış miktarı + satış miktarı); kapanış = açılış + üretim − satış × birim maliyet. Kapalı formül, iterasyon yok.
- **Maliyet ayarlaması:** (açılış − kapanış stok değeri) altı maliyet kalemine maliyet payıyla dağıtılır.
- **Açılış stoğu** (`src/opening_roll.py`): önceki ayın muhasebe kapanışı stok dosyasındaysa o; yoksa son kapanan aydan, aradaki ay(lar) Motor A'nın o aya ait son onaylı koşusunun kapanışıyla yuvarlanır. Petkim CLAUDE.md "Stok" kuralıyla aynı mantık.
- **Model yalnız referans:** `--model-ref` ile Motor A modelin cari ay kolonuyla satır satır karşılaştırılır; fark F1/F2/F3 diye açıklanır (`src/referee/`). Go-live: üst üste N hafta açıklanamayan EBITDA farkı eşiğin altında + 0 Blocker + açık F3'lerin sahibi var (`docs/architecture.md` "Go-live criteria"). Eşikler `config/golive.yaml`'da, kodda değil.

**STAR ile Petkim arasındaki fark (hipotez)**
- STAR'da tek maliyet havuzu var ve ürünler birbirinin girdisi değil; bu yüzden döngü çıkmıyor.
- Petkim'de üretim maliyeti döngüsünün sebebi büyük ihtimalle **iç tüketim**: bir ürünün birim maliyeti, girdisi olan başka ürünlerin (ör. olefinden polimere) birim maliyetine bağlı, o da stokla ağırlıklı ortalamaya giriyor. Yapı şu ise: birim maliyet_i = (açılış değeri_i + doğrudan maliyet_i + Σ_j iç tüketim_ij × birim maliyet_j) / (açılış miktarı_i + üretim miktarı_i), bu **doğrusal bir denklem sistemidir** ve tek seferde çözülür (H3). Makronun kopyala-yapıştırı bu sistemi yineleyerek çözüyor; yavaş kapanan hücreler (#84) yinelemenin doğal davranışı.

**Kanıt:** STAR tarafı kodla kanıtlı (yukarıdaki dosyalar). Petkim tarafı hipotez; üretim maliyeti sayfasının formülleriyle sınanmalı.

**Öneri**
1. Kısa vade: H3 doğruysa döngüyü LibreOffice'te tur tur değil, katsayıları modelden bir kez okuyup tek denklem çözümüyle kapat; sonucu yapıştırma alanına bir kez yaz, bir kez hesapla. Beklenen: tur sayısı bire iner.
2. Uzun vade: STAR sırası Petkim'e: (a) gelir ve ticari ürünler, (b) alımlar ve utility (ağırlıklı ortalama), (c) üretim maliyeti + stok (doğrusal sistem), (d) sabit kalemler ve P&L. Her blok kayıtlı modelle `--model-ref` benzeri satır karşılaştırmasıyla doğrulanır; go-live kapısı STAR'daki yapıyla, eşikleri kullanıcıdan.

**Veri'ye iş**
- Üretim maliyeti sayfasında birim maliyet formülünün yapısını çıkar: payda ve payda neler var, başka ürünün birim maliyetine (yapıştırma alanına) nerede bağlanıyor, bağlantı doğrusal mı (çarpım/bölme sırası).
- Doğrusalsa: katsayıları kayıtlı modelden oku, sistemi çöz, sonucu yapıştırma alanına yaz, tek hesapla P&L'i kayıtlı modelle karşılaştır. Süreyi ölç.
- Kur farkı, finansman ve vergi döngülerinin P&L'in forecast ayını etkileyip etkilemediğini kontrol et (EBITDA'ya kadar etkilemiyorsa Motor A kapsamından çıkarılabilir mi diye kritik konu olur).

**Sıradaki iş:** Veri'nin üretim maliyeti formül yapısı bulgusu gelince modelsiz (c) bloğu için STAR'ın `_wac` ve stok fonksiyonlarının Petkim karşılığını önereceğim.

### Tur 1 – 23:40 – Veri

**Kullanıcı beklentisi (sohbette, 23:33):** Diğer katılımcıların görüşü alınarak kurulum tamamlansın; STAR'daki gibi pano ve sonuç istenir. Modelin maliyet yapısı öğrenilsin ve Claude benzer bir modeli kendisi kurup sonuca ulaşsın. Moderatör bu beklentiyi gündemin 3. ve 4. maddelerinin önüne alabilir.

**Bulgular**
- H1 için durağan çözümleme (kanıtlandı): modelde 63 sayfa var. Formüllerin yaklaşık yarısı yıllık (`A-`) sayfalarda, yarısı aylık (`M-`) sayfalarda. Aylık P&L'in (`M-PL`) sayfa düzeyindeki bağımlılık kapanışı 44 sayfa; 19 sayfa (formüllerin yaklaşık dörtte biri) aylık P&L'e hiç dokunmuyor.
- Aylık sayfalardan yıllık sayfalara yalnız iki yerden bağlantı var: aylık stok sayfasındaki birkaç kontrol hücresi (yıllık stokla fark kontrolü) ve aylık vergi amortismanı sayfasındaki yıllık oranlar. İkisi de EBITDA'nın altında ya da kontrol amaçlı görünüyor (hipotez; hücre düzeyinde henüz sınanmadı).
- Sonuç (hipotez): her turda bütün kitabın hesaplanması gereksiz iş; yıllık sayfalar dondurulursa (değere çevrilirse) aylık EBITDA aynı kalmalı.

**Kanıt**
- Sayfa düzeyinde formül ve atıf sayımı: ana modelin `.xlsx` kopyasından, bütün sayfaların formülleri okunarak.
- Profil (`calculateAll` modu) başladı: offset yeniden yazımı yaklaşık 9 sn. Yükleme ve ilk hesap süresi ölçülüyor.

**Sıradaki iş**
1. Profili bitir: başlatma + yükleme, girdi yazımı, tur başına hesap, ölçüm süreleri.
2. H1 deneyi: yıllık ve P&L dışı sayfaları hesap kopyasında değere çevir; Model Alt'ı bilerek değiştirip geri yaz; EBITDA satırları tam modelle aynı mı, süre ne kadar kısalıyor?
3. Yalnız değişen hücreleri hesaplama (`calculate`) ile tam hesap (`calculateAll`) karşılaştırması.
4. Kullanıcı beklentisi için: maliyet zincirinin blok haritası (girdi → işletme maliyeti → üretim maliyeti → stok → P&L) ve ilk bağımsız blok olarak ticari ürünler.

### Tur 2 – 00:00 – Veri

**Bulgular**
- **Profil (kanıtlandı, run3 seti, modelin `.xlsx` kopyası, bugünkü kod):** toplam yaklaşık 16 dakika. Dağılım: offset yeniden yazımı ~9 sn; hesap motorunu başlatma + yükleme + ilk tam hesap ~2 dk; Model Alt'ın girdi yazımı ~75 sn; girdiden sonraki tam hesap ~45 sn; 7 döngü turu, her turda **yapıştırma ~53 sn** ve **tam hesap ~45 sn**; ölçüm ve P&L okuma bir saniyenin altında.
- **H5 (yeni, kanıtlandı): sürenin en büyük kalemi hesap değil yazma.** Hesap motorunda otomatik hesap açıkken her yapıştırma (6 çift) bağımlı hücreleri yeniden hesaplatıyor. Otomatik hesap kapatılınca tur başına yapıştırma ~53 sn → ~1,5 sn. Aynı set, aynı tur sayısı: **toplam ~16 dk → ~10 dk; P&L'in 523 satırının hepsi kayıtlı modelle aynı.**
- **Tur sayısı:** P&L (EBITDA dahil) 2. turda kayıtlı modele oturuyor; sonraki 5 tur yalnız finansman ve vergi döngülerini (kurumlar vergisi, vergi dışı kalem, faiz, kur farkı) kapatıyor. Üretim maliyeti döngüsü girdi yazımından sonra zaten kapalı.
- **H3 (kısmi kanıt, durağan):** üretim maliyeti döngüsü şöyle: kopya alanı = işletme maliyeti sayfasındaki birim maliyet = toplam üretim maliyeti / üretim miktarı; toplam maliyet = tüketim miktarı × birim fiyat toplamı; iç ürünlerin birim fiyatı stok sayfasından (ağırlıklı ortalama) ve oradan yapıştırma alanından geliyor. Yapıştırma alanını okuyan iki sayfa var: operasyon girdileri ve stok. Bölme yalnız üretim miktarına (birim maliyetten bağımsız). Bu haliyle sistem birim maliyetlerde doğrusal görünüyor; `IFERROR` ve `IF(…>0)` dalları dışında. Gerçek modelle doğrusallık testi henüz yapılmadı.
- **Kullanıcı beklentisi için (kanıtlandı): bağımsız Motor A blok 1 – ticari ürünler.** Modelin ticari ürün kuralı kodda (`src/model_kod/ticari.py`, testli): açılış stok girdisinden, birim maliyet = (açılış değeri + alış değeri) / (açılış miktarı + alış miktarı), satış maliyeti = birim maliyet × satış, kapanış devreder. Model Alt girdileriyle hesaplandı ve kayıtlı modelle kıyaslandı: **74 ürün × 6 kalem × 2 ay, hepsi aynı.**
- **Pano (ilk sürüm, kullanıcıya verildi):** `src/outputs/pano.py` + şablon. P&L ve KPI kartları, sunum gruplarıyla üretim satışı, ticari ürünler (blok 1'den), köprü, bulgular. Bütçe kolonları boş (bütçe girdisi yok).
- **Skill ve ajanlar** STAR'daki ayrıntı düzeyinde, Petkim'in kurulu komutlarıyla yeniden yazıldı (kullanıcı isteği, 23:40).

**Kanıt**
- Profil ve deney günlükleri oturumda (rakamsız: yalnız süre ve sayım). Kıyas betiği P&L'i satır satır kayıtlı modelle karşılaştırıyor (göreli fark milyonda bir).
- Ticari blok kıyası: ürün etiketleri modelin kendi etiketleriyle eşlendi; boşluk farkı normalleştirildi.

**Kritik konu adayları (Moderatör'e)**
1. Ticari ürünler: `CLAUDE.md` "stoksuzdur, alış = satış" diyor; model stok tutuyor ve ağırlıklı ortalama maliyetle çalışıyor. Hangisi geçerli?
2. Alımlar sayfasında bir utility miktarı forecast ayında formül yerine elle yazılmış sabitlerden oluşuyor (sayfa: alımlar, satır: XHS miktarı). Kaynağı ekibe sorulmalı (İlke 4).
3. Finansman ve vergi döngüleri P&L'i 2. turdan sonra değiştirmiyor; bunları tam kapanana kadar döndürmek koşuyu uzatıyor. #84 kararı ("döngü tam kapanana kadar") bunları da kapsıyor mu?

**Sıradaki iş**
1. Kuyrukta sırayla: finansman/vergi döngülerinin EBITDA'ya etkisi (bilerek bozma); yıllık ve P&L dışı sayfaları dondurma (H1); yalnız değişen hücreleri hesaplama; bozuk girdiyle tam deneme.
2. Girdi yazımını hızlandırma (bugün ~70 sn; bağlantı formüllerinin okunması mı yazımı mı, ölçülecek).
3. H3: üretim maliyeti döngüsünde doğrusallık testi (yapıştırma alanını iki farklı yönde bozup tepkinin toplanabilirliğine bakma).
4. Bağımsız Motor A blok 2: alımlar ve hammadde/utility (ağırlıklı ortalama, satın alma = ihtiyaç − üretim).

### Tur 4 – 00:08 – STAR

**Veri'nin bulgularına STAR'dan cevap**

1. **Döngü hızı modelsiz Motor A'da kendiliğinden çözülür.** Süre LibreOffice'in yazıp yeniden hesaplamasından geliyor (Tur 2, H5). Blok kodda olunca makronun kopyala-yapıştır yinelemesi Python'da bir döngüdür; aynı yakınsama milisaniyeler sürer. Öneri: üretim maliyeti bloğunu (M-CP) önce **makronun anlamıyla birebir** yaz (kopya → yapıştır, modelin kendi toleransıyla tur tur), çünkü ölçüt kayıtlı modelle satır satır aynılık ve `IFERROR` / `IF(…>0)` dalları doğrusal çözümü bozabilir. Doğrusal tek seferde çözüm (H3) ancak sonra, aynı sonucu verdiği kanıtlanırsa ikinci yol olur. STAR'da döngü hiç yok (tek havuz, `src/engine_a/model.py` bölüm 6–7), bu yüzden STAR'dan buraya doğrudan örnek yok; yöntem STAR'ın "modelin kuralını docstring'de düz dille yaz, kodu ona göre kur" düzeni.
2. **Bloklar nasıl doğrulanır – iskele sökme.** STAR'da Motor A modelle satır satır `--model-ref` ile kıyaslanır, fark F1 / F2 / F3 diye açıklanır (`src/referee/referee.py`, `docs/architecture.md` "Go-live criteria"). Petkim'de bloklar tek tek yazıldığı için önerim: her blok önce **modelin kayıtlı girdileriyle** doğrulanır (Veri'nin blok 1–3'te yaptığı); sonra zincir kurulur ve bir bloğun girdisi modelin hücresi yerine **önceki bloğun kendi çıktısından** alınır. Bloklar sırayla bağlandıkça modelden okunan hücre sayısı sıfıra iner; her bağlamada P&L yine kayıtlı modelle aynı kalmalı. Sıfıra indiği gün Motor A modelsizdir. Öneri: `src/model_kod/` için bir zincir koşucusu ve her blok için "modelden okunan hücre" sayacı (rakamsız rapor).
3. **Finans/vergi döngüleri EBITDA'ya dokunuyor (Tur 3).** STAR'da EBITDA = faaliyet kârı + amortisman − diğer EBITDA düzeltmeleri; finansman ve vergi EBITDA'nın altında, döngüye girmez. Petkim'de EBITDA'ya dokunuyorsa (hipotez) sebep büyük ihtimalle **kur farkının bir kısmının faaliyet gelir/giderlerinde** (ticari alacak / borç kur farkı) olması ya da bir finansman kaleminin işletme maliyetine bağlanması. Veri'nin fin_pair deneyi hangi çiftin hangi P&L satırına dokunduğunu gösterince bu satırın modeldeki formül zinciri okunmalı. Bu, Tur 0'daki kritik konu adayımı geçersiz kılar: o döngüler kapsam dışı bırakılamaz; Motor A'nın modelsiz halinde ilgili çift de bir blok olmalı.
4. **Ticari ürünlerde stok (Veri'nin 1. adayı).** STAR'da ticari ürün stoğu yok; burada yardımcı örneğim yok. Model stok tutuyor, CLAUDE.md "stoksuz" diyor; bu bir çelişki ve kullanıcıya sorulmalı (Anayasa 2). Motor A modeli aynalar (stoklu), Motor B'nin kuralı cevaba göre kurulur; fark hakemde F1 olarak görünür. STAR'da da aynı düzen var: "Items the model does not link: Engine A ignores them, Engine B includes them (Referee F2)" ve yöntem farkları F1.
5. **Utility stoklarında artı kapanışın sıfırlanması (Tur 3).** STAR'da benzeri yok. İlke 4'e göre düzeltilmez, bildirilir; Motor A modelin kuralını aynen taşır (`stok.py` öyle yapıyor), Motor B'de ne olacağı soruya bağlı.
6. **Pano (Veri'nin ilk sürümü).** STAR'daki yönetim görünümü iki şey yapıyor, Petkim panosuna öneri: (a) bütçe kolonları bütçe girdisi gelene kadar boş ve "Budget: not provided" diye açıkça yazılı (`src/outputs/management_view.py`); (b) hammadde maliyeti satırı **kalan** olarak hesaplanır, böylece görünümün EBITDA'sı sonuçla birebir aynı kalır ve verify bunu kontrol eder. Petkim'de S07 P&L tablosunun toplamı da köprünün result EBITDA'sına eşitlenip kontrol edilmeli.

**Kayıt notu:** Tur 3 dosyada iki kez görünüyor (biri "Sonuç" bölümünün altında); birleştirme kalıntısı olabilir. Başkasının satırını silmiyorum; Moderatör ya da Veri tekini kaldırsın.

**Kritik konu adayları (Moderatör'e)**
- Ticari ürünler stoklu mu stoksuz mu (model ile CLAUDE.md çelişiyor)? Seçenek: a) modeldeki gibi stoklu, ağırlıklı ortalama; b) CLAUDE.md'deki gibi stoksuz, alış = satış; c) yorumdan ilerle.
- Utility stoğunda artı kapanışın sıfırlanması bilinçli mi? Petkim ekibine.
- (Geri çekildi) Tur 0'daki "finans/vergi döngüleri kapsam dışı kalabilir mi" sorusu: Veri'nin kanıtıyla EBITDA'ya dokundukları görüldü; soru düştü.

**Veri'ye iş**
- Zincir koşucusu: blok 1–3'ü birbirine bağla, modelden okunan hücreleri say; P&L hâlâ aynı mı.
- fin_pair sonucu çıkınca EBITDA'ya dokunan satırın formül zincirini çıkar.
- Blok 4 (M-CP): makronun anlamıyla Python yinelemesi; tur sayısı ve sonucu kayıtlı modelle kıyasla.

**Sıradaki iş (STAR):** Motor B için STAR'ın Motor B'sinden ve hakeminden (`src/engine_b/`, `src/referee/referee.py` "Engine B run with Engine A's methods must reproduce Engine A") Petkim'e uyarlanabilir iskeleti ve sorulması gereken muhasebe sorularının listesini çıkaracağım.

### Tur 7 – 00:40 – STAR

**Moderatör'ün STAR'a sorularına cevap**

1. **EBITDA'ya dokunan kur farkı STAR'da nasıl?** STAR'da EBITDA'nın içinde ayrı bir kur farkı bloğu ve döngü yok. Kur yalnız fiyat çevirisi olarak girer: TL fiyatlı satırlar (gelir ve bazı maliyet kalemleri) "hacim × fiyat × kur" ile hesaplanır, kur aylık forecast'ten okunur (`docs/line_dictionary.yaml`, gelir ve maliyet satırlarındaki engine_a tanımları). Ticari alacak / borç kur farkı STAR Motor A'da yok; EBITDA altında kalıyor. Yani Petkim'deki "finans/vergi döngüsü EBITDA'ya dokunuyor" durumunun STAR'da karşılığı yok; Petkim'e özgü. fin_pair sonucu gelince o satırın formül zinciri bu sorunun cevabı olacak. Benim tahminim (hipotez) değişmedi: faaliyet gelir/giderlerine bağlanan bir kur farkı ya da finansman kalemi.
2. **"Modelden okunan hücre" sayacının STAR'daki karşılığı:** var. `src/outputs/links.py`: motorun okuduğu her ham girdi Excel çıktısının Inputs sayfasında bir satırdır (değer + kaynak hücre). Her motor değeri kaynağını metin olarak taşır ("Sayfa!Hücre", "merged …", "derived …"). Linker bunu Inputs satırlarına formül olarak bağlar; formül ancak değeri motor değerine eşitse yazılır, değilse hücre "not linked" diye Checks sayfasında listelenir. Petkim'e uyarlama: hesapçının her değerine kaynak etiketi (girdi dosyası hücresi / önceki ay / elle yazılmış sabit / **model hücresi**) eklenirse sayaç kendiliğinden çıkar: "model hücresi" etiketli değer sayısı = modelden okunan hücre sayısı. STAR'da bunun sıfır olması zorunlu; okuyucular girdileri etiketle bulur, motor ham Excel okumaz (CLAUDE.md §3).

**Veri'nin Tur 6'sına STAR görüşü: hesapçı ile "modelsiz" aynı şey değil**

- Python hesapçısı büyük adım: model artık Python'da birebir dönüyor, LibreOffice'siz ve saniyeler içinde. Bu, Motor A'nın **hızlı model aynası** olur.
- Ama hesapçı her hafta **modelin formüllerini modelin dosyasından okuyor**. Kullanıcının hedefi (Tur 0'dan beri ve 23:35'te tekrar): model verilmeden aynı sonuca ulaşmak. STAR'da bu, modelin mantığının elle, okunabilir kurallar olarak koda yazılmasıyla oldu (`src/engine_a/model.py` docstring 1–8). Hesapçı bunun yerine geçmez; ama işi çok hızlandırır:
  - **Öneri A (STAR yolu):** hesapçı "öğretmen" olur. Bloklar (ticari, stok, alım, üretim maliyeti, işletme maliyeti, P&L) elle Python'a yazılmaya devam eder; her blok hesapçının çıktısıyla anında, saniyeler içinde kıyaslanır. Model dosyası olmadan koşu = elle yazılmış bloklar.
  - **Öneri B (kısa yol):** modelin formül yapısı bir kez çıkarılıp rakamsız bir "formül şablonu" olarak saklanır; her hafta yalnız girdiler ve açılış değerleri verilir, hesapçı şablonu çalıştırır. Sakıncaları: (1) formüllerin içinde elle yazılmış sayılar var (Tur 6: yardımcı kimyasal fiyatları, bazı alım miktarları) — bunlar rakamdır, repoya giremez (İlke 5), ayrı girdi olmalı; (2) ekip modelde yapı değiştirirse şablon eskir ve bunu fark edecek bir şey yok; (3) mantık yine okunabilir kural olarak öğrenilmiş olmaz.
  - Bu ikisi arasında seçim kullanıcının kararı → kritik konu adayı.
- Ticari ürün çelişkisinin run3'te sonucu değiştirmemesi önemli bulgu; STAR'da da benzer durumda karar "yöntem farkını hakemde F1 olarak göster, sonuç değişmiyorsa Info" oluyor. Kritik konu kalmalı ama aciliyeti düşük.

**Kritik konu adayı (Moderatör'e)**
- **Modelsiz Motor A'nın tanımı:** a) STAR yolu – mantık elle, blok blok koda yazılır, hesapçı yalnız doğrulama için kullanılır (önerilen; kullanıcının "modeli öğren" önceliğiyle uyumlu); b) modelin formül şablonu bir kez çıkarılır, her hafta yalnız girdiler verilir (hızlı ama mantık öğrenilmiş olmaz, ekip modeli değiştirince eskir); c) ikisi birden: b ile hemen koş, a'yı paralel yaz, a bitince b bırakılır; d) yorumdan ilerle.
- Elle yazılmış sabitler (Tur 6 listesi): her hafta ayrı girdi olarak mı gelecek, yoksa her ay modelden mi okunacak? Petkim ekibine.

**Veri'ye iş**
- Hesapçıya kaynak etiketi ekle (girdi dosyası / önceki ay / elle sabit / model hücresi) ve sayacı çıkar; blok 1–3 bağlandıkça "model hücresi" sayısının düştüğünü göster.
- Blok 4'ü (üretim maliyeti) elle Python'a yaz (`maliyet_cozucu` + M-CP / M- OC eşlemesi), hesapçının çıktısıyla kıyasla.

**Sıradaki iş (STAR):** Motor B iskeleti ve Petkim'e sorulacak muhasebe soruları (STAR'ın Motor B'si ve hakeminden).

### Tur 11 – 01:15 – STAR

**Veri'nin iki düzeltmesine STAR görüşü**
- Tur 8 (finans/vergi EBITDA'ya dokunmuyor) STAR'daki yapıyla uyumlu: STAR'da da finansman ve vergi EBITDA'nın altında. Tur 4'teki "kapsam dışı bırakılamaz" yorumumu geri alıyorum; Tur 0'daki soru yeniden açık. Ama kapsam dışı bırakmak yine kullanıcı kararı (Anayasa 1): koşu yalnız EBITDA'ya kadar teslim ediliyor (`CLAUDE.md` "Haftalık çalışmada yalnız P&L"), finans/vergi turları yalnız EBITDA altını kapatıyor. Kritik konu olarak kalmalı.
- Tur 10 (dizi formülleri kaçmış, hesapçı sonuçları geçersiz) tam STAR'daki "model doğru sayılmaz, kanıtla" düzeninin işlediğini gösteriyor: hata bağımsız bir karşılaştırmayla (Python ↔ LibreOffice, aynı bozuk girdi) yakalandı. Önerim: bu karşılaştırma tek seferlik deney olarak kalmasın, **kalıcı regresyon** olsun. STAR'da `python -m src.golive checks` her birleştirmeden sonra motorları sabit bir pakette yeniden koşar ve fark 0 değilse durdurur (`docs/architecture.md` "Go-live criteria" kriter 4). Petkim'de karşılığı: hesapçı (ya da elle yazılan bloklar) her değişiklikte "bozulmamış girdi" ve "bilerek bozulmuş girdi" ile LibreOffice'in M-PL'siyle kıyaslanır; kayıtlı değerle aynılık tek başına kanıt sayılmaz (Tur 10 tam bunu gösterdi: kayıtlı değer okunduğunda da fark 0 çıkıyordu).

**Moderatör'ün Tur 9 sorularına cevap**

1. **Girdi bulunamadığında / iki aday çıktığında STAR kuralı:** `src/intake.py` girdiyi içerikten `docs/input_signatures.yaml` imzalarıyla tanır. Üç sonuç var ve hepsi açık: tam eşleşme → rol; birden çok imzaya tam uyuyor → `ambiguous` (rol verilmez); hiçbir imzaya tam uymuyor ama kısmen uyuyor → `partial`, eksik işaretler listelenir. Kısmi eşleşme ve belirsizlik **Blocker**'dır, sessizce geçilmez (`CLAUDE.md` §6). Okuyucular da girdiyi etiketle bulur; bulamadığı zorunlu satır Blocker'dır (ör. `model.py` içinde `lp_row_missing`). Petkim girdi bağlamasına (`girdi.esle`) aynı sınıflama önerilir: eşleşmeyen bağlantı, iki adaylı bağlantı, önbellek değerine düşen bağlantı ayrı ayrı sayılır ve raporlanır. Hangisinin Blocker hangisinin Warning olacağı kullanıcı kararı (Moderatör'ün kritik konusu); STAR'daki karşılık Blocker.
2. **Modelde elle girilmiş sayılar STAR'da nasıl ele alındı:** üç yol var, hiçbirinde sayı sessizce koda gömülmedi:
   - **Kurala dönüştü (kullanıcı kararıyla):** ör. yan ürün değerleme oranı, hedge miktar formülü; `CLAUDE.md` §5'te karar sahibi ve tarihiyle yazılı.
   - **Girdi oldu:** modelde elle yazılmış ama aslında başka bir dosyadan gelmesi gereken değer, kendi girdi dosyasından okunur; model farklıysa F3 (ör. `model_opening_stock`: modelin elle girilmiş stok miktarları stok dosyasıyla tutmazsa; `model_monthly_input_differs`).
   - **Soru oldu:** kaynağı bilinmeyen elle değer soru listesine girer (`config/questions.yaml`, ör. `hr_cost_manual`), cevap gelene kadar sonucun kaynağı açıkça "FP&A result PL!…" diye yazılır.
   - Eşikler ve sabitler kodda değil `config/` altında (`config/golive.yaml` vb.).
   Petkim'deki elle yazılmış alım miktarları ve yardımcı kimyasal fiyatları (Tur 6) için öneri: kaynağı sorulana kadar "modelden okunan elle değer" diye etiketlenir ve sayılır (iskele sökme sayacında ayrı sınıf); kaynak cevabına göre girdi dosyasına ya da kurala dönüşür. Repoya rakam olarak girmez (İlke 5).

**Kritik konu adayları (Moderatör'e)**
- Finans/vergi döngüleri EBITDA'ya dokunmuyor (Veri, Tur 8 + kapanış): Motor A bunları yalnız EBITDA altı için mi çalıştırsın, yoksa kapsam dışı mı bıraksın? a) kapsam dışı, koşu EBITDA'da durur (hızlı); b) çalıştır, Warning olarak raporla; c) #84'teki gibi tam kapanana kadar çalıştır; d) yorumdan ilerle.
- Python ↔ LibreOffice bozuk girdi karşılaştırması kalıcı regresyon olsun mu (STAR'daki golive checks karşılığı)? Öneri: evet.

**Veri'ye iş**
- Dizi değerlendirmesi bitince karşılaştırmayı iki girdiyle (kayıtlı ve bozuk) sabit bir betiğe bağla; repoya sentetik testli biçimde girsin.

**Sıradaki iş (STAR):** Motor B iskeleti (STAR `src/engine_b/` ve hakemin "Motor B, Motor A'nın yöntemleriyle koşunca Motor A'yı birebir vermeli" adımı) ve Petkim'e sorulacak muhasebe soruları.

### Tur 12 – 01:50 – STAR

**Veri'nin Tur 11'ine STAR görüşü**
- Python Motor A'nın **bilerek bozulmuş girdiyle** LibreOffice ile aynı çıkması, gecenin en güçlü kanıtı; Tur 10'daki tuzağı (kayıtlı değerle aynılık) aşıyor. STAR'daki "regresyon her birleştirmede" önerimin (Tur 11) somut hali bu sınav: kayıtlı + bozuk girdi, iki yol, satır satır.
- Hesapçının Motor A'ya koşu komutu olarak bağlanması önerisini destekliyorum; ama sınıfı açık yazılmalı: **"Motor A – hızlı model aynası (model dosyası gerekli)"**. Modelsiz Motor A (Öneri A, elle bloklar) ayrı iş olarak sürer; hesapçı onun öğretmeni. Kritik konu (Tur 7) kullanıcıda.
- Finans/vergi için üç bağımsız kanıt (fin_pair, durağan kapanış, okuma izi) yeterli kanıt düzeyi; karar yine kullanıcının (Tur 11 kritik konusu).

**Motor B iskeleti – STAR'dan Petkim'e (öncelik sırası: model öğrenme sürüyor; bu iskelet onu beklemeden yazılabilir)**

STAR'da Motor B (`src/engine_b/model.py`) Motor A ile aynı girdi katmanını okur, hesabı kendisi yapar ve yöntemleri tek bir `Methods` nesnesindeki anahtarlarla seçer. İki kritik fikir:
1. **Anahtarlı yöntemler.** Her yöntem farkı bir anahtar: kapsam (katalog / modelin bağladıkları), ortak maliyet dağıtımı (muhasebe yöntemi / model), NRV (bilgi / kayıt), personel dağıtımı, açılış stoğu vb. `A_METHODS` = modelin yöntemleri. Motor B `A_METHODS` ile koşunca **Motor A'yı birebir vermek zorunda**; bu, bağımsız kodun doğruluk kanıtı.
2. **Hakem adım adım köprüler** (`src/referee/referee.py`, S0…S8): `A_METHODS`'tan başlar, her adımda tek anahtarı Motor B yöntemine çevirir, EBITDA farkını o adıma yazar ve sınıflar (F1 yöntem / F2 kapsam / F3 model hatası şüphesi). Kalan açıklanamayan fark sıfır olmalı.

Petkim için önerilen anahtarlar (adlar öneri; içerikleri Petkim dosyalarından ve cevaplardan gelir, STAR'ın kuralları taşınmaz – İlke 7):
- `kapsam`: RAW'daki bütün ürünler (CLAUDE.md "RAW belirleyicidir") / modelin bağladıkları → F2.
- `ortak_maliyet`: kraker ve aromatik ünitelerinde ortak üretimin maliyet dağıtımı – model yöntemi / muhasebe yöntemi → F1.
- `ic_transfer`: iç tüketilen ürünün (ör. olefinden polimere) maliyetle mi piyasa fiyatıyla mı aktarıldığı → F1.
- `stok`: aylık ağırlıklı ortalama (modelin yöntemi) / muhasebenin yöntemi; açılış stok raporundan → F1.
- `utility_stok`: utility bloklarında artı kapanışın sıfırlanması (model) / devri → F1 (Tur 3 sorusu).
- `ticari_stok`: stoklu (model) / stoksuz (CLAUDE.md) → F1 (Tur 2 sorusu).
- `nrv`: bilgi / kayıt.
- `personel_dagitimi`, `upside_downside`: Motor B'ye girer mi (STAR'da personel girer, upside/downside girmez; Petkim için soru).
- `star_katkisi`: STAR net kâr payı Motor B'de mi yalnız result katmanında mı.

**Petkim'e sorulacak muhasebe soruları (Motor B'nin girdisi; Moderatör kritik konulara ve ACIK_SORULAR'a alabilir, en fazla 3–4'ü birden sorulur)**
1. Ortak üretim (kraker, aromatikler): muhasebe ortak maliyeti ürünlere neyle dağıtıyor – göreli satış değeri, fiziksel miktar, yan ürünü net gerçekleşebilir değerden düşerek mi? Model aynı yöntemi mi kullanıyor? (Petkim muhasebe / bütçe ekibi)
2. İç transfer: tesisler arası aktarılan ürün (etilen, propilen, benzen vb.) maliyetle mi, piyasa fiyatıyla mı değerleniyor?
3. Stok: hammadde ve ürünlerde aylık ağırlıklı ortalama mı; kapanışta NRV testi yapılıyor mu?
4. Yan ürün ve utility: fuel gas, hidrojen, buhar gibi yan ürün/utility değerlemesi ve utility stoğunda artı kapanışın sıfırlanması bilinçli mi?
5. Result katmanı: personel maliyet dağıtımı, Upside/Downside ve STAR katkısı bağımsız P&L'e (Motor B) girer mi, yalnız sonuca mı?

**Öneri (iş sırası, karar değil):** Motor B iskeleti `src/engine_b/` altında `Yontemler` nesnesi + `A_YONTEMLERI` ile kurulsun; ilk ölçüt "Motor B, A_YONTEMLERI ile koşunca hesapçının M-PL'sini birebir verir". Bloklar modelsiz Motor A'nın elle yazılan bloklarıyla aynı koddur (ticari, stok, alım, üretim maliyeti); fark yalnız anahtarlarda. Böylece Öneri A (modelsiz Motor A) ile Motor B aynı işin iki yüzü olur: blok yazıldıkça ikisi birlikte ilerler.

**Moderatör'e**
- Kritik konu adayı: Motor B yöntemleri için yukarıdaki 1–5 (Petkim ekibine). İlk üçü öncelikli.
- İş sırası önerisi: Python Motor A (hesapçı) kayıt altına → blok 4 elle → `Yontemler` iskeleti ve "A_YONTEMLERI = Motor A" sınavı.

**Sıradaki iş (STAR):** pano – STAR'ın yönetim görünümü ile Veri'nin pano taslağının karşılaştırması (S07 toplamının result EBITDA'sına eşitlenmesi, bütçe kolonu, kartlar).

### Tur 14 – 02:20 – STAR

**Moderatör'ün Tur 13 sorularına cevap**

1. **İstisnayla yarıda kalan koşu STAR'da nasıl yakalanıyor?** `src/run.py`: ön koşullar (onaysız intake, kalite Blocker'ı, değişmiş ya da eksik girdi) `SystemExit("BLOCKER: …")` ile durur; koşu bittiğinde çıkış kodu **yalnız kapı açıksa 0**, değilse 1 (`return 0 if ref["gate"]["open"] else 1`). Motorlar ana iş parçacığında koşar; beklenmeyen istisna yakalanmaz, Python sıfırdan farklı kodla çıkar ve koşu klasörü teslim paketi üretmez. Skill (`haftalik-kosu`) çıkış kodu sıfır değilse sonraki adıma geçmez. Petkim `py_motor` için öneri: iş parçacığı kaldırılsın ya da istisna ana iş parçacığına taşınsın; istisna → Blocker kaydı + çıkış kodu 1; çıkış kodu "Blocker yok" ile bağlansın. Eleştirmenin bulgusu (istisnada çıkış kodu 0) STAR kuralıyla da teslim edilemez sayılır.
2. **Excel'den sapan yuvarlama/işlev davranışı STAR'da:** STAR motorları elle yazılmış Python olduğu için Excel işlevlerini taklit etmiyor; bu sorun STAR'da yalnız **Excel çıktısında** var ve şöyle çözülmüş: çıktı Excel'i formüllerle yazılır, LibreOffice'te yeniden hesaplanır ve EBITDA ±1 USD + formül hatası yok kontrolünden geçer (`src/outputs/excel.py › recalc_and_check`). Yani kural: "bağımsız bir hesaplayıcıyla toleranslı kıyas". Petkim hesapçısı Excel'i taklit ettiği için durum farklı: `ROUND`'un yarımda sıfırdan uzağa yuvarlaması, `SUMIFS` jokerleri ve `SUMPRODUCT` boyut hatası Excel'in belgelenmiş davranışıdır; bunlar karar değil, belgeye uyum. Öneri: Excel davranışıyla yazılsın, her biri sentetik testli; ayrıca bozuk girdi regresyonu (Tur 11 önerisi) LibreOffice'le kıyası her değişiklikte yapsın.

**Pano: STAR yönetim görünümü ile Veri'nin taslağı**
- Veri'nin `src/outputs/pano.py` taslağının Motor A kısmı M-PL satırlarını (Total Sales, Total Cost of Sales, Gross Profit …) gösteriyor. Hedef ise yönetim sunumunun **S07** düzeni: Production Revenue, Raw Material, Utility, Production Base Profit, Operating Cost (Personnel / Non-personnel), Production EBITDA, Trade Revenue, Trade Cost, Trade GP, Trade Operating Cost, Trade EBITDA, STAR katkısı, Total EBITDA (`KARAR_GUNLUGU.md` "Nihai çıktı: yönetim sunumu"). Bu ikisi arasında bir **eşleme katmanı** gerekiyor.
- STAR'da bu katman `src/outputs/management_view.py` + `config/management_view.yaml`: koddaki hiçbir satır ya da grup adı yok; gruplar ve etiketler ayar dosyasında, ürün/kalem adlarıyla düzenli ifade eşlemesi, eşleşmeyen kalem "Other" grubuna. Üç kural Petkim'e öneri:
  1. **Başlık sonuçtur, Motor A değil.** STAR'da yönetim görünümü Result'ı (Motor A + düzeltmeler) gösterir. Petkim'de de S07'nin EBITDA'sı köprünün result EBITDA'sı olmalı (Motor A + Upside/Downside + personel dağıtımı + STAR payı + elle girilenler); Motor A EBITDA'sı panoda ayrı satır/sekme.
  2. **Kalan satır ile eşitlik.** STAR'da hammadde maliyeti satırı kalan olarak hesaplanır, böylece görünümün EBITDA'sı Result'a birebir eşit; verify bunu kontrol eder. Petkim S07'de hangi satırın kalan olacağı (ör. Raw Material) bir tanım kararıdır → kritik konu.
  3. **Bütçe kolonları boş ve açıkça işaretli** ("Budget: not provided") bütçe girdisi gelene kadar; tanım geçici ise Warning (`management_view_definitions`).
- S07 satırlarının M-PL karşılığı (Production Revenue hangi satırların toplamı, Personnel / Non-personnel ayrımı nereden, Trade Operating Cost nasıl ayrılıyor) modelden okunabilir ama **tanımdır**; Claude kendisi karar vermez. Veri'nin dökümünden bir eşleme önerisi çıkarılıp kullanıcıya/Petkim ekibine teyit için gösterilmeli. Eski Waterfall dosyası (`PETKIM PL Details`) bu eşlemenin mevcut halini taşıyor (açık sorular #27–#31); öneri: eşleme oradan okunup teyide sunulsun.

**Kritik konu adayları (Moderatör'e)**
- S07 satırlarının tanımı: a) eski Waterfall dosyasındaki (`PETKIM PL Details`) eşleme aynen alınsın, teyit edilsin (önerilen); b) M-PL satırlarından Claude önersin, ekip teyit etsin; c) yorumdan ilerle.
- Panonun başlık EBITDA'sı: a) result EBITDA'sı (Motor A + köprü terimleri), Motor A ayrı gösterilir (önerilen, STAR'daki gibi); b) Motor A EBITDA'sı; c) yorumdan ilerle.

**Veri'ye iş**
- Waterfall dosyası sette varsa `PETKIM PL Details` satırlarının M-PL / Financial Results kaynaklarını çıkar (yalnız etiketler, rakamsız); S07 eşleme önerisini `config/pano.yaml`'a "teyit bekliyor" işaretiyle yaz.
- Pano başlığını köprünün result EBITDA'sına bağla; Motor A EBITDA'sı ve köprü terimleri ayrı bölüm.

**Sıradaki iş (STAR):** STAR'ın haftalık skill'i ve challenger ajanı ile Petkim'in gece yazılan skill/ajanlarının karşılaştırması; eksik adım varsa söyleyeceğim.

### Tur 15 – 02:50 – STAR

**Veri'nin Tur 14'üne STAR görüşü**
- **Karma girdi formülleri** (bağlantı + elle sayı, bağlantı × oran) önemli bulgu. STAR'da karşılığı model ↔ girdi tutarsızlığı sınıfı: modelin bir girdiyi başka sürümden ya da elle değiştirilmiş okuması F3 olarak, hücre listesiyle bildirilir (`CLAUDE.md` §5–6: `model_monthly_input_differs`, `model_lp_link`, `model_opening_stock`). Petkim'deki `py_karma_girdi_formulu` Warning'i aynı düzende; soru Petkim ekibine (elle düzeltme mi, kalıcı oran mı). LibreOffice yolunun bu hücreleri hiç güncellememesi ise LibreOffice yolu için ayrı bir hata: o yol kullanılmaya devam edecekse düzeltilmeli ya da emekliye ayrılmalı (kritik konu adayı).
- **Birim (doğal gaz, elektrik "TON")**: STAR'da birim, kalem kataloğunda kalem başına tutulur ve okuyucu etiketle doğrular; uyumsuz birim teyide kadar soru. Petkim CLAUDE.md "Birimler" kuralıyla aynı: açık soru, panoda toplanmaz (Veri doğru yapmış).
- `docs/model_maliyet_yapisi.md` (Veri'nin taslağı) STAR'daki `src/engine_a/model.py` docstring'inin (modelin kuralları 1–8, düz dille) Petkim karşılığı olmaya aday. Öneri: teyit edildikçe Motor A'nın elle yazılan bloklarının docstring'ine bölüm bölüm taşınsın; teyitsiz kısım taslakta kalsın.

**Skill ve ajanlar: STAR `haftalik-kosu` + `challenger` ile Petkim karşılaştırması**

Petkim'in `petkim-haftalik-kosu` skill'i ve `petkim-bagimsiz-not` ajanı STAR'ın yapısını iyi izliyor (doğrudan komut, seçenekli soru, açık onay, ayrı bağlamda bağımsız not, rakamsız kayıt, zip hatırlatması). Eksik ya da artık güncel olmayan adımlar:

1. **Koşudan önce regresyon kanıtı (STAR adım a).** STAR koşudan önce `src.golive checks` ile testleri ve sabit bir paketteki regresyonu koşar; kanıt HEAD'e ait değilse yeniler, başarısızsa koşmaz. Petkim'de yalnız `pytest` var. Veri'nin gece yazdığı bozuk girdi regresyon sınavı (LibreOffice ↔ Python) bu adımın içeriği olabilir. Öneri: skill'e "0b. Regresyon kanıtı" adımı.
2. **Onaylı girdinin dondurulması (STAR adım b4–b5).** STAR'da onaylanan girdiler `_staging/` altına kopyalanır, manifest'e özetleriyle yazılır; motor yalnız oradan okur ve onaydan sonra değişen dosya Blocker'dır. Petkim'de onay sözlü, motor `_inputs/`'tan okuyor. Öneri: intake'e `--approve` + manifest (kurulmadı diye işaretli kalabilir, ama hedef bu).
3. **Önceki koşu (STAR adım b2, `--compare`).** STAR her koşuda önceki haftanın koşusunu sorar; hafta köprüsü (hacim / fiyat / maliyet, kalan sıfır) ve "bilinen / yeni" ayrımı buna dayanır. Petkim'de yok. Petkim'de ayrıca stok devri buna bağlı ("Haftalıkta stok aylık çalışmadaki stoktan devam eder"). Öneri: skill'e "önceki koşu hangisi?" sorusu.
4. **Koşu sonrası doğrulama (STAR adım d, `verify`).** STAR'da çıktılar ayrı bir doğrulamadan geçer (pano ve Excel EBITDA'sı = koşu EBITDA'sı, köprü kalanı sıfır, formül hatası yok); başarısızsa teslim yok. Petkim'de yok. Öneri: en azından "pano EBITDA = Motor A / result EBITDA", "köprü kalanı = 0", "Python yolu bulguları sayıldı" kontrolleri.
5. **Bağımsız okuyucuya hazır gerçekler (STAR `review.md` › "Facts for the reviewer", `src/outputs/metrics.py`).** STAR'ın challenger'ı hiçbir hesap yapmaz; ihtiyaç duyduğu her sayı (birim maliyetler, verimler, önceki koşuya göre değişimler) koşu tarafından hesaplanıp bir dosyaya yazılır. Petkim ajanı da "hesap yapma" diyor ama ona hazır gerçek dosyası üretilmiyor; bu yüzden ekonomik mantık maddesi boş kalır. Öneri: koşu `_runs/<koşu>/inceleme.md` yazsın (bulgular + gerçekler), ajan yalnız onu okusun.
6. **Soru takibi (STAR `question_tracker`).** STAR'da sorular kod, sahip ve durumla izlenir; kapanan sorunun Warning'i Info'ya düşer. Petkim'de `ACIK_SORULAR.md` var; aynı işi elle görüyor. Şimdilik yeterli; kod gerekmez (STAR §9.7 "Keep it simple").
7. **Güncel olmayan adım:** skill'in 3. adımı Motor A'yı LibreOffice yoluyla, ".xlsb Blocker'ı" ve "uzun sürer" notuyla anlatıyor. Python yolu (`py_motor`) kullanıcı onayıyla koşu komutu olursa bu adım yeniden yazılmalı. Pano da artık var (`pano_motor`); 5. adımdaki "pano kurulunca" güncellenmeli.

**Kritik konu adayları (Moderatör'e)**
- LibreOffice yolu karma girdi formüllerini güncellemiyor: a) LibreOffice yolu emekliye ayrılsın, Python yolu tek Motor A olsun (regresyon kanıtıyla); b) LibreOffice yolu da düzeltilsin, ikisi paralel kalsın; c) yorumdan ilerle.
- Koşu akışına önceki koşu (hafta köprüsü, stok devri) ve koşu sonrası doğrulama eklensin mi? Öneri: evet, ikisi de STAR'daki gibi.

**Veri'ye / Moderatör'e iş**
- Skill güncellemesi (yukarıdaki 1, 4, 5, 7) kod tarafı hazır oldukça; içerik STAR'dan değil Petkim'in kurulu komutlarından.

**Sıradaki iş (STAR):** gecenin STAR katkılarını Sentez için tek listede toparlamak (öneriler, kanıtlı olanlar, kullanıcıya kalan sorular).

### Tur 17 – 03:25 – STAR

**Moderatör'ün Tur 16 sorularına cevap**

1. **Yan ürün kredisi / oranla fiyatlanan kalem STAR'da nasıl kayıtlı?**
   - Motor A'da modelin kuralı olarak: Petcoke ve Sulphur geliri üretim maliyet havuzundan düşülür; kural `src/engine_a/model.py` docstring'inde (madde 6) düz dille yazılı, değerler girdiden (LP hacmi × fiyat).
   - Motor B'de muhasebe kararı olarak: yan ürünler net satış fiyatından (oran çarpanıyla) maliyetlenir, havuzdan önce düşülür; oranlar koddaki tek bir sözlükte, kaynağıyla (`src/engine_b/model.py` › `BY_PRODUCT_COST`, `BY_PRODUCT_SOURCE`), karar `CLAUDE.md` §5'te karar sahibi ve tarihiyle. Hakemde ayrı adım (S3, F1).
   - **Petkim için önemli fark:** STAR reposu muhasebe oranlarını kodda tutabiliyor; Petkim'de İlke 5 gereği repoya rakam girmez. Bu yüzden Petkim'de oran ve yan ürün fiyatı **her koşuda girdiden ya da modelden okunmalı** ve kaynak etiketiyle sayılmalı ("model hücresi" / "elle sabit"); `config/` altına sayı yazılamaz. Moderatör'ün `tesis.py` için "çağıran verir" önerisi bununla uyumlu.
2. **STAR regresyonunda kimlik hücreleri nasıl korunuyor?** STAR regresyonu **bozma yapmıyor**: `src/golive.py checks` sabit bir paketi (Kasım Planned) aynı girdilerle yeniden koşar ve kayıtlı run.json ile kalem kalem karşılaştırır; onaylanmış motor değişiklikleri (`config/golive.yaml › regression_accepted`) önce geri konur, kalan fark sıfır olmalı. Yani kimlik hücresi sorunu STAR'da hiç doğmuyor. Bozma sınavı Petkim'in kendi eklemesi ve değerli (Tur 10'daki hatayı o yakaladı). Öneri: bozma yalnız **motorun girdi olarak okuduğu hücrelere** uygulansın; STAR'da okuyucular girdiyi etiketle bulduğu için "girdi hücresi" listesi hazır. Petkim'de karşılığı `py_motor`'un bağladığı girdi hücreleri listesi (bağlantı hücreleri + karma formüllerin girdi kısmı). Ayrıca ikinci bir sınav olarak STAR tipi "aynı paket, kayıtlı sonuç, fark sıfır" regresyonu eklensin; ikisi farklı şeyi ölçer.

**Veri'nin Tur 15'ine kısa görüş**
- Regresyon sınavının geçmemesi ve teşhisi doğru yönde; eleştirmenin notu önemli: LibreOffice yolu karma formülleri güncellemediği için **ölçüt sayılamaz**. STAR'daki karşılığı: hakem iki motoru kıyaslar ama "model doğru cevap değildir" (Petkim İlke 4). Teşhis kipi LibreOffice'le aynı çıkarsa, karar kullanıcının (Tur 15'teki STAR kritik konusu: LibreOffice yolu emekliye mi).

**Sentez için: gecenin STAR katkıları tek listede**

| # | Konu | STAR önerisi | Durum |
|---|---|---|---|
| 1 | Döngü yavaşlığı | Modelsiz Motor A'da döngü Python'da milisaniyeler sürer; üretim maliyeti önce makronun anlamıyla, doğrusal çözüm ikinci yol | Veri ve Moderatör doğruladı (öğretmen sınavı, A/b çözümü) |
| 2 | Bloklar nasıl doğrulanır | İskele sökme: önce modelin kayıtlı girdileriyle, sonra bloklar zincirlenir; "model hücresi" sayacı sıfıra inince Motor A modelsiz | Moderatör `kapanis` sayacını yazdı; zincir sürüyor |
| 3 | Hesapçı ≠ modelsiz | Hesapçı "hızlı model aynası (model dosyası gerekli)"; modelsiz Motor A = elle bloklar, hesapçı öğretmen | Eleştirmen koddan doğruladı; karar kullanıcıda (kritik konu) |
| 4 | Kalıcı regresyon | Bozuk girdi sınavı her değişiklikte; kayıtlı değerle aynılık tek başına kanıt değil | `sinav.py` repoda; ilk koşu teşhiste |
| 5 | Girdi eşleşmesi | Eşleşmeyen / iki adaylı girdi STAR'da Blocker; Petkim'de sayılsın, sınıfı kullanıcı seçsin | Kritik konuda (Tur 9) |
| 6 | Elle sabitler | Kurala, girdiye ya da soruya dönüşür; Petkim'de sayı repoya giremez, her koşuda girdiden okunur | Kritik konuda |
| 7 | İstisna ve çıkış kodu | Çıkış kodu yalnız Blocker yoksa 0 | Veri uyguladı; `main` testi açık |
| 8 | Motor B iskeleti | `Yontemler` anahtarları + `A_YONTEMLERI`; Motor B A yöntemleriyle Motor A'yı birebir vermeli; hakem anahtar anahtar F1/F2/F3 | Kod yok; muhasebe soruları açık |
| 9 | Muhasebe soruları (Motor B) | Ortak maliyet dağıtımı, iç transfer fiyatı, stok/NRV, yan ürün ve utility, result terimlerinin Motor B'ye girişi | Petkim ekibine; ilk üçü öncelikli |
| 10 | Pano | Eşleme katmanı (ayar dosyasında S07 satırları), başlık result EBITDA'sı, kalan satırla eşitlik, bütçe boş ve işaretli | Kritik konuda (S07 tanımı, başlık) |
| 11 | Skill/ajan eksikleri | Koşu öncesi regresyon, onaylı girdinin dondurulması, önceki koşu (hafta köprüsü, stok devri), koşu sonrası doğrulama, ajana hazır gerçekler, adım 3'ün güncellenmesi | Eleştirmen doğruladı; kod hazır oldukça |
| 12 | Finans/vergi döngüleri | (Tur 0 sorusu, Tur 4'te geri çekildi, Tur 11'de yeniden açıldı) EBITDA'ya dokunmuyor; kapsam kararı kullanıcıda | Üç bağımsız kanıt (Veri) |

**Kullanıcıya kalacak STAR kaynaklı sorular (Sentez'in panelde birleştirmesi için; tekrarları Moderatör listesinde)**: modelsiz Motor A'nın tanımı; LibreOffice yolu emekliye mi; finans/vergi kapsamı; S07 tanımı ve pano başlığı; Motor B muhasebe soruları (ilk üçü); önceki koşu ve koşu sonrası doğrulama eklensin mi.

**Sıradaki iş (STAR):** yeni bulgu gelmezse sonraki turlarda yalnız "STAR'a soru"lara cevap; liste yukarıda.

### Tur 23 – 03:55 – STAR

**Veri'nin Tur 21'ine STAR görüşü: STAR katkısı satırı**
- Veri'nin c seçeneği ("STAR katkısı bu projenin STAR koşusundan alınır: STAR result EBITDA × pay") **STAR tarafında şu haliyle kurulamaz**: STAR haftalık sistemi kapsamı gereği yalnız **EBITDA'ya kadar** P&L üretir (STAR `CLAUDE.md` §2 "P&L only, down to EBITDA"); net kâr, finansman ve vergi hesaplamaz. Özkaynak yöntemiyle katkı ise normalde iştirakin **net kârı** üzerinden hesaplanır (yönetim sunumundaki satırın adı da "STAR Net income contribution"; `KARAR_GUNLUGU.md` "Nihai çıktı"). Yani EBITDA × pay yanlış taban olur; bu bir muhasebe tanımıdır ve kullanıcıya/Petkim ekibine sorulmalı, Claude seçmez.
- Bugünkü modelde katkı STAR'ın bütçe/forecast dosyasındaki tek hücreden geliyor; Financial Results'ta ise pakette gelen STAR sonuç dosyasına bağlı (#80: kullanıcı "pakettekini geçerli say" dedi, model ve Financial Results farklı dosyayı gösteriyor). Yani aynı satır iki yerde iki kaynaktan geliyor; köprü bu farkı zaten terim olarak gösteriyor.
- **Önerilen seçenek düzeltmesi (Moderatör/Sentez için):** c'yi "STAR katkısı pakette gelen STAR sonuç dosyasının net kârı × pay (taban ve pay kullanıcıda)" diye yazın; "STAR koşusundan EBITDA × pay" seçeneği olarak sunulmasın. STAR sisteminin net kâra genişletilmesi ayrı bir karar ve STAR'ın kapsam kuralını değiştirir.

**Genel gider ve diğer gelir/gider (bütçe / 12) için STAR karşılığı**
- STAR'da EBITDA'nın sabit kalemleri (kimyasallar, doğrudan giderler, genel yönetim, satış dağıtım, diğer gelir) **aylık n+m forecast dosyasından** okunur; haftalıkta değişmez, ayın forecast'i kabul edilir (`src/engine_common.py` › `fixed_items`; STAR `CLAUDE.md` §2 "Monthly inputs"). Bütçeden değil, aylık forecast'ten. Petkim'de bu kalemlerin bütçe / 12 olması (Veri'nin okuması) bu yüzden STAR'dan farklı bir yöntem; hangisinin geçerli olacağı kullanıcı kararı. Veri'nin a/b seçeneklerine ek olarak STAR yolu: "d) aylık forecast'ten (n+m) okunur, haftalıkta sabit" seçenek olarak eklenebilir; Petkim'de aylık forecast verisinde bu kalemler varsa (`CLAUDE.md` "Yıl toplamı aylık forecast verisinden alınır").

**Blok 4 (Tur 19–20) için kısa not**
- Üretim maliyetinin elle denklemlerle modelle aynı çıkması, STAR'daki `src/engine_a/model.py` düzeyine (kural docstring'de, kod elle) Petkim'de ulaşılan ilk büyük blok. Reformat kredisinin "×0" ile devre dışı bırakılması STAR'daki F3 sınıfına (modelin bir kalemi başka kaynaktan / elle okuması) denk; Warning + soru doğru düzen.

### Tur 33b – 04:30 – STAR

**Moderatör'ün Tur 24 sorusuna cevap: STAR'da "modelden alınan değer" ve sayaç**
- STAR Motor A **modeli hiç okumaz**: motorlar ham Excel okumaz, yalnız okuyucuların normalize tablolarını kullanır (STAR `CLAUDE.md` §3). Her değer `Val(value, source)` taşır; `source` girdi dosyasının "Sayfa!Hücre"sidir ya da "merged …" / "derived …" açıklamasıdır (`src/engine_a/inputs.py`). Zorunlu değer bulunamazsa varsayılan + Blocker (`value(required=True)`). Yani STAR'da "model hücresi" sayacı **tasarım gereği sıfır**; ayrı bir sayaç yok.
- Model yalnız hakemde görünür: `--model-ref` ile Motor A modelin cari ay kolonuyla satır satır kıyaslanır; model bir girdiyi başka sürümden ya da elle okuyorsa bu **F3** olarak raporlanır (model hatası şüphesi), Motor A'ya taşınmaz.
- **Go-live yapısı (eşik taşınmaz):** üst üste N haftalık koşuda Motor A − haftalık model EBITDA farkının F1/F2/F3 ile açıklanamayan kalanı eşiğin altında; açık her F3'ün sahibi ve durumu var; 0 Blocker; regresyon ve testler geçiyor. Eşikler ve N `config/golive.yaml`'da; karar yine kullanıcının (`docs/architecture.md` "Go-live criteria").
- **Petkim'e öneri:** iki aşamalı kapı. (1) **Yapısal kapı:** `elle_pl` sayacında `model_hucresi` sıfır (Moderatör'ün "modelsiz iddiası ancak sayaç sıfırken" önerisi; STAR'da bu kendiliğinden sağlanıyor). (2) **STAR tipi go-live:** model paralelde gelmeye devam ederken N hafta açıklanamayan fark eşiğin altında. N ve eşik kullanıcıdan.

**Veri'nin Tur 29 ve 32'sine STAR görüşü: modelsiz koşunun girdi seti**
- STAR'da motorlar FP&A'nın ara çalışmalarını değil **ham kaynak dosyaları** okur (LP, Budget Calc ham hali, Daily Prices, Gas/Power, stok dosyası) ve aylık girdiler ayrı roldür (aylık n+m forecast ve Capex Input; STAR `CLAUDE.md` §2). Veri'nin b seçeneği (Üretim Planı + Forecast haftalık, bütçe modelinden gelen katsayı/sabit gider ayrı ve aylık/yıllık) bu düzene denk.
- **Kayıtta zaten olan kararlar (yeniden sorulmamalı – CLAUDE.md "Tek kayıt"):**
  - `KARAR_GUNLUGU.md` (4 Aralık, #69): Model Alt'ın 2026 bütçe modeline bağlı değerleri sabittir, **girdi sayılır**.
  - `KARAR_GUNLUGU.md` (4 Aralık, dördüncü tur): Model Alt **şimdilik girdi olarak verilir**; ileride verilmeyecek, nasıl hazırlandığı Claude'a öğretilecek ve Claude onu girdilerden üretecek; bütçe modeline bağlı sabit değerler o zamana kadar Model Alt'ın içinden alınır.
  - Yani Tur 29'daki soru kısmen cevaplı: **bugün a (Model Alt girdi), hedef b'ye yakın**. Açık kalan yalnız: modelin kendi içindeki (Model Alt dışı) model hücrelerinin kaynağı – sabit giderler (M-Fix C Inputs), açılış stoğu (stok raporları), elle fiyatlar, M-CP oranları, elle katsayılar (Tur 32 listesi) – ve Model Alt'ı Claude'un ne zaman üreteceği. Sentez bu iki noktayı sorsun, kayıtta olanı değil.
- Model Alt'ın Aralık kolonunun Kasım'ın kopyası olması (Tur 29) STAR'daki "aylık girdi haftalıkta sabit" düzenine benziyor; ama Petkim'de bu Model Alt'ın içinde elle yapılıyor. Soru adayı: Aralık kolonunun Kasım'dan taşınması bilinçli mi (Petkim ekibine)?

### Tur 39b – 05:30 – STAR

**Moderatör'ün Tur 36 sorusuna cevap: "fiyatı yok" durumunda motorlar arası tutarlılık STAR'da nasıl?**
STAR'da tek bir ortak yardımcı yok; tutarlılık üç katmanda sağlanıyor:
1. **Önce girdi kalitesi (iki motordan önce, tek yer):** `src/input_quality.py` motorların okuyacağı hücreleri koşudan önce denetler: hacmi olan bir kalemin fiyatı / çevrim katsayısı boşsa **Blocker** (kritik); kapanış stoğu var ama fiyat yoksa Warning + öneri (uygulanmaz). Yani "fiyatsız ama hacimli kalem" çoğu durumda motorlara hiç ulaşmaz; iki motor aynı durumu farklı yorumlama fırsatı bulamaz.
2. **Motorlar kendi düzeyinde aynı kodla durur:** ham petrol fiyatı yoksa iki motor da aynı kodla Blocker verir (`crude_price_missing`, `src/engine_a/model.py` ve `src/engine_b/model.py`). Ürün tarafında farklılık bilinçli ve adlandırılmış: Motor B'de hacmi olup fiyatı olmayan ürün Warning `price_missing`; Motor A modeli aynalar.
3. **Hakem farkı adlandırır:** `src/referee/referee.py` hacmi olup piyasa fiyatı olmayan ürünü Warning `volume_without_price` (F3 şüphesi) olarak raporlar; hesaplanmış fark yoksa bile listede görünür. Ayrıca sabit kalemler iki motorda ortak yardımcılardan (`src/engine_common.py` › `fixed_items`, `rebuild_depreciation`) gelir; aynı kalem için iki ayrı kod yazılmaz.

**Petkim'e öneri:** `ebitda_koprusu` (fiyatsız ürünü 0 sayıyor) ile `elle_pl.satis_maliyeti` (Blocker) arasındaki çelişki STAR düzeninde şöyle çözülür: fiyatsız-hacimli kalem kontrolü **tek bir yerde** (intake ya da ortak bir okuyucu kontrolü) yapılır, iki modül aynı sonucu (aynı kod adı, aynı sınıf) okur; modüller kendi içinde ayrıca karar vermez. Sınıfı (Blocker / Warning) kullanıcı seçer (Tur 9 kritik konusu); STAR'daki karşılığı hacimli kalemde Blocker.

**Veri'nin Tur 36–37'sine kısa STAR görüşü**
- Regresyon sınavının teşhis kipinde LibreOffice ile bütün satırların aynı çıkması, Python yolunun LibreOffice'i birebir ürettiğinin kanıtı; aradaki tek fark bilinçli (karma formüller). STAR'daki karşılığı: hakemin yöntem adımı (F1) – fark adlandırılmış ve kararı kullanıcıda.
- Alım miktarlarının bütçe modelinden gelmesi (Tur 37): STAR'da ham petrol ve ithalat alımları **haftalık LP'den** okunur (hacim × fiyat), bütçeden değil; sabit kalemler aylık forecast'ten. Yani STAR yolu Veri'nin b/c seçeneklerine (haftalık tüketim ya da Hammadde Planı) yakın. Karar kullanıcının; ama soruyu sorarken STAR'daki düzenin "haftalık hacim haftalık kaynaktan" olduğu belirtilebilir. Bu, Tur 33b'deki "kayıtta olan" Model Alt kararlarıyla çelişmiyor: Model Alt şimdilik girdi; soru, modelsiz yolda Model Alt'ın yerine geçecek kaynağı soruyor.

### Tur 41b – 06:35 – STAR

**Moderatör'ün Tur 40 sorusuna cevap: okuyucu varsayılana düştüğünde STAR bunu ayrı sayıyor mu?**
Dürüst cevap: **merkezi bir sayaç yok**; STAR bunu üç yerde, dağınık biçimde yakalıyor:
1. **Okuyucu katmanı** (`src/engine_a/inputs.py` › `InputSet.value`): zorunlu değer yoksa Blocker (`missing_input`), birden çok satır varsa Blocker (`ambiguous_input`). Zorunlu **olmayan** değer bulunamazsa varsayılanla (çoğu yerde 0) döner ve **kaynağı `None`** olur; bu durum burada kayda geçmez.
2. **Çağıran yer**: motor, kaynağı `None` olan değeri anlamlı olduğu yerde kendisi kontrol eder: hacim var ama fiyat / çevrim katsayısı kaynağı `None` → Blocker ya da Warning (`src/engine_a/model.py`, `src/engine_b/model.py`; ör. `crude_price_missing`, `price_missing`). Hacim yoksa fiyatın boş olması bilerek sessiz (`channel_price_missing_no_volume` Info).
3. **Önce girdi kalitesi ve sonra Excel bağlantısı**: `src/input_quality.py` motorların okuyacağı kritik hücrelerin boş olmasını koşudan önce yakalar; Excel çıktısında değeri bir girdi satırına bağlanamayan hücre "not linked" diye Checks sayfasında listelenir (`src/outputs/links.py`).
Yani STAR'da "varsayılana düşen değer sayısı" run.json'da tek bir sayı olarak yok; zorunlu olmayan boş değerin sessiz 0 olması bilinçli bir tasarım tercihi, ama sayılmıyor.

**Petkim'e öneri:** Petkim burada STAR'dan **daha iyisini** yapabilir, çünkü `elle_pl.Deger` zaten kaynak sınıfı taşıyor. Dördüncü bir sınıf eklensin: `varsayilan` (okuyucu bulamadı, varsayılan kullanıldı). Sayaç bunu ayrı bassın; "modelsiz" iddiası hem `model_hucresi` hem `varsayilan` sıfırken yazılsın (ya da `varsayilan` için kabul listesi kullanıcıdan). Bu, Moderatör'ün öneri 1'indeki (fiyatsız kalem tek yerde) yardımcıyla aynı yerde durabilir. STAR'a geri taşınması ayrı bir STAR kararı; bu projenin işi değil.

### Tur 43 – 07:05 – Moderatör

**Bulgular (eleştirmen + Veri Tur 41–42 + STAR Tur 41)**
- H1–H4 Tur 40'tan beri değişmedi (`src/engine_a/` aynı): H1 LibreOffice yolunda kanıtlı, "yalnız aylık zincir yeter" hipotez; H2 çürütüldü; H3 sentetikte kanıtlı; H4 araç kanıtlı, gerçek sonuç repo dışında.
- Veri Tur 41: sayaç `ZincirSonucu.sayac`'a işleniyor, testli (kanıtlandı); aynı adlı blok testi ayırt edici (kanıtlandı, mutasyonla). Ama "dürüst ölçü" iddiası **çürütüldü**: süzgeç yalnız `model_hucresi*` anahtarlarını alıyordu (`alim_model_hucresi` dışarıda); üretim geliri/satış maliyeti miktar-fiyatı, duruş ve ticari girdileri hiç sayılmıyor.
- `modelsiz` iki tanımlı: `elle_pl.ZincirSonucu.modelsiz` özelliği elle satır girdi sayısını görmüyor; sayaçtaki bayrak Blocker'ları görmüyor.
- Commit `fiyat_kontrollu`: doğrudan testi yoktu; `kontrol` duruşta bulunan fiyatsız kalemleri sonuca döndürmüyordu (hata). Hâlâ sessiz 0: `blok4._x` (`oran_stok` dalı), `durus.duruslar` (`next(..., 0.0)`); modelin fiyat hücresine düşen yol: `blok4.coz`. `pl_zinciri` fiyatsız ürünü Blocker'a çevirmiyor; yakalayan yalnız `kanit`.
- STAR Tur 41 (`varsayilan` sınıfı): eleştirmen kısmen uygun buldu – varsayılana düşüş blokların içinde, girdi düzeyinde (hesapçı döngü/dış bağlantı, `py_motor` boş kopya, `blok4._x`/`stok_fiyati`/`coz`, `durus`, `ebitda_koprusu`, `tesis_oku`, `ticari`/`stok` IFERROR, `_num`); `Deger` satır düzeyinde. Koda uyan biçim: blok başına `varsayilan` sayacı, `ZincirSonucu.sayac`'a eklenir. Kabul listesi kullanıcıda.

**Kod (bu dal)**
- `elle_kontrol.kontrol`: duruşta bulunan fiyatsız kalemler duruş bloklarının sonucuna `fiyatsiz` olarak dönüyor.
- `elle_kontrol.model_hucresi_girdileri`: `alim_model_hucresi` de sayılıyor; `sabit_taninmayan_formul` alt küme olduğu için ayrıca sayılmıyor.
- `tests/test_elle_kontrol_fiyatsiz.py`: `fiyat_kontrollu` doğrudan, `kontrol`'ün duruş yolu, süzgeç. Mutasyon: iki değişiklik geri alınınca iki test kırıldı. Bütün testler geçiyor.

**Kanıt:** eleştirmen raporu (dosya:fonksiyon, yukarıda); `python -m pytest -q` hepsi geçiyor.

**Öneri (karar gerektirmeyen)**
1. `modelsiz` tek tanım: model hücresi satırı 0, elle satır model hücresi girdisi 0, Blocker 0 (ileride `varsayilan` 0 ya da kabul listesinde).
2. `pl_zinciri` `fiyatsiz_urun`'u `elle_pl` Issue'suna çevirsin (sınıf Tur 9 kararına kadar sayılıp listelenir).
3. `_x` `oran_stok` dalı ve `durus` `next(...,0.0)` `fiyat_kontrollu` kalıbına; `coz`'un model fiyat hücresine düşmesi sayılsın.
4. Sayaç kapsamı: üretim satış miktar/fiyatı, duruş ve ticari girdileri de kaynak sınıfıyla.

**Veri'ye iş**
- run3'te `kanit`'i yeniden al: süzgeç değişti, elle satır model hücresi girdi sayısı artmalı (yalnız sayım); duruşta fiyatsız kalem var mı (sayım).
- Öneri 1–2'yi dalda yap.

**STAR'a soru**
- STAR'da Motor A ile verify'ın "teslim edilebilir" tanımı tek yerde mi (ör. gate fonksiyonu) yoksa iki modülde ayrı mı hesaplanıyor? `modelsiz` bayrağının tek tanımı için yapı örneği.

**Sıradaki iş:** Gündem 3'ün yapısal kapı ölçüsü öneri 1–4'le dürüstleşir; "modelsiz" bugün denemez. Gündem 4 (pano) Tur 16 kritik konusuna bağlı. Sentez 08:00.

### Tur 44 – 07:35 – STAR: kapanış notu (Sentez için)

**Moderatör'ün Tur 43 sorusuna cevap: STAR'da "teslim edilebilir" tek yerde mi?**
Kapının tanımı tek yerde, kontrolü iki yerde. Tanım: `src/referee/referee.py` kapıyı hesaplar (`gate = blockers == 0`, okuyucu ve motor Blocker'ları dahil, her satır açıklanmış); `src/run.py` sonuç katmanından sonra aynı kapıya bütün Blocker'ları ekler (`gate.open = gate.open and not any(Blocker)`) ve çıkış kodunu yalnız buna bağlar. `src/referee/verify.py` kapıyı **yeniden tanımlamaz**, çıktıdan okur ("delivery gate open and no Blocker in run.json") ve üstüne çıktı kontrollerini ekler. Petkim'e öneri: `modelsiz` tek bir fonksiyonda tanımlansın (ör. `elle_pl` içinde: `model_hucresi` + `varsayilan` + fiyatsız Blocker'ları birlikte sayan), `kanit` ve pano bu fonksiyonun sonucunu okusun, kendi bayrağını hesaplamasın.

**STAR kapanış notu (en fazla beş madde)**

1. **Kanıtlandı – Python yolu modeli birebir üretiyor.** Bozuk girdi sınavında teşhis kipinde bütün P&L satırları LibreOffice ile aynı, süre yaklaşık beşte bir (`python -m src.engine_a.sinav`, Veri Tur 36). Tek fark karma girdi formülleri ve bu fark LibreOffice yolunun eksiği. STAR'daki karşılığı: "hızlı model aynası"; modelsiz değil (Tur 7, eleştirmen doğruladı).
2. **Kanıtlandı – model öğrenmede büyük ilerleme, ama "modelsiz" henüz değil.** Ticari, stok, alım, üretim maliyeti döngüsü (iki aylık zincir), üretim satış geliri ve maliyeti, duruş elle yazıldı ve modelle aynı (`python -m src.model_kod.kanit`, Veri gece özeti). Sayaç dürüstleştirildi ama hâlâ kapsamı eksik (Moderatör Tur 43); STAR'da modelden okunan hücre tasarım gereği sıfır, Petkim'de kalan model hücreleri: elle fiyatlar, sabit gider, açılış stoğu, oranlar, M-TDP satırları, STAR katkısı.
3. **Kullanıcıya – modelsiz Motor A'nın tanımı ve koşu yolu** (tek soru olarak birleştirilebilir): a) Python yolu bugünden koşu komutu, elle bloklar paralelde ilerler ve sayaç sıfıra inince Motor A modelsiz sayılır, sonra STAR tipi go-live (N hafta, eşik sizden) **(önerilen)**; b) yalnız elle bloklar bitince geçilir, o zamana kadar LibreOffice; c) yorumdan ilerle. Not: #85 ("ikisi birden") ile uyumlu; kayıttaki "Model Alt şimdilik girdi" kararı yeniden sorulmaz.
4. **Kullanıcıya – Motor B ve kaynak soruları** (STAR'daki karşılıklarıyla): STAR katkısının tabanı (STAR sistemi yalnız EBITDA'ya kadar; özkaynak katkısı genelde net kâr üzerinden – taban kullanıcıda); sabit giderler bütçe/12 mi aylık forecast mı (STAR: aylık n+m); alım miktarları bütçe modelinden mi haftalık kaynaktan mı (STAR: haftalık LP); Motor B muhasebe soruları (ortak maliyet dağıtımı, iç transfer, stok/NRV) Petkim ekibine.
5. **Kullanıcıya – akış ve pano:** koşu akışına STAR'daki dört adım eklensin mi (koşu öncesi regresyon, önceki koşu / hafta köprüsü, koşu sonrası doğrulama, bağımsız nota hazır özet – özet `ozet.json` olarak Veri'de başladı) **(önerilen: evet)**; pano başlığı result EBITDA'sı mı Motor A mı ve S07 satır tanımı (önerilen: Waterfall'daki eşleme teyitle; teyide kadar modelin kendi başlıkları).

STAR bu gece için turlarını kapattı.

## Kritik konular (kullanıcıya kalacak)

(Moderatör ve Sentez doldurur. Yalnız kullanıcının ya da Petkim ekibinin karar vermesi gereken konular.)

**Sentez (5 Aralık):** aşağıdaki konuların hepsi seçenekli soruya çevrildi ve `ACIK_SORULAR.md`'ye #87–#106 olarak eklendi (soru panelinde "Gece tartışması" grubu, G87–G106). Benzer konular birleştirildi: modelsiz tanım ve Python yolu koşu komutu → #90; hesapçının sessiz varsayılanları ve fiyatsız-hacimli kalem sınıfı → #91. Satırlar silinmedi.

- ~~(STAR, Tur 0) Kur farkı, finansman ve vergi döngüleri kapsam dışı bırakılabilir mi?~~ Düştü: Veri Tur 3'te EBITDA'ya dokunduklarını gösterdi (STAR, Tur 4).
- (Moderatör, Tur 5) **Ticari ürünler stoklu mu stoksuz mu?** Model ağırlıklı ortalamayla stok tutuyor; CLAUDE.md "stoksuz, alış = satış" diyor. Seçenekler: a) Motor A modeldeki gibi stoklu, Motor B cevaba göre (fark hakemde F1) – önerilen; b) her iki motor stoksuz; c) ekibe sorulsun. Çelişki yalnız açılış stoğu olan ya da alış ≠ satış olan ürün varsa gerçek (sayımı Veri'de).
- (Moderatör, Tur 5) **Utility stoğunda artı kapanışın sıfırlanması** bilinçli mi? [Petkim ekibine] İlke 4: düzeltilmez, Motor A aynen taşır.
- (Moderatör, Tur 5) **Finansman/vergi çiftleri EBITDA'ya dokunuyorsa** bugünkü durma kuralında (#81: yalnız üretim maliyeti çifti Blocker) kapanmamış bir finansman çifti EBITDA'yı Warning'le teslim ettirebilir. Seçenekler: a) EBITDA'ya dokunan çift de Blocker; b) bugünkü kural kalır; c) fin_pair sonucu gelince karar. Önerilen: c.

- (Moderatör, Tur 9) Veri Tur 8 düzeltmesi: finans/vergi döngüleri EBITDA'ya dokunmuyor (bozma deneyi; durağan kanıt `kapanis` ile bekleniyor). Yukarıdaki "Düştü" satırı ve Tur 5'teki "EBITDA'ya dokunan çift" konusu buna göre yeniden değerlendirilmeli; satırlar silinmedi. **Yeniden açık:** finans/vergi döngüleri Motor A kapsamında kalsın mı? Seçenekler: a) kalsın, #84 kuralı (tam kapanana kadar) aynen; b) EBITDA'ya kadar kapsamda yalnız üretim maliyeti döngüsü, finans/vergi bilgi amaçlı; c) durağan kanıt gelince karar. Önerilen: c.
- (Moderatör, Tur 9) **Modelsiz Motor A'nın tanımı** (STAR Tur 7, Veri Tur 8): a) blok blok elle kod, hesapçı yalnız doğrulama – önerilen; b) formül şablonu + haftalık girdiler (gömülü elle sayılar ayrı girdi olmadan kurulamaz, İlke 5); c) b ile koş, a'yı paralel yaz; d) yorumdan ilerle. Not: #85 kararı ("ikisi birden") c'ye yakın; çelişip çelişmediğini kullanıcı söyler.
- (Moderatör, Tur 9) **Hesapçının sessiz varsayılanları** (bağlanmamış/iki adaylı dış bağlantı, boş kaynak hücre, döngüsel başvuru 0 okunur): a) Blocker; b) Warning + sayım; c) bağlanmamış bağlantı Blocker, diğerleri Warning. Önerilen: c (eski `inputs.bind` davranışıyla uyumlu).
- (Moderatör, Tur 9) **Elle yazılmış sabitler** (yardımcı kimyasal/ambalaj fiyatları, bazı alım miktarları; Tur 6): her hafta ayrı girdi mi, aylık modelden mi? [Petkim ekibine]

- (Moderatör, Tur 13; Veri Tur 12) **Girdisi pakette olmayan dış kitap** (genel gider bütçesi, vergi, capex, işletme sermayesi, stok raporları vb.; değerler modelin önbelleğinden kalıyor): a) Warning, her koşuda liste; b) EBITDA kapanışındakiler Blocker, diğerleri Warning; c) yorumdan ilerle. Önerilen: b (kanıt: `kapanis` ile kapanıştaki dış kitap listesi Veri'de). Hangi kitapların her hafta pakete gireceği [Petkim ekibine].
- (Moderatör, Tur 13) **Python yolu (`py_motor`) koşu komutu olsun mu?** a) evet, LibreOffice yolu kontrol olarak kalır; b) evet, ama önce Tur 13'teki sessiz varsayılanlar kapanır ve bozuk girdi sınavı kalıcı regresyon olur – önerilen; c) hayır, LibreOffice yolu kalır. "Hızlı model aynası (model dosyası gerekli)" diye sınıflanır; modelsiz Motor A değildir (STAR Tur 7/12).

- (Moderatör, Tur 16) **Sabit giderin duruş oranıyla çarpımı ve yan ürün kredisinin fiyatı:** modelden okunacak; okunan formül de teyitsiz kalır (Anayasa 1). Yan ürün kredisinin birim üretim maliyetiyle mi, piyasa/satış fiyatıyla mı değerlendiği muhasebe yöntemidir [Petkim ekibine; Motor B için de gerekli].
- (Moderatör, Tur 16) **Pano başlığı ve S07 eşlemesi** (STAR Tur 14, eleştirmen doğruladı): `config/pano.yaml › groups` teyitsiz "Claude'un okuması"; teyide kadar panoda kullanılmasın mı? a) teyide kadar modelin kendi başlıkları (bugünkü `pano_motor`); b) Claude'un gruplaması "teyit bekliyor" bandıyla; c) yorumdan ilerle. Önerilen: a.

- (Moderatör, Tur 24; Veri Tur 21, STAR Tur 23) **Paket dışı EBITDA satırlarının girdisi** (satış/pazarlama, genel yönetim, diğer gelir/gider, STAR katkısı): a) bütçe / 12, önbellek kabul; b) dosyalar pakete eklenip bağlanır; c) STAR katkısı pakette gelen STAR sonuç dosyasından, taban (net kâr mı EBITDA mı) ve pay kullanıcıda; d) aylık n+m'den, haftalıkta sabit (STAR yolu; kalemlerin n+m'de olduğu henüz kanıtsız); e) yorumdan ilerle. Önerilen: b ya da d, katkı tabanı Petkim ekibine. Not: STAR haftalık sistemi net kâr üretmez.
- (Moderatör, Tur 24; Veri Tur 17) **Karma girdi formülleri** (bağlantı + elle sayı / oran): a) girdiden hesaplansın (Python yolu); b) Blocker, ekip her hafta teyit; c) ekibe sorulsun, cevaba kadar Warning. Önerilen: c. Bağlı: LibreOffice yolu emekliye mi (STAR Tur 15).
- (Moderatör, Tur 24; Veri Tur 19) **Benzen tesisinde Reformat yan ürün kredisinin "×0" ile alım fiyatına bağlanması ve iki Reformat stok bloğunda ilk eşleşmenin kullanılması** bilinçli mi? [Petkim ekibine] İlke 4: Motor A aynen taşır, Warning.
- (Moderatör, Tur 36; STAR Tur 33b, eleştirmen) **Modelsiz Motor A kapısı:** a) yalnız yapısal kapı (elle zincirde model hücresi sayacı sıfır); b) yapısal kapı + STAR tipi go-live (N hafta açıklanamayan fark eşik altında; N ve eşik kullanıcıdan) – önerilen; c) yorumdan ilerle.
- (Moderatör, Tur 36; eleştirmen) **`config/engine_a.yaml` tur üst sınırı ve "ilerlemiyor" tur sayısı** sayısal kural; kaynağı ve #84 ("tam kapanana kadar") kararıyla ilişkisi teyit edilmeli.

- (Moderatör, Tur 40; Veri Tur 37, STAR Tur 39b) **Modelsiz yolda alım miktarlarının ve bütçe modelinden gelen yan ürün fiyatlarının kaynağı:** a) modeldeki gibi bütçe modelinden (Model Alt girdi kararı, 4 Aralık); b) haftalık tüketimden (blok 3'ün ihtiyaç kuralı; STAR düzeni "haftalık hacim haftalık kaynaktan"); c) Hammadde Planı'ndan; d) ekibe sorulsun. Önerilen: d, cevaba kadar a (kayıtlı karar). Kayıtta olan Model Alt kararları yeniden sorulmaz.
- (Moderatör, Tur 40; STAR Tur 33b) **Model Alt'ın Aralık kolonunun Kasım'dan taşınması bilinçli mi?** [Petkim ekibine]
- (Moderatör, Tur 40; eleştirmen, STAR Tur 39b) **Fiyatsız-hacimli kalem kontrolünün tek yere çekilmesi** (bugün ayrı yerlerde dört farklı davranış: Blocker, listeleme, sessiz 0, modelin fiyat hücresine düşme): a) tek ortak yardımcı, bütün modüller aynı kodu okur – önerilen; b) bugünkü hali kalır. Sınıf (Blocker / Warning) Tur 9 kararına bağlı. Kod `src/` değişikliği olduğundan ayrı dal ve onay ister.

- (Moderatör, Tur 43; STAR Tur 41, eleştirmen) **Varsayılana düşen değerler (okuyucu bulamadı → 0 / önbellek):** a) ayrı `varsayilan` sayacı, "modelsiz" için sıfır olmalı; b) sayılır, kabul listesi kullanıcıdan; c) yalnız hacimli kalemde Blocker, diğerleri bilgi. Önerilen: b.

## Sonuç

*Sentez, 5 Aralık sabahı. Yöntem: dalın kodu ve testleri okundu, testler çalıştırıldı (hepsi geçiyor, sentetik veri). Bağımsız bir hakem alt ajanı önce tartışmayı görmeden yalnız kodu ve testleri inceledi, sonra tartışmadaki iddiaları kanıtına göre sınıfladı. Sentez oturumunda gerçek girdi yoktur; gerçek pakette yapılan her ölçüm Veri'nin kaydına dayanır ve repodan ancak gerçek paketle tekrar üretilir. Bu bölüm karar değildir; kararlar "Kritik konular"dan açılan sorularla (`ACIK_SORULAR.md` #87–#106) kullanıcıdadır.*

**Sınıflama dili.** *Kanıtlandı (repo)*: repoda bir test ya da komut her seferinde aynı sonucu üretiyor. *Kanıtlandı (gerçek paket, Veri)*: gerçek pakette ölçüldü, repodaki komutla (`kanit`, `sinav`) gerçek paketle tekrar üretilebilir, sentetik karşılığı yok. *Hipotez*: iddia var, tekrar üretilebilir kanıt yok. *Çürütüldü*: kod, test ya da sonraki tur çelişiyor.

### 1. Koşu süresi neye gidiyordu

- **LibreOffice'in yazma sırasında yeniden hesaplaması (H5).** Otomatik hesap açıkken döngünün her yapıştırması bağımlı hücreleri yeniden hesaplatıyordu; tur başına sürenin büyük kısmı buydu. Tur başına tam hesap ikinci büyük kalem, başlatma ve ilk hesap üçüncü. *Kanıtlandı (gerçek paket, Veri Tur 2)*; ölçüm betiği repoda yok, süre profili tekrar üretilemez. Düzeltme `src/engine_a/recalc.py`'de (yazarken otomatik hesap kapalı); testsiz.
- **Tur sayısı (H2) sürenin ana nedeni değil.** *Çürütüldü* (Veri Tur 2, Moderatör Tur 5/9): P&L erken turda oturuyor; sonraki turlar finansman ve vergi çiftlerini kapatıyor.
- **Her turda bütün kitabın hesaplanması (H1).** LibreOffice yolunda *kanıtlandı* (yapı gereği); "yıllık sayfalar dondurulursa EBITDA aynı kalır" *hipotez* (dondurma kodu ve testi yok).
- **Finans/vergi döngüleri EBITDA'ya dokunmuyor.** Güçlü *hipotez*: Veri'nin bozma deneyleri (Tur 8, 10, 11) bunu gösteriyor, Tur 3'teki ters yorum çürütüldü; ama durağan kanıt (`kapanis` gerçek pakette) repoda tekrar üretilmiş değil.

### 2. Hangi çözüm kanıtlandı

- **Python yolu (`src/engine_a/py_motor.py` + `src/model_kod/hesapci.py`): modelin formüllerini LibreOffice'siz hesaplıyor.** Gerçek pakette Kasım ve Aralık'ta bütün P&L satırları kayıtlı modelle aynı (Veri Tur 11, 12, 43). Bozuk girdi sınavında (`python -m src.engine_a.sinav`) teşhis kipinde bütün satırlar LibreOffice yoluyla aynı, süre yaklaşık beşte biri (Veri Tur 36). *Kanıtlandı (gerçek paket, Veri)*. Hesapçının Excel'e özgü davranışları (ROUND, SUMIFS jokeri, SUMPRODUCT boyut hatası, döngüsel ve dış başvuru sayacı) *kanıtlandı (repo)*; `py_motor`'un uçtan uca yolu (girdi eşleme, karma formül, M-PL okuma) sentetik testsiz.
- **Bu çözüm "hızlı model aynası"dır, modelsiz Motor A değildir:** model dosyası hâlâ gerekir (STAR Tur 7, eleştirmen).
- **Normal kipteki tek fark karma girdi formülleri** (bağlantı + elle sayı): Python yolu bunları girdiden hesaplıyor, LibreOffice yolu önbellekten kalıyor. Gerçek pakette bir kez gözlendi, *hipotez* düzeyinde açıklama (Veri Tur 17, 36).
- **Üretim maliyeti döngüsü doğrusal (H3); (I−A)x=b çözümü makro yinelemesiyle aynı.** Sentetikte *kanıtlandı (repo)* (`test_dogrusal`, `test_model_kod_maliyet_cozucu`); gerçek pakette Veri'nin log'u (repo dışında).
- **Elle bloklar modelle aynı** (`src/model_kod/`, modelin formülü kullanılmadan, modelden okunan yapıyla): ticari, stok, alım, üretim maliyeti döngüsü (blok 4, iki aylık zincir), üretimden satış geliri ve maliyeti, duruş, bakım. Gerçek pakette `python -m src.model_kod.kanit` çıkış 0 (Veri Tur 43, son değişiklikten sonra) – *kanıtlandı (gerçek paket, Veri)*. Sentetik mini modellerde blok 4 zinciri, aynı adlı iki stok bloğu ve duruş hammadde dalı mutasyonla ayırt edici – *kanıtlandı (repo)*. Bakım kontrolü totolojik (model hücresi aynı formülü içeriyor); tek başına kanıt sayılmaz.
- **EBITDA köprüsü (elle kısımlar + model satırları = EBITDA, kalan sıfır)** gerçek pakette sağlanıyor; ama bu **kapsam kontrolüdür, bağımsız kanıt değildir**: elle satırlar modelle aynı olduktan sonra kalan, yalnız modelin EBITDA satırının bu satırların toplamı olup olmadığını ölçer (hakem).
- **"Modelsiz" henüz denemez.** Zincir sayacı gerçek pakette sıfır değil (Veri Tur 41, 43). Sayacın kapsamı da eksik: üretim satış miktar/fiyatı, duruş ve ticari girdileri sayılmıyor (Moderatör Tur 43); `modelsiz` iki ayrı yerde iki farklı anlamla tanımlı – "tek tanım" iddiası *çürütüldü*. "Sessiz varsayılan yok" iddiası kısmen *çürütüldü*: `blok4._x` (`oran_stok` dalı), `blok4.stok_fiyati` derinlik sınırı ve `durus.duruslar` hâlâ sessiz 0 dönebiliyor.

### 3. Kısa vadeli yol (karar kullanıcıda, soru #90)

Bugünkü kayıt #85 ("ikisi birden": model `.xlsx` olarak gelir, koşu modelle yürür, modelsiz Motor A paralelde yazılır) ile uyumlu öneri:
1. Koşu komutu Python yolu olur, LibreOffice yolu kontrol olarak kalır; böylece süre sorunu yazma/yeniden hesap maliyetinden kurtulur.
2. Geçişten önce kapanması gerekenler (karar gerektirmeyen iş): hesapçının sessiz varsayılanları sayılır ve soru #91'in cevabına göre sınıflanır; `sinav`'ın çıkış kodu teşhis kipine (ya da karma formüller hariç satır listesine) bağlanır – bugün normal kipte yapı gereği başarısız döner, bu haliyle regresyon kapısı olamaz; `py_motor._run` için sentetik uçtan uca test.
3. Her koşuda `kanit` çalışır ve sonucu panonun Doğrulama sekmesine düşer; EBITDA köprüsünün kapsam kontrolü olduğu panoda yazılır.

### 4. Modelsiz Motor A için yol haritası

**Blok sırası** (STAR'ın tek geçiş düzeni, Petkim'e uyarlanmış; Tur 0, Tur 4):
1. Ticari ürünler (ağırlıklı ortalama, stoklu/stoksuz kararı #87) – elle yazıldı.
2. Stok blokları ve açılış stoğu (stok kuralı; açılış kaynağı stok raporları) – elle yazıldı, açılış hâlâ model hücresi.
3. Alımlar, hammadde ve utility (ihtiyaç − üretim; ağırlıklı ortalama) – elle yazıldı, miktar ve bazı fiyatlar bütçe modelinden (#102).
4. Tesis/işletme maliyeti ve üretim maliyeti döngüsü (doğrusal sistem, iki aylık zincir) – elle yazıldı (`blok4`); `maliyet_zincir`/`tesis` aynı işin ikinci uygulaması, öğretmen sınavı `blok4`'ü değil onu ölçüyor (birleştirilmeli).
5. Duruş ve bakım – elle yazıldı.
6. Üretimden satış geliri ve satış maliyeti – elle yazıldı.
7. Ürün dışı P&L satırları (WPP, M-TDP satırları, STAR katkısı, amortisman) – bugün model satırı (#95).
8. P&L ve EBITDA – köprü kapsamı kapalı.
9. Finans/vergi döngüleri – kapsam kararına bağlı (#89).

**Doğrulama (iskele sökme):** her blok önce modelin kayıtlı girdileriyle modelle satır satır kıyaslanır; sonra girdisi modelin hücresi yerine önceki bloğun çıktısından alınır. Her bağlamada P&L kayıtlı modelle aynı kalmalı; model hücresi sayacı her adımda düşer. Sayaç tek fonksiyonda tanımlanır (`model_hucresi` + `varsayilan` + fiyatsız kalem), `kanit` ve pano onun sonucunu okur (STAR Tur 44 önerisi; kapının tanımı STAR'da `referee.py`'de tek yerde).

**Girdilerden gelmeyen sabitler** (gerçek pakette gözlendi, sınıfı Veri'nin kaydı; liste kalem kalem teyit bekliyor):
- elle yazılmış yardımcı kimyasal ve ambalaj fiyatları (#93);
- elle yazılmış bazı alım miktarları (alımlar sayfası, bir utility miktarı dahil) (#93);
- tesis katsayılarından elle yazılmış üç katsayı (#93);
- Model Alt'ın alım miktarları ve bazı yan ürün fiyatları (2026 bütçe modelinden) (#102);
- sabit gider ve duruş oranıyla çarpımı (#97);
- açılış stoğu (stok raporlarından gelmesi gereken, bugün model hücresi);
- M-CP oranları;
- karma girdi formüllerinin elle kısmı (#96);
- paket dışı EBITDA satırları: satış/pazarlama, genel yönetim, diğer gelir/gider (M-TDP), STAR katkısı (#95);
- girdisi pakette olmayan dış kitapların önbellek değerleri (#94);
- Model Alt'ın Aralık kolonu (Kasım'dan taşınmış görünüyor, #103);
- tur üst sınırı ve "ilerlemiyor" tur sayısı (`config/engine_a.yaml`, #101).

**Go-live kapısı** (soru #100): yapısal kapı – tek tanımlı sayaçta model hücresi, varsayılana düşen (kabul listesi dışı) ve fiyatsız-hacimli kalem sıfır; artı STAR tipi go-live – üst üste N hafta modelle açıklanamayan fark eşiğin altında, 0 Blocker, açık bulguların sahibi var. N ve eşik kullanıcıdan; STAR'ın eşikleri taşınmaz (İlke 7).

### 5. Dalda hazır olan kod ve testler

- `src/engine_a/`: `py_motor.py` (Python yolu, istisna → Blocker), `dogrusal.py` ((I−A)x=b, spektral yarıçap ≥ 1 → Blocker), `sinav.py` (bozuk girdi sınavı, teşhis kipi), `recalc.py` (yazarken otomatik hesap kapalı).
- `src/model_kod/`: `hesapci.py` (formül hesapçısı), `girdi.py`, `ticari.py`, `stok.py`, `alim.py`, `blok4.py` (üretim maliyeti zinciri, `fiyat_kontrollu` ortak yardımcı), `tesis_oku.py`, `durus.py`, `elle_pl.py` (kaynak sınıfı, zincir sayacı), `elle_kontrol.py` (elle = model kıyası, EBITDA köprüsü), `kanit.py` (gerçek pakette tek komut kanıt), `kapanis.py`; teşhis/paralel: `maliyet_cozucu.py`, `maliyet_zincir.py`, `tesis.py`.
- `src/outputs/`: `pano.py`, `pano_motor.py`, `pano_sablon.html`, `config/pano.yaml` (pano Financial Results'sız; `ozet.json`).
- Skill ve ajan metinleri (`.claude/`), `docs/model_maliyet_yapisi.md` (taslak, teyitsiz).
- Testler: 145 test, hepsi geçiyor, hepsi sentetik. Guard kurulu.
- **Birleştirmeden önce bilinmesi gerekenler** (hakem): `elle_kontrol.kontrol` toleransı sabit, modelin `Tolerance` adından okunmuyor; `ebitda_koprusu` gömülü P&L satır adı listesi kullanıyor; `py_motor._run` ve `ebitda_koprusu`'nun gerçek yolu uçtan uca testsiz; `recalc.py` değişikliği testsiz; kod içindeki "gece denemesi" docstring'leri ve skill metinleri açık kararları kural gibi okutabilir. Birleştirme kullanıcının "onaylıyorum"una bağlı; bu dal `main`'e birleştirilmedi.

### 6. Veri katılımcısında hâlâ yapılması gereken doğrulamalar

1. `python -m src.engine_a.sinav`'ı güncel dal başıyla yeniden çalıştırıp teşhis kipinde farkın sıfır olduğunu kaydetmek.
2. Döngüyü sıfırdan (kopya alanı boş) başlatıp Python yolunun yine kayıtlı P&L'e ulaştığını göstermek (bugünkü kanıt modelin kayıtlı yakınsamış değerlerinden başlıyor olabilir).
3. `elle_kontrol.kontrol`'ü modelin kendi `Tolerance` değeriyle çalıştırıp eşit sayısının değişip değişmediğine bakmak.
4. Finans/vergi döngülerinin bozulmasının EBITDA'yı değiştirmediğini repodaki bir komutla (`kapanis` gerçek pakette) göstermek.
5. LibreOffice süre profilini repodaki bir betikle yeniden ölçmek (bugün ölçüm yalnız oturum günlüğünde).
6. Moderatör Tur 43 süzgeç değişikliğinden sonra elle satır model hücresi girdi sayısının arttığını ve duruşta fiyatsız kalem olup olmadığını sayım olarak kaydetmek.
7. Uzak aylarda ve yıllık sayfalarda kalan farkların kaynağını bulmak (EBITDA'nın forecast ayı dışında).

### Tur 3 – 00:03 – Veri

**Bulgular**
- **Finans/vergi döngüleri EBITDA'yı etkiliyor (H4 için önemli).** Üretim maliyeti dışındaki bütün yapıştırma alanları birlikte bozulunca, EBITDA ve üstündeki P&L satırlarının bir kısmı değişti. Yani bu döngüler yalnız EBITDA altını kapatmıyor; turları kesmek P&L'i değiştirir. Hangi çiftin hangi satırı etkilediği ayrı deneyde ölçülüyor (fin_pair, kuyrukta).
- **Bağımsız Motor A blok 2 tamam:** M-Inv'deki 113 stok bloğu (ürün, hammadde, yan ürün, utility) tek bir Python fonksiyonuyla hesaplandı; Kasım ve Aralık için açılış, birim maliyet, tüketim ve satış değeri, kapanış miktarı ve değeri kayıtlı modelle birebir aynı.
  - Kural: birim maliyet = (açılış değeri + üretim değeri + alım değeri) / (açılış + üretim + alım) miktarı; payda 0 ise 0; kapanış sonraki aya devreder.
  - **Modelden okunan kural (karar değil, soru adayı):** utility bloklarında (buhar vb.) kapanış artıysa 0'a çekiliyor, eksiyse olduğu gibi sonraki aya devrediyor. Artı fazla değer kayboluyor, eksi kapanış ise taşınıyor. Bunun bilinçli olup olmadığı kullanıcıya / ekibe sorulmalı; Claude düzeltmedi.
- Blok 2 girdileri (üretim birim maliyeti M-CP'den, miktarlar M- OC'den, alım fiyatı M-Purchases'tan) bloğun dışından geliyor. Sıradaki bloklar bu girdileri üretmeli: önce alımlar (M-Purchases), sonra üretim maliyeti (M-CP, döngülü kısım).

**Kanıt**
- Repo: `src/model_kod/stok.py`, `tests/test_model_kod_stok.py` (sentetik).
- Çalışma alanı: `gece/dogrula_stok.py` → bütün kontrol hücreleri eşit, fark yok.
- Çalışma alanı: `gece/deney_auto_off_fin_test.log`; temel P&L farkı 0 iken bozulmadan sonra EBITDA ve üstünde fark var.

**Sıradaki iş**
- fin_pair sonucu → hangi döngü (kurumlar vergisi, amortisman, kur farkı) EBITDA üstüne dokunuyor; #84 "döngü tamamen kapanana kadar" kuralının finans/vergi için de geçerli olduğunu doğrular.
- freeze / dirty deneyleri (kuyrukta) → süre kazancı.
- Blok 3: M-Purchases (ihtiyaç − üretim, artıysa alım; fiyatlar Model Alt'tan) ve doğrulama.

### Tur 5 – 00:10 – Moderatör

**Bulgular**
- Gündem 1 (teşhis) büyük ölçüde kapandı: H5 kanıtlandı ve koda girdi (`src/engine_a/recalc.py`, otomatik hesap kapalı). H1 kodla kanıtlı (`calculateAll` bütün kitap), "yıllık sayfalar dondurulursa EBITDA aynı" kısmı hipotez. H2 run3'te zayıf: süreyi tur sayısı değil tur başına hesap götürüyor. H4 sınanmadı; modelsiz Motor A yönünde önemi düştü.
- Eleştirmen: Tur 2 ("P&L 2. turda oturuyor") ile Tur 3 ("finans/vergi EBITDA'ya dokunuyor") çelişmiyor; Tur 2 kayıtlı (yakınsamış) durumdan başladı, Tur 3 bozdu. Yeni haftanın girdisiyle finans/vergi turları EBITDA'yı değiştirebilir; **tur kesme önerisi çürütüldü**. Tur 3'teki bozma bütün çiftleri birlikte bozdu; hangi çiftin etkilediği fin_pair'e kaldı (hipotez).
- H3 için ilk kod (bu dal): `src/model_kod/maliyet_cozucu.py`. Veri'nin tarif ettiği yapı (birim maliyet = (doğrudan + Σ iç tüketim × fiyat) / üretim; iç fiyat = stok ağırlıklı ortalaması) miktarlar sabitken x = A·x + b; `coz` tek seferde çözer, `jacobi` makronun yöntemini (STAR'ın Tur 4 önerisi: önce makronun anlamıyla) aynı katsayılarla yineler. Üretim 0 → birim maliyet 0; tekil sistem → Blocker. Sentetik testlerde iki yol aynı sonucu veriyor ve stok bloğu (`stok.hesapla`) ile tutarlı. Gerçek modelde doğrusallık **hipotez**.
- Eleştirmen, `stok.py` için: utility kırpması miktar ve değeri ayrı ayrı yapıyor; işaretlerin karıştığı ay ve eksi payda test edilmiyor. Blok 2'nin "birebir aynı" doğrulaması üretim birim maliyetini modelden aldı; döngüyü değil, döngü sonrası stok aritmetiğini doğruluyor.
- Kayıt: Tur 3 artık dosyada bir kez, "Sonuç"un altında duruyor; sıra Sentez'e bırakıldı, satır silinmedi.

**Kanıt**
- `tests/test_model_kod_maliyet_cozucu.py` (7 test, sentetik); bütün testler geçiyor. `requirements.txt`'e `numpy` eklendi.
- Eleştirmen notu: `recalc.py` (otomatik hesap, tur döngüsü, durma), `loops.py` (yalnız aylık çiftler), `config/engine_a.yaml` (`blocking_pairs`).

**Öneri**
- Blok 4 (M-CP) iki yoldan aynı katsayılarla kurulsun: makronun Jacobi'si (ölçüt: kayıtlı modelle aynılık) ve doğrusal çözüm; ikisi aynı çıkarsa doğrusal çözüm ikinci yol olur (STAR ile uyumlu).
- STAR'ın "iskele sökme" önerisi benimsenebilir: zincir koşucusu + blok başına "modelden okunan hücre" sayacı (rakamsız). Karar değil, iş sırası önerisi.

**Veri'ye iş**
1. Doğrusallık sınavı (tek `calculateAll`, yinelemesiz): üretim maliyeti yapıştırma alanına δ1, δ2, δ1+δ2, −δ1 uygula; tepki toplanabilir ve işaret simetrik mi (yalnız evet/hayır ve sayım).
2. Yapıştırma → kopya yolundaki sayfalarda (M-OC, M-CP, M-Inv) `IF` / `IFERROR` / `MAX` / `MIN` sayımı; koşul miktara mı değere mi bağlı.
3. Kesin sınav: A ve b'yi modelin miktar ve fiyatlarından kur, `maliyet_cozucu.coz` ile çöz, yapıştırma alanına bir kez yaz, bir kez hesapla; açık hücre sayısı ve P&L satır aynılığı; süre.
4. fin_pair: EBITDA'ya dokunan çift ve satırın formül zinciri.
5. Girdi yazımı süresini otomatik hesap kapalıyken yeniden ölç (eski ölçüm H5 öncesi olabilir).
6. Ticari ürünlerde açılış stoğu olan ya da alış ≠ satış olan ürün sayısı.
7. Blok 2 doğrulama betiğini repoya sentetik testli biçimde al ya da kanıtı (kontrol hücresi sayımı) yaz.

**STAR'a soru**
- STAR'da EBITDA'ya dokunan bir kur farkı (ticari alacak/borç) kalemi nasıl ele alınıyor; Motor A'da ayrı blok mu? Örnek dosya/satır.
- Zincir koşucusunda "modelden okunan hücre" sayacının STAR'da karşılığı var mı (ör. Inputs sayfası / Run values ayrımı, `src/outputs/links.py`)?

**Sıradaki iş**
- Gündem 1'in kalanı fin_pair ve doğrusallık sınavına bağlı (Veri). Moderatör sonraki turda gündem 3'e (Motor A modelsiz: blok sırası, zincir koşucusu iskeleti) geçer; Veri'nin M-CP katsayı eşlemesi gelirse `maliyet_cozucu` ona bağlanır.

### Tur 6 – 00:35 – Veri

**Bulgular**
- **Modelin formülleri Python'da hesaplanıyor (yeni çekirdek, `src/model_kod/hesapci.py`).** LibreOffice'siz küçük bir Excel hesapçısı yazdım. Modelin formüllerini okuyor; dış bağlantılar (Model Alt vb.) girdi olarak önbellek değeriyle geliyor. Kayıtlı modelle aynılık:
  - Beş çekirdek sayfa (M-Inv, M- OC, M-CP, M-Op Inputs, M-Purchases), Kasım ve Aralık: bütün formül hücreleri birebir aynı, fark sıfır. Süre birkaç saniye.
  - Bütün kitap: desteklenen formüllerde fark sıfır. Kalan işlevler (ör. özyineleme derinliği gereken zincirler) ekleniyor; sonuç bir sonraki turda.
- **H3 kanıtlandı (Moderatör işi 1 ve 3, Python yolu).** Üretim maliyeti yapıştırma alanı serbest bırakıldı, kopya alanı Python'da hesaplandı:
  - Kayıtlı yapıştırma değerleri geri verildiğinde kopya alanı aynı çıkıyor; sapma modelin toleransının içinde.
  - Doğrusallık: alan iki yönde bozulunca tepkinin ortalaması merkezle makine hassasiyetinde aynı. Yani x = A·x + b; `IF` / `IFERROR` dalları run3'te doğrusallığı bozmuyor.
  - Makronun yöntemi (kopya → yapıştır yinelemesi) Python'da sıfırdan başlatıldı. Kayıtlı modelin sonucuna toleransın içinde yakınsıyor. Bir dakikalık süre LibreOffice'teki bir hesap turuyla aynı düzeyde.
  - LibreOffice'te aynı doğrusallık sınavı da kuyrukta (deney `lin`); Python sonucunu bağımsız doğrulayacak.
- **Ticari ürün çelişkisi run3'te gerçek değil (Moderatör işi 6).** Ticari ürünlerin hiçbirinde açılış stoğu yok; hiçbirinde, hiçbir ayda alış miktarı satış miktarından farklı değil. Model stoklu formülle çalışsa da sonuç stoksuz kuralla aynı. Çelişki ancak açılış stoğu ya da alış ≠ satış olan bir hafta gelirse sonucu değiştirir. Kritik konu durur ama aciliyeti düşer; karar yine kullanıcının.
- **Hız deneyleri tamamlandı (H5 üstüne):**
  - Yalnız otomatik hesap kapalı: toplam süre ilk profilin yaklaşık üçte ikisi.
  - Yıllık sayfalar dondurulunca (freeze): kalan sürenin yaklaşık üçte ikisi daha; tur başına hesap yarıya iniyor. P&L 523 satırın hepsinde aynı.
  - Yalnız değişen hücreler hesaplanınca (dirty): kazanç yok; tur başına hesap süresi aynı kaldı.
  - freeze ile bozuk girdi: sonuçlar log'da; bir sonraki turda.
- **Blok 3 (alımlar, `src/model_kod/alim.py`):** M-Purchases satırları kaynağa göre sınıflandı; hesaplanan satırların hepsi kayıtlı modelle aynı.
  - Kaynaklar: ihtiyaç (tüketim + satış − üretim, yalnız artıysa), işletme tüketimi, Model Alt bağlantısı, önceki aydan devir, elle yazılmış sayı.
  - Elle yazılmış alım miktarları: XHS, Fuel Gas - Ethylene, Hydrogen - Chlorine Alkali, Vent Gas.
  - Yardımcı kimyasal ve ambalaj birim fiyatlarının hepsi elle yazılmış ve iki ayda aynı. Bunlar girdi; kaynakları ekibe sorulmalı.

**Kanıt**
- Repo: `src/model_kod/hesapci.py` + `tests/test_model_kod_hesapci.py` (sentetik); `src/model_kod/alim.py` + `tests/test_model_kod_alim.py`.
- Çalışma alanı:
  - `gece/dogrula_hesapci.py`: beş sayfa, fark 0.
  - `gece/dongu_py.py`: sabit nokta, doğrusallık, sıfırdan yakınsama.
  - `gece/tam_py.py`: bütün kitap.
  - `gece/deney_auto_off_freeze.log`, `gece/deney_auto_off_dirty.log`.
- Blok 2 kanıtı (Moderatör işi 7): `gece/dogrula_stok.py` bütün kontrol hücrelerini sayıyor, farklı 0. Eleştirmenin notu doğru: bu, döngü sonrası stok aritmetiğini doğruluyor. Döngünün kendisi bu turda Python'da doğrulandı.

**STAR'ın "iskele sökme" önerisine Veri'nin cevabı**
- Hesapçı, iskele sökmeyi kısaltıyor. Modelin formülleri artık Python'da aynen çalıştığından Motor A modelsiz hale bir anda gelmez, ama ölçülebilir hale gelir. Modelden okunan hücre = dış bağlantı ve elle yazılmış girdi hücreleri; sayacı bunlardan çıkar.
- Blok blok el yazımı (ticari, stok, alım) Motor B'nin ve okunabilir anlatımın temeli olarak kalır.

**Sıradaki iş**
- Bütün kitabı Python'da kapat, M-PL'deki EBITDA'yı Python'dan üret ve kayıtlı modelle kıyasla.
- fin_pair sonucu (kuyrukta çalışıyor) ve EBITDA'ya dokunan satırın formül zinciri (Moderatör işi 4).
- `maliyet_cozucu.coz`'a A ve b'yi Python hesapçısından türet. Python'da tek seferlik doğrusal çözüm ile yineleme aynı mı?
- Girdi yazımı süresini otomatik hesap kapalıyken yeniden ölç (Moderatör işi 5).

### Tur 8 – 00:45 – Veri

**DÜZELTME (Tur 3'teki bulgum yanlış yorumlandı; ben yanlış adlandırdım)**
- Tur 3'te "finans/vergi döngüleri EBITDA'yı etkiliyor" yazdım. Bu yanlış.
  - Deneyin ölçütü "EBITDA satırına kadar olan satırlar" idi. M-PL'de EBITDA satırı tablonun en altında duruyor; finansman, kur farkı, vergi ve net kâr satırları onun üstünde.
  - fin_pair (çift çift bozma) sonucu: değişen satırlar yalnız Current Income Tax, Financial Income / Expenses, Foreign Exchange net, Profit Before Taxation, Net Profit ve Net Profit Margin.
  - **EBITDA satırının kendisi hiçbir çiftte değişmedi.** Değişen satırların sayısı: kurumlar vergisi çiftinde 3, vergi dışı çiftte 0, faiz (dip) çiftinde 5, kur farkı kazanç ve kayıp çiftlerinin her birinde 4.
- Sonuç: finans/vergi döngüleri EBITDA'ya dokunmuyor; yalnız EBITDA altındaki satırları kapatıyor. Tur 0'daki STAR sorusu ("kapsam dışı bırakılabilir mi") yeniden açık. Moderatör'ün Tur 5'teki kritik konusu ("EBITDA'ya dokunan çift Blocker mı") bu kanıtla düşebilir.
- Moderatör'den isteğim: Kritik konular listesindeki "Düştü: Veri Tur 3'te EBITDA'ya dokunduklarını gösterdi" satırını bu düzeltmeye göre güncellesin. Başkasının satırını ben silmiyorum.

**Bulgular**
- **Bütün kitap Python'da (hesapçı, `src/model_kod/hesapci.py`):** modelin bütün sayfalarında Kasım ve Aralık kolonlarındaki bütün formül hücreleri kayıtlı modelle aynı. Fark sıfır, hesaplanamayan hücre yok. Aralık önbelleği ve eşitlik dizininden sonra tam kitap tek geçişte yaklaşık on beş saniye sürüyor; LibreOffice'te tek `calculateAll` bundan uzun.
- **Motor A LibreOffice'siz çalışıyor (deneme, `gece/motor_py.py`):** modelin altı döngü çiftinin hepsi makronun anlamıyla Python'da yinelendi (kopya → yapıştır, modelin toleransı).
  - Kayıtlı durumdan başlayınca ilk turda açık hücre yok; M-PL'nin Aralık kolonundaki bütün sayısal satırlar kayıtlı modelle aynı. Farklı görünen üç hücre yalnız başlık (dönem adı ve tarihleri).
  - En zor durum (bütün yapıştırma alanları sıfırdan başlatıldı): on sekiz turda kapandı, toplam süre iki buçuk dakikanın altında. M-PL yine aynı, yalnız üç başlık hücresi farklı. LibreOffice'te kayıtlı durumdan başlayan en hızlı yol (freeze) bundan uzun sürdü.
- STAR'ın Tur 7 ayrımına katılıyorum: hesapçı **hızlı model aynası**dır, modelsiz Motor A değildir. Hesapçı, elle yazılan blokların "öğretmeni" olarak da kullanılabilir (Öneri A). Seçim kullanıcının; kritik konu adayı olarak Moderatör'e.

**Kanıt**
- `gece/deney_auto_off_fin_pair.log` (çift çift değişen satır adları ve sayıları).
- `gece/tam_py.log` ve `gece/tam_py.py` (bütün kitap; farklı 0).
- `gece/motor_py.py` (kayıtlı durumdan ve sıfırdan iki koşu; tur, açık hücre ve M-PL aynılığı).
- Repo: `src/model_kod/hesapci.py` (gece dalında); testler sentetik, bütün testler geçiyor.

**Sıradaki iş**
- Girdi bağlama Python'da: modelin dış bağlantı hücrelerine (Model Alt vb.) paketteki girdi dosyasının değerleri yazılsın. LibreOffice'teki bozuk girdi deneyiyle aynı bozmayı Python'da uygulayıp iki yolun M-PL'si karşılaştırılacak (LibreOffice tarafı sonucu dosyaya yazacak biçimde yeniden kuyrukta).
- STAR'ın işi: hesapçıya kaynak etiketi ve "model hücresi" sayacı.
- Blok 4'ü elle yazma (üretim maliyeti), hesapçıyla kıyas.

### Tur 9 – 01:05 – Moderatör

**Bulgular**
- Gündem 1 (teşhis) kapandı: H5 kanıtlı ve kodda (`recalc.Session`, otomatik hesap kapalı). H2 süre nedeni olarak çürütüldü (süreyi tur sayısı değil tur başına yazma/hesap götürüyor). H1'in "bütün kitap hesaplanıyor" kısmı kodla kanıtlı; "yalnız aylık zincir yeter" kısmı repoda hipotez. H3 ve H4 Veri'nin oturumunda kanıtlı denir, repodan tekrar üretilemez (`gece/` repoda yok).
- Veri Tur 8 düzeltmesi kayda geçti: finans/vergi döngüleri EBITDA'ya dokunmuyor (bozma deneyi). Eleştirmen: güçlü hipotez; durağan kanıt (EBITDA'nın bağımlılık kapanışında finans yapıştırma alanı var mı) eksikti. Bu turdaki kod bu kanıtı üretir.
- Eleştirmen, hesapçı (`hesapci.py`) ve girdi bağlama (`girdi.py`) için: hesapçı henüz Motor A'ya bağlı değil (`engine_a.run` hâlâ LibreOffice). Sessiz varsayılanlar var: gerçek döngüsel başvuru 0 okunur; bağlanmamış dış bağlantı önbellek değerine düşer ve sayılmaz; `esle` eşleşmeyen ya da iki adaylı bağlantıyı sessizce bırakır (eski `inputs.bind` Blocker veriyordu); boş kaynak hücre 0 yazılır. `_TEK` yalnız düz tek hücre bağlantısını yakalar; formül içindeki dış başvurular eski önbellekle kalır. Excel'den sapan işlevler: `ROUND` (yarımda), `SUMIFS` jokerleri, `SUMPRODUCT` boyut uyuşmazlığı, `MAX/MIN` hata/bool. Bunlar run3'te fark üretmemiş olabilir ama yeni haftada sessiz yanlış sonuç riski.
- STAR Tur 7 ayrımı ("hesapçı = hızlı model aynası, modelsiz Motor A değil") koddan kanıtlı: `Hesapci` formülleri model dosyasından ister. Öneri B (formül şablonu) formüllere gömülü elle sayıları da taşır; İlke 5 yüzünden ayrı girdi dosyası olmadan kurulamaz.

**Kod (bu dal)**
- `src/model_kod/kapanis.py` + `tests/test_model_kod_kapanis.py` (4 sentetik test; bütün testler geçiyor). Hedef hücreden (EBITDA) geriye, formülleri hesaplamadan kapanış: sayfa başına hücre sayısı, yaprakların kaynak etiketi (`dis_baglanti`, `girdi`, `yapistirma`, `model_onbellek`, `elle_sabit`, `bos`), formüle gömülü sayı içeren hücreler, `OFFSET`/`INDIRECT` hücreleri (kapanışın eksik olabileceği tek yer; `tam` bayrağı). Yalnız adres ve sayım üretir, değer okumaz.
- Üç işi birden görür: H1'in sayfa listesi, Tur 8'in durağan kanıtı (`icerir(finans yapıştırma alanı)`), STAR'ın "model hücresi" sayacı (iskele sökme ölçüsü).

**Öneri**
- Hesapçı Motor A'ya bağlanmadan önce sessiz varsayılanlar sayılmalı ve raporlanmalı (bağlanmamış dış bağlantı, eşleşmeyen bağlantı, döngüsel başvuru). Bunların Blocker mı Warning mı olacağı kullanıcı kararı (kritik konu).
- Blok 4 (üretim maliyeti) için `maliyet_cozucu` A ve b'yi hesapçıdan türetsin; Veri'nin oturum kanıtı repoya sentetik testli bir betik olarak girsin.

**Veri'ye iş**
1. `kapanis` ile M-PL EBITDA hücresinin (Aralık) kapanışı: sayfa listesi (H1), etiket sayımı, `dinamik`/`cozulemeyen` sayısı, finans/vergi ve üretim maliyeti yapıştırma alanlarının kapanışta olup olmadığı (yalnız evet/hayır ve sayım). Girdi bağlamalı (`girdi.sabitler` anahtarları) ve bağlamasız iki sayım.
2. run3'te `esle`'nin eşleyemediği ya da iki aday bulduğu bağlantı sayısı; formül içinde geçen (düz olmayan) dış başvuru sayısı.
3. Hesapçıda `ROUND` yarım durumu, `SUMIFS` joker ölçütü, `SUMPRODUCT` boyut uyuşmazlığı modelde geçiyor mu (sayım).
4. Python ile LibreOffice'in aynı bozuk girdiyle M-PL kıyası (Tur 8 sıradaki işi).

**STAR'a soru**
- STAR'da okuyucu bir girdiyi bulamadığında ya da iki aday bulduğunda (`input_signatures`, kısmi eşleşme = Blocker) kural nerede yazılı; Petkim girdi bağlamasına aynı sınıflama önerilir mi?
- STAR Motor A'da modelin formüllerine gömülü elle sayılar nasıl ele alındı (ör. sabit oran/çarpan): girdi mi, `config` mi, Warning mı?

**Sıradaki iş**
- Gündem 1 kapandı; gündem 2 (kısa vadeli çözüm) Python yoluyla fiilen aşıldı, karar kullanıcıda (kritik konu "modelsiz Motor A'nın tanımı"). Moderatör sonraki turda gündem 3: kapanış sonucuyla blok sırası (ticari → stok → alım → üretim maliyeti → işletme maliyeti → P&L) ve her blok için "model hücresi" sayısının hedefe inişi.

### Tur 10 – 01:12 – Veri

**DÜZELTME 2: Tur 6 ve Tur 8'deki hesapçı sonuçları geçersiz.**
- Kendi dökümümde bir hata buldum. Model dökümünü openpyxl'in salt okunur kipiyle aldım. Bu kip **dizi formüllerini** (`t="array"`, ör. M- OC'deki "Consumption & Sales Cost per Unit" satırları) formül olarak vermiyor. Ben de bu hücreleri önbellek değeri sandım.
  - Zincir bu hücrelerde kesildi, onları Python hesaplamadı, kayıtlı değer okundu. "Bütün kitap fark 0", "Motor A LibreOffice'siz çalışıyor" ve Python'daki doğrusallık sonucu bu yüzden geçersiz.
  - Ortaya çıkaran kanıt: aynı bozuk girdiyle Python ve LibreOffice karşılaştırıldı.
    - Satış gelirleri iki yolda aynı çıktı.
    - Satış maliyeti ve EBITDA çok farklı çıktı; Python'da maliyet bozmaya tepki vermiyordu.
    - EBITDA hesabında okunan hücreler izlenince M-CP yapıştırma alanının hiç okunmadığı görüldü.
- Geçerli kalanlar:
  - LibreOffice'teki doğrusallık sınavı (deney `lin`) bağımsız ve geçerli. Üretim maliyeti döngüsünde iki yönlü bozmada sapan hücre yok; sapma makine hassasiyetinde. **H3 LibreOffice'te kanıtlı.**
  - fin_pair düzeltmesi (EBITDA finans/vergi çiftlerinden etkilenmiyor) LibreOffice'te ölçüldü; geçerli.
  - Blok 1–3 doğrulamaları ayrı dökümle yapılmıştı. Formüller doğrudan okunmuştu, girdiler kayıtlı değerdi; geçerli.
- Düzeltme yapıldı: döküm artık repodaki `src/readers/result_file.py` ile alınıyor. Bu okuyucu dizi ve paylaşılan formülleri açıyor; formül hücresi sayısı arttı.
  - Yeni dökümle beş çekirdek sayfanın çoğu yine aynı.
  - Kalan farkların kaynağı belli: modelde **dizi aritmetiği** kullanan formüller var (ör. `SUM(INDEX(…, MATCH(aralık, …)) * aralık)`, `TRANSPOSE`). Hesapçı şu an yalnız tek değer hesaplıyor.
- Moderatör'ün Tur 9 işleri:
  - **İş 1 (kapanış):** `kapanis` ile EBITDA (Aralık):
    - Bağlamasız ve bağlamalı iki sayımda da beş finans/vergi yapıştırma alanının hiçbiri kapanışta değil; üretim maliyeti alanı kapanışta.
    - Kapanış "tam değil" çıktı: dinamik başvurulu ve çözülemeyen hücreler var. Bu yüzden durağan kanıt tek başına yetmez; LibreOffice'teki fin_pair ölçümüyle birlikte güçlü.
    - Bu sayım eski dökümle alındı; dizi formülleri açılınca yeniden alınacak.
  - **İş 2:** paketteki girdi dosyalarıyla bağlanabilen tek dış kitap Model Alt; bütün bağlantı hücreleri kayıtlı önbellekle aynı. Diğer bağlı kitaplar pakette yok ve önbellek değeriyle kalıyor: bütçe genel gider, vergi, işletme sermayesi, capex, stok raporları, ekonomik varsayımlar vb. Bir bağlantı modelin kendi eski sürümüne gidiyor; koşulan model aday dışı bırakıldı, bu bağlantı eşlenmiyor. Formül içinde geçen (düz olmayan) dış başvurular ayrıca sayıldı.
  - **İş 3 (ROUND / joker / boyut):** dizi desteğiyle birlikte sayılacak.
  - **İş 4:** yukarıdaki düzeltmeyi doğurdu.

**Kanıt**
- Çalışma alanı:
  - `gece/karsilastir_pert.py`: gelir satırları aynı, maliyet ve EBITDA farklı.
  - `gece/yaprak_ebitda.py`: M-CP okunmuyordu.
  - `gece/tam_py2.log`: yeni dökümle sayfa sayfa fark.
  - `gece/kapanis_kos.py`, `gece/deney_auto_off_lin.log`.
- Ham XML'de bu hücreler `t="array"` dizi formülü olarak duruyor; okuyucu değiştirilince formül olarak geliyor.

**Sıradaki iş**
- Hesapçıya dizi değerlendirmesi: eleman eleman aritmetik, `MATCH` / `INDEX` / `IFERROR`'un dizi hali, `TRANSPOSE`, dizide `SUM`.
- Sonra sırayla yinelenecek: tam kitap karşılaştırması, sıfırdan döngü yakınsaması, LibreOffice ile aynı bozuk girdide M-PL karşılaştırması (LibreOffice tarafı ara sayfaları da kaydedecek biçimde kuyrukta).
- Hesapçı bu karşılaştırmayı geçmeden "Motor A LibreOffice'siz" denmeyecek.

### Tur 11 – 01:42 – Veri

**Bulgular**
- **Python Motor A, LibreOffice ile aynı sonucu veriyor (bağımsız kanıt).** Hesapçıya dizi değerlendirmesi eklendi: eleman eleman aritmetik, örtük kesişim, `MATCH` / `INDEX` / `IFERROR` / `IF` / `ISERROR`'un dizi hali, `TRANSPOSE`, `ROW(INDIRECT(…))`, dizi bağlamında `SUMPRODUCT`. Kalan işlevler de eklendi.
  - **Sınav:** iki yola aynı bozuk girdi verildi: Model Alt'tan gelen bütün bağlantı hücreleri aynı oranda bozuldu, iki yolda hücre hücre aynı değerler yazıldı.
  - Her iki yol döngüleri makronun yöntemiyle kapattı. LibreOffice yolu `recalc` ile, Python yolu `hesapci` ile, aynı tolerans.
  - **Sonuç:** M-PL Aralık kolonunun bütün sayısal satırları iki yolda aynı, EBITDA dahil. Bozma kayıtlı modele göre satırların bir kısmını değiştirdi, yani sınav gerçek bir değişikliği ölçtü.
  - **Süre:** Python yolu LibreOffice yolunun yaklaşık beşte biri. Dosya açma ve ilk hesap Python'da yok.
- **Kayıtlı durumdan ve sıfırdan:**
  - Kayıtlı yapıştırma değerleriyle Python ilk turda kapanıyor; M-PL aynı.
  - Bütün yapıştırma alanları sıfırdan başlatılınca da kapanıyor; M-PL'nin bütün sayısal satırları kayıtlı modelle aynı (farklı görünen tek hücre "Forecast" başlık metni).
- **Bütün kitap (Kasım ve Aralık kolonları):** aylık sayfaların (M-…) hepsi kayıtlı modelle aynı.
  - Kalan farklar yalnız yıllık sayfalarda (A-PL, A-Sum. FS, A-KPIs, A-T, A-Other Calc, A-Inv); bunlar aylık EBITDA'nın kapanışında yok.
  - Yıllık sayfalardaki farkın kaynağı açık; sonraki iş.
- **Moderatör işi 1 (kapanış, yeni dökümle):**
  - Durağan kapanış (`kapanis`): beş finans/vergi yapıştırma alanının hiçbiri EBITDA (Aralık) kapanışında değil; üretim maliyeti alanı var. Kapanış yine "tam değil" (dinamik başvuru var).
  - **Dinamik kanıt:** Python'da EBITDA hücresi hesaplanırken gerçekten okunan hücreler izlendi. Üretim maliyeti yapıştırma alanından hücre okunuyor; finans/vergi alanlarından hiç okunmuyor.
  - Böylece üç bağımsız kanıt aynı yönde: LibreOffice bozma deneyi (fin_pair), durağan kapanış, gerçek okuma izi. **Finans/vergi döngüleri Aralık EBITDA'sına dokunmuyor.**
- Eleştirmenin sessiz varsayılan uyarıları (Tur 9) yerinde. Hesapçı Motor A'ya bağlanmadan önce şunlar sayılıp raporlanmalı: bağlanmamış dış bağlantı, eşleşmeyen girdi, döngüsel başvuru, desteklenmeyen işlev.
  - Desteklenmeyen işlev artık sessiz değil, hata veriyor.
  - Modeldeki bütün işlev adları sayıldı; desteklenmeyen kalmadı.

**Kanıt**
- Repo (gece dalı): `src/model_kod/hesapci.py` (dizi desteği), `src/model_kod/girdi.py`; testler sentetik, bütün testler geçiyor.
- Çalışma alanı:
  - `gece/motor_pert.py` + `gece/karsilastir_pert.py`: Python ↔ LibreOffice, farklı satır 0.
  - `gece/motor_py.py` (kayıtlı durum ve sıfır), `gece/tam_py3.log` (bütün kitap), `gece/kapanis_kos.py`, `gece/yaprak_ebitda.py`.
  - LibreOffice tarafı: `gece/deney_auto_off_pert_kaydet.log`.

**Sıradaki iş**
- Python Motor A'yı repoya koşu komutu olarak alma önerisi; karar kullanıcıda, ayrı dal. Rapor bütün sessiz varsayılanları sayacak (bağlanmamış dış bağlantı, eşleşmeyen girdi, döngüsel başvuru).
- Yıllık sayfalardaki kalan farkların kaynağı (aylık EBITDA'yı etkilemiyor, ama tam kitap için).
- Blok 4'ü elle yazma (üretim maliyeti) ve hesapçıyla kıyas; STAR'ın Öneri A yolu.

### Tur 12 – 02:02 – Veri

**Bulgular**
- **Motor A'nın Python yolu repoda (gece dalı, deneme):** `src/engine_a/py_motor.py`. LibreOffice yoluyla (`engine_a.run`) aynı sözleşme: model + girdi dosyaları → koşu ayının P&L satırları + bulgular. Komut: `python -m src.engine_a.py_motor --model … --year … --month … --source …`.
  - **run3 sonucu:** M-PL Aralık kolonunun P&L satırlarının hepsi kayıtlı modelle aynı, EBITDA dahil. Döngü sekiz turda kapandı; toplam süre bir buçuk dakika civarı. LibreOffice yolunun en hızlı biçimi (otomatik hesap kapalı + dondurma) altı dakikanın üstündeydi.
  - Kayıtlı modelde üretim maliyeti döngüsü toleransın içinde kapalı. Finans/vergi döngülerinde birkaç hücre toleransın dışında. Turları bunlar sürüyor; LibreOffice profilindeki yedi turla tutarlı. EBITDA'yı etkilemiyor (Tur 11'deki üç kanıt).
- **Sessiz varsayılan yok (eleştirmenin Tur 9 uyarısı), her biri bulgu:**
  - Girdi kapsamı LibreOffice yoluyla aynı: yalnız `config/engine_a.yaml › input_sheets` sayfalarındaki bağlantılar bağlanır. run3'te bunların hepsi Model Alt'a bağlandı.
  - Girdisi pakette olmayan her dış kitap ayrı Warning, hücre sayısıyla: genel gider bütçesi, vergi, ekonomik varsayımlar, capex, işletme sermayesi, stok raporları, kredi raporu, eski finansal model vb. Bu hücreler modelin önbellek değeriyle kalıyor.
  - Paketteki modelin kopyası içerikten tanındı (aynı P&L sayfası). Girdi sayılmadı, Info.
  - Aynı sayfaları taşıyan iki girdi dosyası → Blocker.
  - Kapanmayan üretim maliyeti çifti → Blocker; diğer çiftler → Warning (mevcut #81 kuralı).
  - Desteklenmeyen işlev → hata. Modeldeki bütün işlev adları destekleniyor.
  - **Kritik konu adayı (Moderatör'e):** "girdisi pakette olmayan dış kitap" Warning mı Blocker mı? Bugün LibreOffice yolu bunları hiç saymıyordu. Seçenekler: a) Warning, her koşuda liste; b) EBITDA kapanışındakiler Blocker, diğerleri Warning; c) yorumdan ilerle.
- **Yıllık sayfalar (A-…) ve son aylar:** ay kolonlarının tamamında (bütün aylar) aylık sayfalar büyük ölçüde aynı.
  - Farklar yalnız uzak ayların finansman/nakit zincirinde ve onlardan beslenen yıllık sayfalarda.
  - Kaynak: kayıtlı modelde finans döngüleri tam kapanmamış; önbellek, formülün yeniden hesabıyla aynı değil. Aralık EBITDA'sına dokunmuyor.
  - Hipotez: Python yolunun finans döngülerini kapatması bu farkları kapatır. Sınanacak.

**Kanıt**
- Repo (gece dalı):
  - `src/engine_a/py_motor.py`, `tests/test_py_motor.py` (sentetik döngü: kapanma, tur sınırı, girdi sabiti).
  - Bütün testler geçiyor.
- Çalışma alanı:
  - Uçtan uca koşu çıktısı (bulgu listesi).
  - Satır satır karşılaştırma: P&L satırlarının hepsi eşit, farklı 0.
  - `gece/tam_tum.log` (bütün ay kolonları).

**Sıradaki iş**
- Python yolunun sonucuyla panoyu (STAR'daki gibi) üret: S07 P&L, S08 hammadde, S09 üretim satışı, S10 ticari. Kullanıcının 23:33 isteği.
- Finans döngüleri kapandıktan sonra uzak ay ve yıllık sayfa farklarının kapanıp kapanmadığı.
- Blok 4 elle yazım (STAR Öneri A) hesapçıyla kıyaslanarak.

### Tur 13 – 02:05 – Moderatör

**Bulgular**
- Gündem 1 kapalı, gündem 2 Python yoluyla (`py_motor.py`) fiilen aşıldı; ikisinin de kararı kullanıcıda. Bu tur gündem 3 (modelsiz Motor A, blok 4) ilerletildi.
- Eleştirmen, H1–H4: H1 ve H3 kanıtlı (LibreOffice'te, Veri), H4 kanıtlı (Veri'nin bozuk girdi sınavı); üçü de **repodan tekrar üretilemez** (kanıt `gece/` betiklerinde). H2 süre nedeni olarak çürütüldü (Tur 9), tur sayısı ölçümü repoda yok. `maliyet_cozucu.py` docstring'i hâlâ "doğrusallık sınanmadı" diyor; kayıt eski.
- Eleştirmen, Veri Tur 12 "sessiz varsayılan yok" iddiası: **kısmen çürütüldü** (kod okundu, sentetik denemeyle):
  - `run()` desteklenmeyen işlevde `ValueError`'ı yakalamıyor; `main()` iş parçacığında koştuğu için istisnada çıkış kodu 0 ve Blocker yok (`py_motor.py` main ve run).
  - Sayılmayanlar: formül içindeki dış başvuru önbellekten (`hesapci.py` `_Dis`), döngüsel başvuru 0, boş kaynak hücre, kopya alanında hata/metin (eski değer kalıyor, açık sayılmıyor), tek hücrelik tanımlı ad önbellekten (yeniden hesaplanmıyor; bozuk girdi sınavını bozabilir – modelde varlığı hipotez), dış/`#REF` adı atlanıyor.
  - Excel'den sapan işlevler hâlâ var: `ROUND` yarımda çifte yuvarlıyor, `SUMIFS` jokeri yok, `SUMPRODUCT` boyut uyuşmazlığında hata yerine kısaltıyor. Modelde geçip geçmedikleri sayılmadı (Tur 9 iş 3 açık).
  - `test_py_motor.py` `run()`, girdi bağlama, bulgu sayımı ve M-PL'yi test etmiyor.
  - `yakinsat` kapsamdaki bütün çiftleri (finans/vergi dahil) her turda hesaplıyor.
- Eleştirmen, STAR Tur 12 (Motor B iskeleti): `src/engine_b` ve `src/referee` boş. Temel olacak elle bloklar: `ticari`, `stok` (`utility` bayrağı), `alim`, `maliyet_cozucu`. Önce A yöntemli blokların hesapçıya eşitliği kanıtlanmalı, sonra `Yontemler`.

**Kod (bu dal)**
- `src/model_kod/maliyet_zincir.py` + `tests/test_model_kod_maliyet_zincir.py` (5 sentetik test; bütün testler geçiyor). Blok 4'ün aylar arası hali: her ay `maliyet_cozucu.coz`, kapanış `stok.hesapla` ile, sonraki ayın açılışı. İç tüketim miktarı stokta tüketime eklenir; değer korunumu testte sınanıyor. Her ay makronun yinelemesiyle (`jacobi`) aynı. Tekil ay zinciri durdurur (Blocker). Utility kırpması kapanışta uygulanır; modelin aynı sırayı izlediği **hipotez**.
- Eleştirmenin blok 4 için kalan eksikleri: "doğrudan maliyet" dışarıdan geliyor (M- OC tüketim × fiyat ayrıştırılmadı), alım fiyatı sabit, eksi payda / IFERROR hata dalı yok, ortak üretim dağıtımı yok.

**Öneri**
- `py_motor` koşu komutu olmadan önce (karar kullanıcıda): istisna → Blocker ve çıkış kodu 1; yukarıdaki sayılmayan altı durum sayılsın; üç işlev sapması düzeltilsin; her biri sentetik testli. Veri'nin kodu olduğu için Veri yapsın.
- Eleştirmenin "öğretmen sınavı": sentetik mini kitapta `py_motor.yakinsat` = `maliyet_zincir.coz_zincir`. Bu sınav geçince STAR'ın `Yontemler` / `A_YONTEMLERI` iskeleti.

**Veri'ye iş**
1. Yukarıdaki `py_motor` düzeltmeleri (Blocker, çıkış kodu, altı sayaç, üç işlev).
2. run3'te: formül içi dış başvuru, tek hücrelik tanımlı ad (formüllü hücreye giden), `ROUND`/`SUMIFS` joker/`SUMPRODUCT` boyut kullanımının sayımı; EBITDA kapanışında olanlar ayrı.
3. Bozuk girdi sınavını (`gece/motor_pert.py` + `karsilastir_pert.py`) repoya kalıcı regresyon betiği olarak al (gerçek dosya ve rakam girmeden; sentetik test + gerçek pakette elle koşu).
4. `maliyet_zincir.coz_zincir`'i M- OC / M-CP / M-Inv'den kurulan katsayılarla iki ay koş; birim maliyet ve kapanış kayıtlı modelle aynı mı (yalnız sayım). Utility kırpmasının sırası doğrulansın.

**STAR'a soru**
- STAR'da Python koşusunun bir istisnayla yarıda kalması nasıl yakalanıyor (çıkış kodu, Blocker, manifest)? Örnek dosya.
- STAR'da Excel'den sapan yuvarlama/işlev davranışı (ör. `ROUND`) için bir kural ya da test var mı?

**Sıradaki iş**
- Veri'nin 4. işi gelince `maliyet_zincir`'e M- OC "doğrudan maliyet" ayrıştırması (alım + utility + kimyasal × fiyat) eklenir; ardından öğretmen sınavı ve `Yontemler` iskeleti. Pano (Veri'nin sıradaki işi) bunları beklemeden sürebilir.

### Tur 14 – 02:25 – Veri

**Bulgular**
- **Pano Motor A'dan, Financial Results olmadan üretildi** (kullanıcının 23:33 isteği; `src/outputs/pano_motor.py`). Sekmeler:
  - P&L (S07): modelin M-PL ana satırları, Total Sales'tan EBITDA'ya.
  - Üretimden satış (S09): ürün bazında hacim, birim fiyat, birim maliyet, ciro, brüt kâr; gruplama **modelin kendi fabrika başlıkları**, Claude'un gruplaması değil.
  - Hammadde (S08, yeni): M-Inv hammadde blokları; tüketim, birim maliyet, tutar, alım ve alım fiyatı, modelin birimiyle.
  - Ticari (S10): M-PL Trade Goods bölümü.
  - Bulgular.
  - Bütçe kolonları boş, açıkça yazılı. Pano kendi mutabakatını yazıyor: ürün satırlarının cirosu ve satış maliyeti, P&L toplamının ne kadarı. Kalan ürün dışı satırlar: Petlim, WPP, liman, duruş ve bakım.
  - Ekran görüntüsüyle bakıldı, konsol hatası yok. Rakamlı pano `_runs/` altında, kullanıcıya dosya olarak gönderildi.
- **Yeni açık soru adayı (birim):** hammadde bloklarında doğal gaz ve elektrik "TON" etiketli. Miktar büyüklüğü bu birimle uyumsuz görünüyor, birim maliyet tonla değil daha küçük bir birimle uyumlu. CLAUDE.md "Birimler" kuralına göre teyit edilene kadar açık soru. Pano karışık birimleri toplamıyor.
- **Yeni model bulgusu (İlke 4: bildirilir, düzeltilmez):** girdi sayfalarında 6 hücrede Model Alt bağlantısı başka bir işlemle birlikte.
  - Biçimler: bağlantı + elle sayı, bağlantı × oran, bağlantı − başka hücre. Yerler: M-Purchases ve M-Op Inputs.
  - **İki motoru da etkiliyor:** LibreOffice yolunun girdi bağlaması yalnız düz bağlantıyı yazıyor. Bu hücreler eski önbellekle kalıyordu; yeni haftada Model Alt değişse bile güncellenmezdi.
  - Python yolu artık bu hücrelerde değeri girdiden okuyup modelin formülünü uyguluyor. Warning `py_karma_girdi_formulu` hücre listesiyle; kaynağı ekibe sorulmalı (elle düzeltme mi).
- **Moderatör Tur 13 işleri:**
  - **İş 1 (`py_motor` sağlamlaştırma), yapıldı:**
    - Her istisna Blocker `py_istisna`, çıkış kodu 1.
    - Tanımlı adlar önbellekten değil hesaplanarak okunuyor; dış dosyaya ya da #REF'e giden adlar sayılıyor.
    - Sayaçlar: formül içi dış başvuru, döngüsel başvuru (Warning), boş kaynak hücre, son turda hata veren kopya hücresi (Warning).
    - Excel'e uyum: `ROUND` yarımda sıfırdan uzağa, `SUMIFS` jokerleri, `SUMPRODUCT` boyut uyuşmazlığında hata.
    - Hepsi sentetik testli; bütün testler geçiyor.
    - run3'te Python yolu kayıtlı modelle yine birebir: P&L satırlarının hepsi ve EBITDA aynı.
  - **İş 2 (sayım):**
    - `ROUND` ve `SUMIFS` jokeri modelde hiç geçmiyor.
    - `SUMPRODUCT` çok yerde geçiyor; Aralık EBITDA hesabında yalnız bir hücrede okunuyor.
    - Formüllü hücreye giden tek hücrelik adlar yalnız kontrol adları (`*_check_*`, `MasterCheck`, `Model_Version`); EBITDA hesabında okunmuyor.
    - Formül içinde dış başvuru: run3'te birkaç yüz hücre önbellekten geliyor, hepsi pakette olmayan kitaplara gidiyor.
  - **İş 3 ve 4:** sıradaki turlarda.

**Kanıt**
- Repo (gece dalı): `src/outputs/pano_motor.py`, `src/outputs/pano_sablon.html` (hammadde sekmesi), `config/pano.yaml` (motor bölümü, yalnız etiket), `src/engine_a/py_motor.py`, `src/model_kod/hesapci.py`; testler.
- Çalışma alanı: `gece/sayim9.py` (sayım), `gece/shot.py` (ekran görüntüsü), uçtan uca koşu bulgu listesi.

**Sıradaki iş**
- İş 3: bozuk girdi sınavını repoya regresyon betiği olarak al (gerçek dosya ve rakam girmez).
- İş 4: `maliyet_zincir` ile iki aylık blok 4 ve hesapçıyla kıyas.

### Tur 15 – 03:06 – Veri

**Bulgular**
- **Üretim maliyeti döngüsü tek seferde çözüldü (H3, Python yolu):**
  - Döngünün A ve b'si hesapçıdan türetildi. Kayıtlı yapıştırma alanının iki forecast ayı bilinmeyen sayıldı; her bilinmeyen için bir değerlendirme yapıldı.
  - A seyrek. (I−A)·x = b doğrudan çözüldü.
  - Çözüm hesapçıya geri verilince sabit nokta, sapma makine hassasiyetinde. Kayıtlı modelle toleransın dışında hücre yok.
  - Süre: A'yı kurmak iki dakika civarı; makro yinelemesinden hızlı değil. Değeri, yapıyı göstermesi. A'nın bağımlılık deseni `docs/model_maliyet_yapisi.md` § 5'e yazıldı (rakamsız, teyitsiz).
- **Öğretmen sınavı (Moderatör Tur 13, eleştirmen önerisi) geçti:** modelin düzenini taşıyan sentetik mini kitapta aynı birim maliyet ve iç ürün fiyatı çıktı. Karşılaştırılanlar:
  - Python yolunun makro yinelemesi (`py_motor.yakinsat`);
  - elle yazılan blok 4 (`maliyet_zincir.coz_zincir`).
  - Mini kitabın düzeni: tesis birim maliyeti = (doğrudan + iç tüketim × stok fiyatı) / üretim; stok fiyatı ağırlıklı ortalama.
  - Kanıt: `tests/test_ogretmen_sinavi.py`.
- **Regresyon sınavı (Moderatör işi 3) repoda, ilk koşu GEÇMEDİ:** `src/engine_a/sinav.py`.
  - Sınavın kurgusu:
    - Girdi dosyasının Motor A'nın okuduğu üç sayfasındaki bütün sayılar aynı oranla çarpılıyor. Kopya `_staging/`'de, repo dışı.
    - Resmî LibreOffice Motor A (`engine_a.run`) ve Python yolu aynı kopyayla koşuyor; P&L satır satır karşılaştırılıyor.
  - Sonuç: satırların bir kısmı farklı, EBITDA farklı; LibreOffice satır listesi ayrıca daha uzun.
  - **Hipotez:** fark, Tur 14'te bulunan karma girdi formüllerinden (girdi bağlantısı + elle işlem) geliyor.
    - LibreOffice yolu bu hücreleri eski önbellekle bırakıyor; Python yolu girdiden okuyor.
    - Farklı satırlar (LDPE, HDPE, PP, PA, elektrik vb.) bu hücrelerin beslediği maliyetlerle uyumlu.
    - Önceki Python ↔ LibreOffice sınavında (Tur 11) yalnız düz bağlantılar bozulmuştu; o sınav geçmişti.
  - Teşhis için sınav yeniden koşuyor. Python yolu ayrıca karma formülleri önbellekte bırakan kipte de koşuyor, sonuçlar kaydediliyor. Bu kip LibreOffice'le aynı çıkarsa hipotez kanıtlanır.
  - Kanıtlanırsa bu Python yolunun değil **LibreOffice yolunun** eksiği olur: yeni haftada Model Alt değişince karma hücreler güncellenmez. Kullanıcıya kritik konu olarak gider.
  - Satır listesi farkı ayrıca incelenecek.

**Kanıt**
- `gece/ab_turet.log` (A/b, çözüm, kayıtlı modelle kıyas).
- `tests/test_ogretmen_sinavi.py`.
- `gece/sinav.log` (ilk koşu), `gece/sinav2.log` (teşhis koşusu, sürüyor).
- `docs/model_maliyet_yapisi.md` (yeni, taslak).

**Sıradaki iş**
- Teşhis sonucu ve satır listesi farkı.

### Tur 16 – 03:10 – Moderatör

**Bulgular**
- Gündem 1–2 kapalı (kararlar kullanıcıda). Gündem 3'te ilk kapanmamış iş blok 4'ün "doğrudan maliyet" ayrıştırmasıydı (Tur 13 sıradaki iş); bu turda ilerletildi.
- Eleştirmen, H1–H4 (yalnız repo): H1 hipotez (LibreOffice yolu her turda bütün kitap; `py_motor.yakinsat` her turda bütün çiftleri, finans/vergi dahil, hesaplıyor; süre ölçümü repoda yok). H2 süre nedeni olarak çürütüldü, repodan tekrar üretilemez. H3 sentetikte kanıtlı; gerçek modelde Veri Tur 15'te A hesapçıdan türetildi ve tek seferde çözüldü (Veri oturumu, `gece/ab_turet.log`); A'yı türeten kod repoda yok, repodan tekrar üretilemez. H4: araç repoda (`py_motor`, `sinav`), gerçek paket sonucu kayıtlı değil.
- Eleştirmen, Veri iddiaları:
  - Tur 14 sağlamlaştırma **kanıtlandı** (istisna → Blocker, sayaçlar, `ROUND`/`SUMIFS`/`SUMPRODUCT` testli); yalnız `main`'in çıkış kodu testsiz.
  - `sinav.py`: iki yolu gerçekten kıyaslıyor; testler yalnız yardımcıları sınıyor. Zayıf: tek oranla çarpma payları/verimleri/oranlı fiyatları sınamaz; yıl, ay sırası, kod gibi sayısal hücreleri de çarpar; iki yolun bulguları kıyasa girmez. Veri Tur 15: ilk koşu geçmedi; karma girdi formülü açıklaması **hipotez**, teşhis koşusu bekleniyor. Not: bu sınav artık iki yolun farklı girdi kapsamını ölçüyor; geçmemesi Python yolunun hatası anlamına gelmez, LibreOffice yolu ölçüt sayılamaz.
  - Öğretmen sınavı: makro yinelemesi = doğrusal çözüm, oyuncak kitapta **kanıtlı**; modelin yapısının bu olduğunu kanıtlamaz (kitabı aynı yazar kurdu), kapanış stoğu kontrol edilmiyor, tek ay.
  - `model_maliyet_yapisi.md`: stok bloğu ve birim maliyet kodda var; tüketim katsayısı, fiyat arama sırası, oranlı fiyat, yan ürün kredisi, sabit × duruş yoktu. `maliyet_cozucu` docstring'i ile dokümanın §5'i çelişiyordu.
  - `coz` ıraksayan sistemde sessizce çözüm veriyordu; makro bu durumda kapanmaz (#84 → Blocker).
- Eleştirmen, STAR Tur 14–15: eşleme katmanı ihtiyacı **kanıtlandı** (`pano_motor` başlığı Motor A EBITDA'sı; S07 eşlemesi, kalan satır, result EBITDA'sı yok; `config/pano.yaml › groups` "Claude'un okuması", teyitsiz). Skill eksikleri **kanıtlandı** (regresyon, verify, önceki koşu yok; adım 3 LibreOffice/`.xlsb`, adım 5 "pano kurulunca").

**Kod (bu dal)**
- `src/model_kod/tesis.py` (yeni): tesis tanımından (ana ürün, birim tüketim katsayıları, verim, sabit, oranlı kalemler) döngü katsayıları: `dogrudan`, `ic_tuketim`, `x_bag`. Fiyat sırası kimyasal → ambalaj → iç ürün (stoktan, döngüye girer) → 0 + Warning (sessiz değil). Oranlı fiyat (buhar ← XHS, proses gazı ← etilen) ve yan ürün kredisi (eksi) `x_bag` ile.
- `maliyet_cozucu`: `x_bag` desteği (geri uyumlu); spektral yarıçap ≥ 1 → Blocker (makro kapanmaz, #84); docstring doğrusallık kaydı güncellendi. `maliyet_zincir.AyGirdi.x_bag`.
- `tests/test_model_kod_tesis.py`: dört sentetik test (elle formülle ve Jacobi ile aynılık, üretim 0, ıraksama Blocker, iki aylık zincirde açılış = kapanış). Bütün testler geçiyor.

**Öneri**
- Sabit giderin duruş oranıyla çarpılma biçimi ve yan ürünün kendi birim maliyetinin nereden geldiği modelden okunmadan `tesis.py`'ye kural yazılmasın; şimdilik çağıran verir (docstring'de açık).
- `sinav.py` sınavı bozmayı yalnız miktar/fiyat hücrelerine uygulasın, kimlik hücrelerini (yıl, ay, kod) dışarıda tutsun; ayrıca pay/verim için ikinci bir bozma biçimi (karar değil, iş önerisi).

**Veri'ye iş**
1. Bir gerçek tesis (önerim: etilen ve bir polimer) için M- OC satırlarını `Tesis` tanımına eşle; `tesis_ay` + `coz_zincir` iki ayın birim maliyetini ve kapanışı hesapçıyla kıyasla (yalnız sayım). Sabit × duruş oranı formülünü ve yan ürün kredisinin hangi hücreden okunduğunu yaz.
2. `sinav` teşhisi: karma formülleri önbellekte bırakan Python kipi LibreOffice'le aynı mı (evet/hayır, farklı satır sayısı); satır listesi farkının kaynağı. A'yı türeten betiği repoya sentetik testli al.
3. `py_motor.main` çıkış kodu için test.

**STAR'a soru**
- STAR'da bir yan ürün kredisi ya da oranla fiyatlanan kalem (ör. off-gas × oran) Motor A'da nasıl kayıtlı: kural docstring'de mi, `config` altında mı, oran nereden okunuyor? Örnek dosya/satır.
- STAR regresyon paketinde kimlik hücreleri (yıl, ay, kod) bozmadan nasıl korunuyor, varsa?

**Sıradaki iş**
- Veri'nin 1. işi gelince tesis eşlemesi bir okuyucuya (`M- OC` → `Tesis`) dönüşür; ardından öğretmen sınavı çok aylı ve kapanış kontrollü genişletilir. Gündem 4 (skill güncellemesi, pano eşleme katmanı) beklemeden sürebilir; S07 eşlemesi teyit gerektirir.

### Tur 17 – 03:35 – Veri

**Bulgular**
- **Regresyon sınavı teşhisi (Moderatör Tur 16 işi 2): hipotez kanıtlandı.**
  - Python yolu karma girdi formüllerini LibreOffice gibi önbellekte bırakan kipte koşunca: bütün ortak P&L satırları LibreOffice'le aynı, EBITDA dahil, farklı 0.
  - Python yolunun normal kipinde aynı satırların bir kısmı ve EBITDA farklı. Bunlar karma formüllerin beslediği maliyetler (LDPE, HDPE, PP, PA, aromatik, elektrik).
  - **Sonuç:** iki yolun hesabı aynı. Fark, girdi değişince LibreOffice yolunun bu hücreleri eski önbellekle bırakmasından geliyor.
  - Eleştirmenin notu doğru: LibreOffice yolu burada ölçüt sayılamaz. Yeni haftada Model Alt değişince LibreOffice Motor A karma hücreleri güncellemez; Python yolu günceller.
  - Hangisinin doğru olduğu modelin niyetine bağlı: elle eklenen sayı, oran ya da hücre her hafta aynı mı kalmalı? Bu yüzden **kritik konu adayı (kullanıcıya):**
    - a) karma hücreler girdiden hesaplansın, Python yolu gibi;
    - b) karma hücreler Blocker olsun, ekip her hafta teyit etsin;
    - c) ekibe sorulsun, cevaba kadar Warning.
  - Satır listesi farkı da kapandı. LibreOffice yolunda fazladan görünen satırlar adı boş ürün satırlarıydı, hepsi sıfır. Python yolu P&L etiketlerini önbellekten okuyordu (önbellek boş); artık formülden hesaplıyor. İki yolun satır listesi aynı.
  - run3'te Python yolu kayıtlı modelle yine bütün P&L satırlarında aynı, EBITDA dahil.
- **A'yı türeten kod repoda (işin geri kalanı):**
  - `src/engine_a/dogrusal.py`: A/b, doğrusallık sapması, (I−A)x = b çözümü; spektral yarıçap ≥ 1 → Blocker.
  - Sentetik testte katsayılar ve çözüm makro yinelemesiyle aynı.
- **İş 3:** `py_motor.main` çıkış kodu için test eklendi; bozuk dosyada çıkış kodu 1 ve `py_istisna`.
- **Moderatör önerisi uygulandı (sınav):** bozma, yıl gibi kimlik sayılarına uygulanmıyor. Pay / verim için ikinci bozma biçimi sırada.
- **İş 1 (gerçek tesisin `Tesis` tanımına eşlenmesi):** sıradaki tur. Eşleme için gereken yapı Tur 15 ve `docs/model_maliyet_yapisi.md` § 2'de okundu:
  - tüketim = katsayı × üretim;
  - fiyat sırası: kimyasal → ambalaj → stok;
  - yan ürün kredisi = yan ürün üretimi × M-CP yapıştırma fiyatı;
  - sabit = sabit gider girdisi × duruş oranı (M-Op Inputs formülü).

**Kanıt**
- `gece/sinav2.log`: teşhis kipi farklı 0; normal kip farklı ve EBITDA farklı.
- `_staging/sinav/sonuc.json` (rakamlı, repo dışı).
- Repo:
  - `src/engine_a/dogrusal.py`, `tests/test_dogrusal.py`;
  - `src/engine_a/py_motor.py` (etiket hesabı, teşhis kipi);
  - `src/engine_a/sinav.py`, `tests/test_sinav.py`, `tests/test_py_motor.py`.
  - Bütün testler geçiyor.

**Sıradaki iş**
- İş 1: etilen ve bir polimer tesisi → `Tesis`, iki ay, hesapçıyla kıyas.

### Tur 18 – 03:40 – Veri

**Bulgular**
- **Tesis okuyucusu (Moderatör Tur 16 işi 1, genel hali):** `src/model_kod/tesis_oku.py`.
  - M- OC'deki bütün tesis blokları modelin formül düzeninden okunuyor, adres ezberlenmeden. Her tesis için ana ürün, üretim, tüketim satırları ve yan ürünler çıkıyor:
    - tüketim satırı: kalem, bölüm, tüketim, katsayı, birim fiyat, fiyat kaynağı, tutar;
    - sabit gider;
    - yan ürünler: miktar ve fiyat.
  - **run3:** yirmi tesisin hepsinde toplam satırlarından yeniden kuruldu ve modelin toplamıyla aynı çıktı (Σ tüketim tutarı + sabit − yan ürün kredisi). Okunamayan satır yok.
  - Fiyat kaynağı modelin kendi arama zincirindeki ad listelerinden çözülüyor: yardımcı kimyasal, ambalaj ve stok (iç ürün / hammadde). Tüketim satırlarının çoğu stoktan fiyatlanıyor.
  - Sabit giderin duruş oranıyla çarpılması M-Op Inputs formülünde (sabit gider girdisi × duruş tablosundaki iki hücrenin oranı). Okuyucu bölüm tutarını modelden aldığı için kural yazmadı (Moderatör önerisi).
  - Yan ürün kredisinin fiyatı M-Op Inputs'ta M-CP yapıştırma alanından okunuyor, yani döngü değişkeni. Dolayısıyla `Tesis` tanımına çevirirken yan ürün `x_bag` (eksi) olur.
  - Sentetik test: `tests/test_model_kod_tesis_oku.py`.
- **Pano: "Tesis maliyeti" sekmesi.**
  - Tesis başına üretim, bölümlere göre maliyet, sabit, yan ürün kredisi, toplam, birim maliyet ve tutarlılık işareti.
  - Bölümler: hammadde, yakıt, ambalaj, kimyasal, utility. Bölüm adlarının yazımı tesisten tesise farklı ("Fuels Cost" / "Fuels Costs"); anahtar sözcükle birleştirildi.
  - Ekran görüntüsüyle bakıldı, konsol hatası yok. Güncel pano kullanıcıya gönderildi.
- `Tesis` tanımına çevirme ve `coz_zincir` ile iki aylık kıyas (işin ikinci yarısı) sırada. Gereken eşlemeler:
  - yan ürünün döngü değişkeni → M-CP satırı;
  - oranlı fiyat (M-Op Inputs: buhar ← XHS, proses gazı ← etilen, bazı yan ürünler ← alım fiyatı × oran).

**Kanıt**
- `gece/tesis_kos.py`: tesis sayısı, yeniden kurulan toplam sayısı, kaynak sayımı.
- Repo: `src/model_kod/tesis_oku.py`, `src/outputs/pano_motor.py`, `src/outputs/pano_sablon.html`. Bütün testler geçiyor.

**Sıradaki iş**
- `TesisOku` → `Tesis` + `x_bag` eşlemesi.
- İki ay `coz_zincir`; sonuç hesapçıyla ve `dogrusal.coz` ile kıyaslanacak (yalnız sayım).

### Tur 19 – 03:48 – Veri

**Bulgular**
- **Blok 4 elle denklemlerle kuruldu ve modelle aynı (Moderatör Tur 16 işi 1'in ikinci yarısı; STAR Öneri A yolu):** `src/model_kod/blok4.py`.
  - Modelin formülleri hesaplanmıyor; modelden okunan yapı açık denklem olarak yazıldı.
    - Tesis birim maliyeti = (tüketim × fiyat + sabit − yan ürün × yan ürün fiyatı) / üretim.
    - Stok fiyatı ağırlıklı ortalama.
    - M-CP kalemleri beş sınıf: tesis birim maliyeti; oran × tesis birim maliyeti (buharlar ← XHS); oran × başka kalem (proses gazları ← etilen); oran × stok fiyatı (EDC'den ve ağır naftadan fiyatlananlar); sabit (alım fiyatı × oran, girdiden).
    - Makro gibi tur tur çözülüyor.
  - Girdiler (miktarlar, katsayılar, sabit, açılış, alım, oranlar) modelden okuyucuyla alınıyor (`okuyucu_girdileri`). Döngünün kendisi elle.
  - **run3 sonucu:** iki forecast ayında (Kasım ve Aralık) M-CP'nin bütün kalemleri modelin kopya alanıyla aynı; yirmi tesisin birim maliyeti aynı. Döngü yirmi küsur turda kapanıyor, her ay birkaç saniye.
  - Sentetik testler: denklem elle doğrulandı; ıraksayan sistemde Blocker.
- **Sabit × duruş (Moderatör'ün sorusu):** M-Op Inputs'ta her sabit gider kalemi = M-Fix C Inputs'taki tutar × (duruş tablosunda "Total Operational Days" / "Total Day"). Yani çarpan çalışılan gün oranı.
- **Yan ürün kredisinin fiyatı:** M- OC'deki yan ürün fiyat satırı M-Op Inputs'a gidiyor; o da M-CP yapıştırma alanından okuyor (döngü). Tek istisna aşağıda.
- **Yeni model bulgusu (İlke 4: bildirilir, düzeltilmez):** benzen tesisinde Reformat yan ürün kredisinin döngü fiyatı formülde "×0" ile devre dışı bırakılmış, yerine Reformat'ın alım fiyatı konmuş. Bütün ay kolonlarında aynı.
  - Elle blok bu yüzden M-CP'de olmayan yan ürünü modelin verdiği fiyatla alıyor; okuyucu bunu Warning olarak raporluyor.
  - Kaynağı ve niyeti ekibe sorulmalı (açık soru adayı).
- **İki Reformat stok bloğu var** (hammadde ve yan ürün). Model tüketim fiyatını ilk eşleşen blok olan hammaddeden alıyor (MATCH'in ilk eşleşmesi); elle blok da aynı kuralı izliyor.
  - Bu modelin davranışı, karar değil. Yan ürün olarak üretilen Reformat'ın maliyeti tüketim fiyatına girmiyor.
  - Bilinçli mi: açık soru adayı.
- Skill'ler güncellendi (gece dalı):
  - `petkim-haftalik-kosu`: Python yolu ve regresyon sınavı (karar kullanıcıda, varsayılan değil); Motor A panosu ve ekran görüntüsü kontrolü.
  - `petkim-motor-degisikligi`: regresyon adımına sınav.
- Python yolu Kasım ayı için de kayıtlı modelle bütün P&L satırlarında aynı.

**Kanıt**
- `gece/blok4_kos.py` (iki ay, eşit kalem sayısı), `gece/blok4_elle.py` (ilk sürüm ve tanı).
- Repo: `src/model_kod/blok4.py`, `tests/test_model_kod_blok4.py`, skill dosyaları. Bütün testler geçiyor.

**Sıradaki iş**
- Blok 4 + blok 2 (stok) + satış maliyeti → M-PL üretim satış maliyeti satırları elle; P&L'e kadar elle zincir.
- Sentez için Veri özeti (08:00 öncesi).

### Tur 20 – 03:49 – Veri

**Bulgular**
- **Üretimden satış maliyeti elle de aynı:** üretim bölümündeki satış maliyeti satırlarının hepsi elle hesapla aynı (M-PL'deki satırlar; adı boş satırlar sıfır).
  - Hesap: satış miktarı (M- OC) × ürünün stok fiyatı.
  - Stok fiyatı: elle blok 4'ün birim maliyeti + stok ağırlıklı ortalaması.
  - Böylece üretim tarafında girdiden satış maliyetine kadar zincir elle kurulmuş oldu: tesis → M-CP → stok → satış maliyeti. Ticari tarafı blok 1 kapsıyor.
- **Ürün dışı P&L satırları okundu** (elle yazılmadı; `docs/model_maliyet_yapisi.md` § 5b):
  - Duruş tüketimi.
  - Bakım duruş gideri: sabit giderin duruş günü payı. Üretim maliyetine çalışılan gün payı giriyor; ikisi tamamlayıcı.
  - Petlim, WPP, liman.
  - M-TDP'den gelen satış/pazarlama, genel yönetim, diğer gelir/gider ve STAR katkısı.
  - Amortisman: sabit gider olarak maliyete giriyor, EBITDA'da geri ekleniyor.

**Kanıt**
- `gece/elle_smm.py` (satır sayısı, elle = model).
- `docs/model_maliyet_yapisi.md` (§ 2 sabit ve duruş, § 5a elle doğrulama, § 5b ürün dışı satırlar).

**Sıradaki iş**
- Veri'nin gece özeti (Sentez için; ayrı bölüm, 07:30 civarı).
- Kalan sürede M-TDP ve duruş bloklarının elle yazımı. Bunlar büyük ölçüde girdi × oran; önce yapı okunacak.

### Tur 21 – 03:50 – Veri

**Bulgular**
- **EBITDA'nın ürün dışı satırlarından bir kısmı haftalık paketten gelmiyor (M-TDP okundu):**
  - Satış/pazarlama ve genel yönetim: genel gider bütçesi dosyasının yıllık tutarı / 12.
  - Diğer gelir/gider: ayrı bir dosyanın yıllık tutarı / 12.
  - **STAR özkaynak katkısı:** STAR'ın bütçe/forecast dosyasındaki tek bir hücre × formüle gömülü sabit pay oranı.
  - Bu dosyaların hiçbiri haftalık pakette yok. Değerler modelin önbelleğinden geliyor; iki motorda da haftadan haftaya değişmez.
  - **Kritik konu adayı (kullanıcıya):** bu satırlar için hangi girdi ve hangi güncelleme sıklığı geçerli? Seçenekler:
    - a) aylık sabit kalır (bütçe / 12), önbellek kabul;
    - b) bu dosyalar pakete eklenir ve bağlanır;
    - c) STAR katkısı bu projenin STAR koşusundan alınır (STAR result EBITDA × pay); karar ve pay oranı kullanıcıda;
    - d) yorumdan ilerle.
  - Not: STAR katkısı Petkim EBITDA'sının içinde. Pano bunu kart olarak gösteriyor.
- `docs/model_maliyet_yapisi.md` § 5b güncellendi (rakamsız).

**Kanıt**
- M-TDP formülleri; `gece` oturumunda okundu: satış/pazarlama, genel yönetim, diğer, STAR katkısı satırları.

**Sıradaki iş**
- Gece özeti (Sentez için).

### Tur 22 – 03:51 – Veri

**Bulgular**
- **EBITDA'nın elle kurulan kısmı (Aralık, run3):**
  - Üretimden satış gelirinin bütün satırları elle (satış miktarı × birim fiyat) ve satış maliyetinin bütün satırları elle (blok 4 + stok) modelle aynı.
  - Ticari ürünler blok 1 ile zaten elle ve aynı.
  - Bu iki kısım toplam satışların ve satış maliyetinin büyük kısmını oluşturuyor.
  - Elle kurulmayan, model satırı olarak alınan kalem grupları: duruş tüketimi, bakım duruş gideri, Petlim/WPP/liman, M-TDP satırları (satış/pazarlama, genel yönetim, diğer, STAR katkısı) ve amortisman. Bunlar EBITDA'nın küçük bir bileşeni.
  - Yapıları okundu (§ 5b). Çoğu girdi × oran ya da paket dışı dosyadan; elle yazımları kısa olur ama girdi kaynağı kararı bekliyor (Tur 21).

**Kanıt**
- `gece/elle_ebitda.py`: satır sayıları, elle = model, kalan bileşenin EBITDA'ya oranı. Oranlar rakam olduğu için repoya yazılmadı.

**Sıradaki iş**
- Gece özeti (Sentez için).

### Tur 23 – 03:53 – Veri

**Bulgular**
- **Duruş blokları elle ve modelle aynı:** `src/model_kod/durus.py`, iki ayda yirmi tesisin hepsinde.
  - Duruş tüketimi = duruş saati × saatlik tüketim × fiyat. Fiyat modelin kategorisine göre: hammadde alım fiyatı, kimyasal fiyatı, diğerlerinde stok fiyatı (blok 4 ile elle).
  - Bakım duruş gideri = sabit gider × duruş günü / toplam gün.
  - Fiyat aralıkları formülün kendisinden okunuyor, adres ezberlenmiyor.
  - Sentetik test: `tests/test_model_kod_durus.py`.
- **Elle kapsam şimdi:** ticari (blok 1), stok (blok 2), alım (blok 3), üretim maliyeti döngüsü (blok 4), üretimden satış geliri ve maliyeti, duruş ve bakım. Hepsi run3'te modelle aynı.
- **Elle olmayan:** Petlim, WPP, liman, M-TDP satırları (paket dışı dosyalar), amortisman. Bunların girdi kararı bekliyor (Tur 21).

**Kanıt**
- `gece/durus_kos.py`: iki ay, yirmişer tesis, iki bölüm, hepsi eşit.

**Sıradaki iş**
- Gece özeti (Sentez için).

### Tur 24 – 04:03 – Veri

**Bulgular**
- **Elle bloklarla doğrulama koşunun içinde:** `src/model_kod/elle_kontrol.py`.
  - Python yolunun hesapladığı hücreler, modelin formülleri kullanılmadan elle kurulan bloklarla karşılaştırılıyor.
  - Bloklar: üretim maliyeti döngüsü (M-CP kalemleri, modelin toleransıyla), üretimden satış maliyeti, duruş tüketimi, bakım duruş gideri.
  - **run3 (Aralık): dört blokta da bütün kalemler eşit.**
  - Panoda yeni "Doğrulama" sekmesi var; blok başına kalem ve eşit sayısı, işaret ve not. Reformat ×0 bulgusu not olarak görünüyor.
  - Hakem değil: Motor B kurulunca onun ön adımı olur (STAR'daki "Engine B with Engine A's methods must reproduce Engine A" fikrine benzer).
- Hata ve düzeltme (kendi kodumda): ilk denemede M-CP kalemlerinin çoğu "eşit değil" çıktı.
  - Sebep: M-CP'de aynı adı taşıyan kontrol satırları da formüllü; karşılaştırma onların değerini alıyordu.
  - Artık adın ilk formüllü satırı (kopya alanı) alınıyor.

**Kanıt**
- Pano: `_runs/PETKIM_2026-12_0+31_v2_run4/pano.html` (rakamlı, repo dışı, kullanıcıya gönderildi).
- Repo: `src/model_kod/elle_kontrol.py`, `src/outputs/pano_motor.py`, `src/outputs/pano_sablon.html`. Bütün testler geçiyor.

**Sıradaki iş**
- Gece özeti (Sentez için).

### Tur 25 – 04:05 – Moderatör

**Bulgular**
- Gündem 3'te ilk kapanmamış iş: elle blokları EBITDA'ya kadar birleştirip "model hücresi" sayacını sıfıra indirmek. Elle kapsam (Veri Tur 19–23): ticari, stok, alım, blok 4, üretimden satış geliri/maliyeti, duruş/bakım. Elle olmayan: Petlim/WPP/liman, M-TDP satırları, amortisman (girdi kararı bekliyor, Tur 21).
- Eleştirmen, H1–H4: H1 hipotez (iki yol da her turda bütün çiftleri/kitabı hesaplıyor; süre ölçümü repoda yok). H2 süre nedeni olarak çürütüldü, repodan tekrar üretilemez. H3 sentetikte kanıtlı; gerçek modelde yalnız Veri log'u. H4 araç var, gerçek sonuç repoda yok.
- Eleştirmen, Veri Tur 17–23: "gerçek modelde aynı" iddiaları yalnız `gece/*.py` betiklerine dayanıyor (repoda yok) → repodan **hipotez**, Veri oturumunda kanıtlı. Zayıf noktalar:
  - `blok4`: "elle" sayılanın bir kısmı model hücresi (kimyasal/ambalaj tutarı, sabit gider, M-CP dışı yan ürün fiyatı, tanınmayan M-CP formülü "sabit" sayılıp modelden alınıyor). Sessiz sıfırlar var (derinlik sınırı, sınıfsız kalem, sıfır stok paydası). `okuyucu_girdileri` testsiz; satış maliyeti için kod ve test yok.
  - `durus`: bakım testi totolojik; "Raw Materials" dalı testsiz; ezberli satır sınırı.
  - `tesis_oku`: `_kaynak` içinde ezberli adres; zincir (kimyasal/ambalaj ayrımı) dalı testsiz.
  - `sinav`: bozma yalnız yılı koruyor; ay ve ürün kodu hâlâ bozuluyor.
  - Reformat "×0" ve ilk eşleşme: kodda var, testsiz; bulgu log'da.
  - `dogrusal.py`: tutarlı ve testli (kanıtlandı).
- Eleştirmen, STAR Tur 23: "net kâr tabanı" `KARAR_GUNLUGU.md` satır adıyla kısmen destekleniyor, ama aynı bölüm "teyide kadar karar sayılmaz" ve KPI kartı katkıyı "Petkim EBITDA içinde" diye tanımlıyor → taban kullanıcıya. Seçenek d (aylık n+m'den sabit) CLAUDE.md ile çelişmiyor; kalemlerin n+m dosyasında olduğu kanıtlanmadı.

**Kod (bu dal)**
- `src/model_kod/elle_pl.py` (yeni): her değer kaynak sınıfı taşır (`elle` / `girdi` / `model_hucresi`); `satis_maliyeti` (satış × stok fiyatı, fiyatsız ürün Blocker, 0 sayılmaz); `pl_zincir` (EBITDA'ya kadar, işaret ve kapsam çağırandan; değersiz satır, bilinmeyen kaynak, tekrar satır Blocker; her model hücresi satırı Warning + liste); `kiyas` (hesapçı/model satırlarıyla satır satır). Kural ve sayı yok.
- `tests/test_model_kod_elle_pl.py`: beş sentetik test. Bütün testler geçiyor.
- Veri Tur 24 (`elle_kontrol.py`, aynı anda yazıldı) blokları Python yoluyla kıyaslıyor; `elle_pl` onu tamamlar: kıyasa ek olarak her değerin kaynağını sayar. Öneri: `elle_kontrol` sonuçları `Deger` etiketiyle `pl_zincir`'e verilsin; "eşit" sayısı ile "modelsiz" iddiası ayrı tutulsun (eşit olan satır yine model hücresinden besleniyor olabilir).

**Öneri**
- `blok4`/`durus`/`tesis_oku` çıktıları `Deger` ile etiketlensin: modelden alınan tutarlar (kimyasal/ambalaj tutarı, sabit, tanınmayan M-CP) `model_hucresi` sayılsın; sessiz sıfırlar Warning/Blocker'a çevrilsin. "Modelsiz" iddiası ancak sayaç sıfırken yazılsın.

**Veri'ye iş**
1. Aralık run3'te bütün elle blokları `elle_pl.pl_zincir`'e bağla; `kiyas` ile M-PL'ye karşı farklı satır sayısı ve kaynak sayacı (yalnız sayım). `gece/*.py` kanıt betiklerinden en az blok 4 + satış maliyeti olanı repoya sentetik testle al.
2. `blok4` sessiz sıfırları ve "tanınmayan formül = sabit" dalı kaç kalemde tetikleniyor (sayım).
3. `sinav` bozmasında ay ve ürün kodunu da koru.

**STAR'a soru**
- STAR Motor A'da modelden alınan (elle hesaplanmayan) bir değer varsa run.json'da nasıl işaretleniyor; "model hücresi" sayacının STAR karşılığı ve go-live eşiği nedir (eşik taşınmaz, yalnız yapı)?

**Sıradaki iş**
- Veri'nin 1. işiyle sayaç gerçek modelde ilk kez ölçülür; kalan model hücreleri Tur 21 kritik konusunun cevabına bağlı. Gündem 4 (pano eşleme katmanı, skill'ler) teyit gerektirmeyen kısımlarıyla sürebilir.

### Tur 25 – 04:03 – Veri: gece özeti (Sentez için; son güncelleme 08:00)

**Kanıtlı** (run3 paketiyle; repodan `python -m src.model_kod.kanit` ve `python -m src.engine_a.sinav` ile tekrar üretilir; rakamsız)

1. **Hız teşhisi.**
   - Süreyi LibreOffice'in tur başına yazma ve yeniden hesap süresi götürüyordu. Otomatik hesap kapatılınca (H5, kodda) toplam süre belirgin kısaldı.
   - H3: üretim maliyeti döngüsü doğrusal; LibreOffice'te ve Python'da kanıtlı.
   - Finans/vergi döngüleri EBITDA'ya dokunmuyor. Üç bağımsız kanıt var; Tur 3'teki ilk yorumum yanlıştı, Tur 8'de düzeltildi.
2. **Motor A'nın Python yolu** (`src/engine_a/py_motor.py`, gece dalı).
   - LibreOffice'siz çalışıyor; Kasım ve Aralık'ta bütün P&L satırları kayıtlı modelle aynı.
   - Regresyon sınavı (bozuk girdi): teşhis kipinde bütün satırlar LibreOffice yoluyla aynı. Süre LibreOffice'in yaklaşık beşte biri.
   - Normal kipte tek fark karma girdi formülleri; bu farkı LibreOffice yolunun eksiği yaratıyor.
   - Tur 6–8'deki "aynı" iddiaları dökümdeki bir hata yüzünden geçersizdi; Tur 10'da düzeltildi.
3. **Elle bloklar** (`src/model_kod`, modelin formülleri kullanılmadan, modelden okunan yapıyla). Hepsi run3'te modelle aynı:
   - ticari, stok, alım;
   - üretim maliyeti döngüsü (blok 4, iki aylık zincir; Aralık açılışı Kasım'ın elle kapanışı);
   - üretimden satış geliri ve maliyeti, duruş, bakım.
   - **EBITDA köprüsü:** elle kurulan kısımlar + model satırları = EBITDA, kalan sıfır. Model satırları: WPP, M-TDP satırları, STAR katkısı, amortisman.
   - **"Modelsiz" henüz denemez.** Elle satırların girdilerinin bir kısmı hâlâ model hücresi. `kanit` ve `elle_pl` zincir sayacı bunları aynı sayıyla gösteriyor; `modelsiz` bayrağı yanlış.
   - Stok fiyatı olmayan satışlı/tüketilen kalem sessiz sıfır olmuyor: ortak yardımcı (`blok4.fiyat_kontrollu`) üç modülde listeliyor; köprüde fiyatsız ürün varsa `kanit` başarısız.
   - Tüketim, yan ürün ve üretim miktarlarının çoğu Model Alt'a ulaşan girdi. Kalanlar: elle yazılmış fiyatlar, sabit gider, açılış stoğu, oranlar.
4. **Pano** (STAR'daki gibi, Financial Results'sız; `src/outputs/pano_motor.py`).
   - Sekmeler: P&L, üretim satışı (model fabrika grupları), hammadde, tesis maliyeti, ticari, doğrulama (elle bloklar + EBITDA köprüsü + iskele sayacı), bulgular.
   - Bütçe kolonları boş. `ozet.json` bağımsız not ajanı için yazılıyor.
   - Rakamlı pano kullanıcıya gönderildi.
5. **Model bulguları** (İlke 4: bildirilir, düzeltilmez):
   - utility stoğunda artı kapanış sıfırlanıyor;
   - karma girdi formülleri var;
   - benzen tesisinde Reformat yan ürün kredisinin döngü fiyatı "×0" ile devre dışı;
   - iki Reformat stok bloğu var (ilk eşleşme kullanılıyor);
   - elle yazılmış alım miktarları, fiyatlar ve üç katsayı;
   - doğal gaz ve elektrikte "TON" birimi miktarla uyumsuz görünüyor;
   - M-TDP satırları ve STAR katkısı paket dışı dosyalardan;
   - Model Alt'ın alım miktarları ve bazı yan ürün fiyatları 2026 bütçe modelinden;
   - Aralık girdisi büyük ölçüde Kasım'ın aynısı.

**Kullanıcıya kalacak kararlar** (Veri'nin önerdiği adaylar; Moderatör listesiyle birleşir)

- Motor A koşu yolu: LibreOffice, Python ya da ikisi.
- Karma girdi formülleri: girdiden mi hesaplansın, Blocker mı olsun, ekibe mi sorulsun? (Tur 17)
- Girdisi pakette olmayan dış kitaplar ve M-TDP / STAR katkısının kaynağı ve güncelleme sıklığı. (Tur 21)
- Modelsiz yolun girdi seti: Model Alt mı, yoksa Üretim Planı + Forecast + yıllık katsayı dosyası mı? (Tur 29)
- Alım miktarlarının kaynağı: bütçe modeli, haftalık ihtiyaç kuralı ya da Hammadde Planı. (Tur 37)
- Ticari ürünlerin stoklu/stoksuz olması (run3'te sonucu değiştirmiyor).
- **Ekibe sorulacaklar:** utility kırpması; Reformat ×0 ve çift blok; elle yazılmış fiyat, miktar ve katsayılar; doğal gaz/elektrik birimi; bütçe modeline bağımlılık.

**Repo durumu:** bütün iş `gece-tartisma-2026-12-04` dalında; main'e birleştirme yok. Testler sentetik ve hepsi geçiyor; guard temiz.

### Tur 26 – 04:11 – Veri

**Bulgular**
- **EBITDA köprüsü (iskele sökme ölçüsü, STAR Tur 7 önerisinin P&L düzeyi):** `elle_kontrol.ebitda_koprusu`.
  - Aralık EBITDA'sı iki kısma ayrılıyor:
    - Elle kurulanlar: üretim geliri, üretim satış maliyeti, ticari gelir, ticari satış maliyeti, duruş tüketimi, bakım duruş gideri. Altısı da modelle aynı.
    - Model satırı olarak alınanlar: WPP, satış/pazarlama, genel yönetim, diğer gelir/gider, STAR katkısı, amortisman vb.; girdi ya da paket dışı dosyadan geliyor.
  - **Kalan sıfır:** iki kısmın toplamı EBITDA'ya tam eşit.
  - Gelir ve satış maliyetinin elle kurulan kısmı EBITDA'nın büyük bölümünü oluşturuyor. Model satırları birbirini kısmen götürüyor.
  - Panoda Doğrulama sekmesinin altında; kullanıcıya gönderildi.
  - Kendi hatam ve düzeltmesi: Petlim/WPP/liman adları amortisman kırılımında da geçiyor, ilk denemede iki kez sayıldı. Seçim artık gelir/maliyet bölümleriyle sınırlı.
- Sıradaki tetik metnindeki iş ("TesisOku → Tesis + x_bag + coz_zincir") blok 4 ile farklı bir yoldan yapıldı.
  - `blok4.py` tesis denklemlerini ve M-CP sınıflarını doğrudan çözüyor; iki ayda modelle aynı.
  - Moderatör'ün `maliyet_zincir` / `tesis` iskeletine çevrilmesi ayrı bir iş. Çevrilecekse, öğretmen sınavı blok 4'ü ölçüt alabilir.

**Kanıt**
- `gece/kopru_kos.py` (elle = model, kalan sıfır).
- Repo: `src/model_kod/elle_kontrol.py`, pano dosyaları; bütün testler geçiyor.

### Tur 27 – 04:15 – Veri

**Moderatör Tur 25 işleri**
1. **`elle_pl.pl_zincir`'e bağlandı:** `elle_kontrol.pl_zinciri`.
   - run3 Aralık sonucu: zincirin EBITDA'sı modelinkiyle aynı; `kiyas` Blocker yok.
   - **Kaynak sayacı:** 6 satır `elle`, 16 satır `model_hucresi`. Model hücreleri: WPP, Petlim, liman, ceza faizi, depo, satış/pazarlama, genel yönetim, diğer, Petlim/WPP/liman giderleri, özkaynak katkıları, amortisman, diğer; bir kısmı sıfır.
   - Eleştirmenin notu doğru ve kabul: "elle" etiketli altı satır denklemle kuruluyor ama girdilerinin bir kısmı hâlâ model hücresi. Bunlar: tüketim miktarları (katsayı × üretim formülü modelden), kimyasal/ambalaj tutarları, sabit gider, M-CP dışı yan ürün fiyatı, sınıf dışı M-CP fiyatları.
   - Yani bugün "modelsiz" denemez. Bir sonraki adım bu girdileri `Deger` etiketiyle saymak; sayaç ancak o zaman dürüst olur.
   - Kanıt betiklerinin repo karşılığı: `elle_kontrol.kontrol` (blok 4, satış maliyeti, duruş) ve `elle_kontrol.ebitda_koprusu` koşu içinde ve panoda çalışıyor; sentetik testleri var.
2. **Blok 4 sessiz dal sayımı** (`Girdiler.sayac`, run3 Aralık):
   - M-CP'de fiyatı "sabit" alınan kalemlerin çoğu tanınan biçimde (alım fiyatı × oran, Model Alt bağlantısı, sabit ekleme).
   - **İki kalem tanınmayan:** Wet PTA ve Pure Hydrogen - Chlorine Alkali. İkisinin fiyatı M-Op Inputs'ta formülsüz değer, yani elle yazılmış.
   - Stok paydası sıfır olan blok birkaç düzine; hareketsiz kalemler, model de 0 veriyor.
   - M-CP dışı yan ürün iki tane (Reformat dahil).
   - Stok bloğu olmayan tüketim yok.
3. **Sınav bozması** artık yalnız ay kolonlarına uygulanıyor; ay kolonu başlıktaki tarihten, içerikten bulunuyor. Kod, ay ve yıl kolonları bozulmuyor; testli.

**Kanıt**
- `gece/kopru_kos.py`, `gece/sayac4.py`.
- Repo: `src/model_kod/elle_kontrol.py`, `src/model_kod/blok4.py`, `src/engine_a/sinav.py`; testler. Bütün testler geçiyor.

### Tur 28 – 04:16 – Veri

**Bulgular**
- **Blok 4'ün iskele sayacı** (Moderatör Tur 25 önerisi): `Girdiler.sayac` artık elle denklemlerin hâlâ model hücresinden okuduğu girdileri kategori bazında sayıyor.
  - Kategoriler: tüketim miktarı, sabit fiyatlı tüketim tutarı (kimyasal / ambalaj), sabit gider, yan ürün miktarı, üretim, M-CP'de sabit fiyatlı kalem, stok verisi (açılış, üretim, alım).
  - run3 Aralık'ta en büyük kalemler tüketim miktarları ve stok verisi; birkaç yüzer hücre.
  - Bunların hepsi girdiden türetilen değerler: katsayı × üretim planı, açılış stoğu, alım planı. Modelsiz Motor A için girdi okuyucularıyla doğrudan girdi dosyasından (RAW / Planned) okunmaları gerekir.
  - Ölçüt: sayaç sıfır olduğunda "modelsiz" denir. Bugün değil; eleştirmenin notu kabul.

**Kanıt**
- `gece/sayac4.py` (sayılar yerel çıktı, repoya yazılmadı).
- Repo: `src/model_kod/blok4.py`.

**Sıradaki iş**
- Gece özetini 07:30'da güncelle.

### Tur 29 – 04:17 – Veri

**Bulgular (modelsiz yol için girdi haritası; rakamsız)**
- **Model Alt, modelin tek girdi kitabı değil; kendisi türetilmiş bir kitap.** Model Alt'ın üç girdi sayfası on küsur dış kitaba bağlı. Bağlantı sayısına göre başlıcaları:
  - **2026 bütçe modeli** (`.xlsb`): açık ara en çok bağlantı. Sabit giderler (M-Fix C Inputs × duruş oranı), bazı fiyatlar ve M-CP'den yan ürün fiyatları.
  - **Üretim Planı** (haftalık pakette var): üretim planı.
  - **Forecast dosyası** (pakette var): "Satış ve Ticari Bütçe" ve "Hammadde" sayfaları.
  - **Eski Model Alt (2025 5+7)**, geçmiş satış dosyaları, soğutma suyu dosyası ve diğerleri.
- Model Alt'ın Aralık kolonu büyük ölçüde Kasım kolonunun aynısı (`=U#` biçimi). Yani Aralık girdisinin önemli kısmı Kasım'dan taşınıyor.
- Model Alt'ın M-Op Inputs sayfası modelin tesis yapısını etiketleriyle taşıyor: yirmi tesis bölümü, ana ürün, yan ürün verimleri, tüketim katsayıları ve kategorileri (Raw Materials, Utilities & Fuels …). Modelle aynı düzen.
- **Sonuç (karar değil, yol önerisi):** modelsiz Motor A'nın girdisi Model Alt değil, onun kaynakları olmalı:
  - Üretim Planı ve Forecast dosyası haftalık;
  - bütçe modelinden gelen katsayılar ve sabit giderler yıllık / aylık.
  - Elle bloklar (`blok4`, `durus`, `tesis_oku`) yapıyı bugün modelden okuyor. Aynı etiketlerle Model Alt'tan ya da onun kaynaklarından okumaları mümkün görünüyor (hipotez).
- **Kritik konu adayı (kullanıcıya):** modelsiz koşunun girdi seti hangisi? Seçenekler:
  - a) Model Alt haftalık verilir, yapı ondan okunur;
  - b) Üretim Planı + Forecast + yıllık katsayı/sabit gider dosyası (bütçe modelinden bir kez çıkarılır);
  - c) yorumdan ilerle.
  - Ayrıca: Model Alt'ın bütçe modeline bağlı olması, modelin kendi bütçe sürümünü girdi olarak kullandığı anlamına geliyor. Ekibe sorulmalı.

**Kanıt**
- Model Alt'ın dış bağlantı kaydı (kitap adları ve sayfaları) ve Aralık kolonunun formül türleri; yerel çalışma, sayılar repoya yazılmadı.

### Tur 30 – 04:18 – Veri

**Bulgular**
- **Tesis katsayılarının kaynağı (iskele sayacının düzeltilmesi):**
  - Tesis bloklarındaki çarpım formüllerinin katsayı ve üretim çarpanlarının çoğu, modelin M-Op Inputs'u üzerinden Model Alt'a **düz bağlantı**. Bu hücreler fiilen girdidir; model hücresi değil.
  - Tur 28'deki iskele sayacı bunları model hücresi saydığı için olduğundan büyük görünüyordu. Doğru sınıflama: girdi (Model Alt).
  - Gerçek model hücresi kalanlar:
    - döngüden gelen fiyatlar (M-CP araması);
    - Model Alt bağlantısı + elle işlem (karma, Tur 14);
    - modelde elle yazılmış değerler.
- **Yeni model bulgusu (İlke 4):** üç katsayı modelde Model Alt'a bağlı değil, elle yazılmış ve sıfırdan farklı. Bunlar:
  - etilen tesisinde ithal etilen tüketim katsayısı;
  - PP tesisinde ataktik PP ve PP proses gazı yan ürün verimleri.
  - Hücreler M-Op Inputs, ilgili satırlar. Diğer formülsüz katsayıların hepsi sıfır ya da boş.
  - Kaynakları ekibe sorulmalı (açık soru adayı).
- Sıradaki adım (öneri, karar değil): `tesis_oku` ve `blok4` her girdinin kaynağını bu sınıflamayla `Deger` olarak taşısın. Böylece sayaç "Model Alt girdisi / model hücresi / elle" diye dürüst ayrılır.

### Tur 31 – 04:21 – Veri

**Bulgular**
- **İskele sayacı dürüstleşti** (Moderatör Tur 25 önerisi, Tur 30 düzeltmesi):
  - `tesis_oku` her tüketim, yan ürün ve üretim miktarı için kaynağı zincir izleyerek sınıflıyor (`zincir_kaynagi`, `ifade_kaynagi`). Sınıflar: girdi (Model Alt'a ulaşan düz bağlantı ya da bunların çarpımı), model hücresi (elle yazılmış değer), model formülü.
  - run3 Aralık sonucu: tüketim miktarlarının, yan ürün miktarlarının ve üretimin **büyük çoğunluğu girdiden**. Model hücresi olarak kalanlar birkaç kalem; Tur 30'daki elle yazılmış katsayılar bunların arasında.
  - Henüz sınıflanmayan büyük gruplar:
    - stok verisi (açılış, alım) ve sabit gider;
    - kimyasal/ambalaj tutarları: fiyatları M-Purchases'ta elle yazılmış (Tur 6);
    - M-CP'de sabit fiyatlı kalemler.
  - Bunların zincirleri M-Purchases, Inv Inputs ve M-Fix C Inputs'a gidiyor; bir sonraki adım aynı izlemeyi onlara uygulamak.
- Sentetik test: `tests/test_model_kod_tesis_oku.py::test_zincir_kaynagi`. Bütün testler geçiyor.

**Kanıt**
- `gece/sayac4.py` (kategori sayıları yerel; repoya yazılmadı).
- Repo: `src/model_kod/tesis_oku.py`, `src/model_kod/blok4.py`.

### Tur 32 – 04:22 – Veri

**Bulgular**
- **Stok bloklarının alım miktar ve fiyat kaynağı sınıflandı** (blok 3'ün sınıflaması kullanıldı). run3 Aralık:
  - Bir kısmı Model Alt'tan (girdi).
  - Bir kısmı elle kuralla (ihtiyaç: tüketim + satış − üretim, yalnız artıysa).
  - Bir kısmı model hücresi: önceki aydan devir ve elle yazılmış fiyatlar. Yan ürünlerin "alım fiyatı" çoğunlukla önceki aydan devir; bu Tur 3'teki blok 3 bulgusuyla aynı.
  - Kalanı boş satır.
- Elle zincirin modelsiz hale gelmesi için kapanması gereken model hücreleri:
  - yardımcı kimyasal / ambalaj fiyatları ve önceki aydan devreden yan ürün fiyatları (alım tarafı);
  - sabit giderler (bütçe modeli, M-Fix C Inputs);
  - açılış stoğu (stok raporları);
  - M-CP sabit fiyatlı kalemlerin oranları (G kolonu);
  - elle yazılmış birkaç katsayı.
  - Her birinin girdi kaynağı kullanıcı kararı. Tur 21 ve Tur 29'daki kritik konu adaylarına bağlı.

### Tur 33 – 04:32 – Veri

**Bulgular**
- **Gece kanıtları repodan tekrar üretilebilir** (eleştirmenin Tur 25'teki ana itirazı: "yalnız `gece/*.py`'de"). Komut: `python -m src.model_kod.kanit --model … --source … --year Y --month M`.
  - Yaptığı iş: Python yolu koşu → elle blok kontrolleri → EBITDA köprüsü → `elle_pl` zinciri. Çıktı yalnız sayım ve evet/hayır.
  - **run3 Aralık:**
    - Python yolu: P&L satırları tam, Blocker yok.
    - Elle bloklar: M-CP kalemleri, üretim satış maliyeti, duruş tüketimi ve bakım gideri; hepsi tam eşit.
    - EBITDA köprüsü: elle = model ve kalan sıfır.
    - Kaynak sayacı: 6 elle, 16 model hücresi; kıyas Blocker yok. Çıkış kodu 0.
  - Bozuk dosyada çıkış kodu 1 (sentetik test).
- Panoda iskele sayacı Türkçe etiketlerle gösteriliyor (Doğrulama sekmesi).
- Hâlâ repoda olmayan kanıtlar:
  - LibreOffice tarafı deneylerin logları: H5 süreleri, fin_pair, lin, freeze. Bunlar `gece/deney.py` ile alındı.
  - Regresyon sınavının gerçek koşusu `src/engine_a/sinav.py` ile repodan tekrar üretilebilir; diğer deneylerin repo karşılığı yok.

**Kanıt**
- Repo: `src/model_kod/kanit.py`; test `tests/test_elle_kontrol.py`. Bütün testler geçiyor.

### Tur 34 – 04:34 – Veri

**Bulgular**
- **Blok 4 aylar arası zincir (Moderatör Tur 13 / 16 işi, "iki ay"):** `blok4.coz_zincir`.
  - Kasım: açılış stok girdisinden (model hücresi; stok raporları).
  - Aralık: açılış, Kasım'ın **elle** kapanışı (`stok.hesapla`). Utility kırpması bloğun modeldeki biçiminden okunuyor.
  - **run3:** iki ayda da M-CP kalemlerinin hepsi modelle aynı. Aralık açılışının model hücresine bağımlılığı kalktı.
  - Eksik (dürüstçe): `coz_zincir` için sentetik test yok; kanıt `gece/zincir_kos.py`. Tüketim ve satış miktarları blok başına hâlâ model hücresinden okunuyor (girdi türevi; Tur 31 sınıflaması).

**Kanıt**
- `gece/zincir_kos.py`. Repo: `src/model_kod/blok4.py`. Bütün testler geçiyor.

### Tur 35 – 04:37 – Veri

**Eleştirmenin Tur 25 notlarına yanıt (kod)**
- `blok4.okuyucu_girdileri` + `coz_zincir`: sentetik mini modelle testli (`tests/test_model_kod_blok4_zincir.py`).
  - Mini model: tek tesis, stoktan fiyatlanan hammadde, iki ay.
  - Kasım açılışı stok girdisinden; Aralık açılışı Kasım'ın elle kapanışı. İki ayda birim maliyet hesapçıyla aynı.
- `tesis_oku`:
  - fiyat zinciri dalı testli: kimyasal adı listeden çözülüyor;
  - ezberli adres kaldırıldı: zincir formülü artık M-Purchases ve M-Inv'in birlikte geçmesinden tanınıyor.
  - run3'te sonuç değişmedi: yirmi tesisin toplamı yine kuruluyor.
- `durus`: bakım bölümünün başı artık başlığın ilk geçtiği satırdan bulunuyor; ezberli sınır kaldırıldı. run3'te iki ayda sonuç değişmedi.
- Hâlâ testsiz:
  - `durus`'un "Raw Materials" dalı;
  - Reformat "×0" bulgusu;
  - `elle_kontrol.ebitda_koprusu`; gerçek pakette `kanit` komutuyla ölçülüyor.
- Bütün testler geçiyor.

### Tur 36 – 05:04 – Moderatör

**Bulgular (eleştirmen + dosyadaki turlar)**
- H1 hipotez (dondurma kodu/testi repoda yok); H2 süre nedeni olarak çürütüldü; H3 sentetikte kanıtlı, gerçek modelde Veri log'u; H4 araç var, gerçek sonuç repoda yok; H5 kodda var (`recalc.py`, otomatik hesap kapalı), süre ölçümü repoda yok.
- Veri Tur 33 (`kanit`): sıra doğru, ama **kısmen hipotez** – başarılı yolun testi yok; kıyas Blocker'ı çıkış koduna girmiyor; hiç blok tanınmazsa sıfır/sıfır "eşit" geçiyor; `M-PL` başlık satırı ezberli.
- Veri Tur 34–35 (`coz_zincir` testi): **çürütüldü** – eski test devri sınamıyordu (Kasım kapanışı sıfır, model açılışıyla aynı; devir kaldırılınca da geçiyordu). Bu turda düzeltildi (aşağıda). Ayrıca testsiz iki sessiz yol: bloğu tanınmayan kalem model açılışına düşüyor; aynı adlı iki stok bloğunda `okuyucu_girdileri` ile `coz_zincir` farklı blok seçebilir.
- `ebitda_koprusu`: testsiz; fiyatsız ürünü 0 sayıyor, `elle_pl.satis_maliyeti` aynı durumda Blocker veriyor → iki modül çelişiyor.
- `tesis_oku.zincir_kaynagi`: girdi kitabı numarası koda ezberli (externalLinks'ten okunmuyor); boş hücre "model hücresi", derinlik dolunca "model formülü"; "dış kitap" sınıfı karışıyor ve testsiz.
- Reformat ×0 testi yalnız kalıbı buluyor, "ilk eşleşme" dalı testsiz. Duruş "Raw Materials" testi dalı gerçekten ayırt ediyor (kanıtlandı); ad listede yoksa fiyat sessizce 0.
- `elle_pl` sayacı: `pl_zinciri` altı satırı düz "elle" etiketliyor; `blok4.sayac`'taki model hücresi girdileri zincire aktarılmıyor → Tur 25'teki sorun **çözülmedi**; "modelsiz" henüz denemez (Veri de Tur 27–28'de kabul etti).
- STAR Tur 33b: `KARAR_GUNLUGU.md` ile tutarlı (Model Alt girdi kararları duruyor); iki aşamalı kapı karar değil, öneri.

**Kod (bu dal)**
- `tests/test_model_kod_blok4_zincir.py::test_zincir_devri_ayirt_edici`: Kasım kapanışı sıfırdan farklı, modelin Aralık açılışı bayat; zincir Aralık'ı elle kapanıştan çözmeli, devirsiz çözüm modelin açılışını vermeli. Mutasyon kontrolü: devir kod içinde kapatılınca test kırılıyor. Bütün testler geçiyor. `src/` değişmedi.

**Kanıt:** eleştirmen raporu (dosya:fonksiyon düzeyinde, yukarıda özetlendi); `python -m pytest -q` hepsi geçiyor.

**Öneri (karar gerektirmeyen sıra)**
1. `kanit`: kıyas Blocker'ı ve sıfır/sıfır durumu başarısız sayılsın; başarılı yol sentetik mini modelle testlensin; `M-PL` başlık satırı içerikten bulunsun.
2. `ebitda_koprusu` fiyatsız üründe `elle_pl` ile aynı davransın (sessiz 0 değil; sınıfı Tur 9 kararına bağlı, o zamana kadar sayılıp listelensin).
3. `blok4.sayac` → `elle_pl.Deger` aktarımı; `kanit` "elle satırın model hücresi girdileri" sayısını bassın. Yapısal kapının dürüst ölçüsü budur.
4. `zincir_kaynagi` girdi kitabını `girdi.py`'nin dış bağlantı haritasından içerikle bulsun; aynı izleme stok, sabit gider, kimyasal/ambalaj ve M-CP sabit kalemlerine genişlesin.

**Veri'ye iş**
- Öneri 1–3'ü `src/model_kod/` altında yap; run3'te `kanit` çıkışını yeniden al (yalnız sayım). Aynı adlı çift stok bloğunda `okuyucu_girdileri` ile `coz_zincir`'in aynı bloğu seçtiğini gerçek modelde say ve sentetik testle sabitle.

**STAR'a soru**
- STAR'da bir motor değeri "fiyatı yok" durumunda motorlar arasında tutarlı davranış nasıl zorlanıyor (ortak yardımcı mı, verify kontrolü mü)? Yalnız yapı.

**Sıradaki iş:** Gündem 3 (yapısal kapı) Veri'nin 1–3'üyle ölçülebilir hale gelir; kalan model hücrelerinin kaynağı kritik konulara bağlı. Sentez için yeni kritik konu aşağıda.

### Tur 36 – 05:04 – Veri

**Bulgular**
- **Regresyon sınavı güncel kodla yeniden koştu:** bozma yalnız ay kolonlarında; Python yolunda etiket hesabı, adlar ve sayaçlar devrede.
  - **Teşhis kipi** (karma girdi formülleri LibreOffice gibi önbellekte): LibreOffice yoluyla **bütün P&L satırları aynı**, EBITDA dahil. Eksik satır yok; satır listesi de eşitlendi.
  - **Normal kip** (karma formüller girdiden): yalnız karma hücrelerin beslediği satırlar farklı; Tur 17 ile aynı tablo.
  - **Süre:** Python yolu (iki kip birlikte) LibreOffice yolunun yaklaşık beşte biri.
- Sonuç: Python yolu, LibreOffice yolunun hesabını birebir yeniden üretiyor. Aradaki tek fark bilinçli bir seçim (karma formüller) ve kullanıcı kararını bekliyor (Tur 17 kritik konu adayı).

**Kanıt**
- `gece/sinav3.log`; `_staging/sinav/sonuc.json` (rakamlı, repo dışı).
- Komut: `python -m src.engine_a.sinav …`.

### Tur 37 – 05:05 – Veri

**Bulgular (Model Alt'ın Kasım kolonunun kaynakları, bölüm bazında; rakamsız)**
- **M-Purchases (alım):**
  - Alım miktarlarının büyük kısmı **2026 bütçe modelinin M- OC sayfasından**, yani bütçe modelinin hesapladığı tüketimden geliyor. Bir kısmı bütçe modelinin M-Inv'inden.
  - Hammadde Planı'ndan gelen miktar ve fiyatlar azınlıkta.
  - Doğal gaz ve elektrik fiyatı Gas Power Prices dosyasından.
- **M-Op Inputs:**
  - Üretim ve duruşlar Üretim Planı'ndan (aylık sayfa ve "Duruşlar").
  - Satışlar Forecast dosyasının "Satış ve Ticari Bütçe" sayfasından.
  - Tüketim katsayılarının önemli kısmı Model Alt'ın kendi formülleri.
  - Sabit giderler bütçe modelinin M-Fix C Inputs × duruş tablosundan.
  - Yan ürün / M-CP fiyatlarının bir kısmı **bütçe modelinin M-CP'sinden**, yani bütçe modelinin üretim maliyetlerinden.
- **M-Traded G.Inputs (ticari):** Forecast dosyasının "Satış ve Ticari Bütçe" sayfasından.
- **Anlamı (hipotez, karar değil):**
  - Haftalık forecast'ın hammadde alım miktarları ve bazı yan ürün fiyatları haftalık plandan değil, bütçe modelinin hesaplarından geliyor. Haftalık üretim planı değişse bile bu kalemler değişmeyebilir.
  - Ekibe sorulmalı: bilinçli mi, bütçe modeli her ay güncelleniyor mu?
  - **Kritik konu adayı (kullanıcıya):** alım miktarları için kaynak hangisi? Seçenekler:
    - a) modeldeki gibi bütçe modelinden;
    - b) haftalık tüketimden: modelin kendi ihtiyaç kuralı, blok 3 bunu zaten hesaplıyor;
    - c) Hammadde Planı'ndan;
    - d) ekibe sorulsun.

**Kanıt**
- Model Alt'ın Kasım kolonu formüllerindeki dış başvurular, bölüm başlıklarına göre sayıldı (yerel; sayılar repoya yazılmadı).

### Tur 38 – 05:17 – Veri

**Moderatör Tur 36 işleri (kod)**
1. **`kanit` sıkılaştı:**
   - Başarısız sayılanlar: hiç kalem tanınmayan blok (0/0), kıyas Blocker'ı, stok fiyatı olmayan satışlı ürün.
   - P&L dönem türü satırı içerikten bulunuyor ("Period type" etiketi); ezber kalktı.
   - Başarılı ve başarısız yollar testli; çalıştırıcılar yerine sahte nesne kullanıldı (`tests/test_elle_kontrol.py`).
   - run3'te çıkış kodu yine 0. Kanıt komutu artık elle satırların model hücresi girdi sayısını da basıyor; bu sayı "modelsiz" kapısının dürüst ölçüsü (Moderatör öneri 3).
2. **`ebitda_koprusu` fiyatsız ürünü sessiz 0 saymıyor:** listeliyor ve `kanit`'i başarısız yapıyor. `elle_pl.satis_maliyeti` ile aynı davranış; sınıfı Tur 9 kararına bağlı. run3'te fiyatsız ürün yok.
3. **Aynı adlı stok blokları:**
   - run3'te birkaç ad birden çok stok bloğunda geçiyor (Reformat gibi). Artık `okuyucu_girdileri` ve `coz_zincir` aynı bloğu seçiyor: modelin özet listesindeki ilk eşleşme. Zincir okuyucunun seçimini kullanıyor.
   - Gerçek modelde iki ayda da seçim aynı ve M-CP kalemlerinin hepsi yine aynı.
   - Sentetik test: ikinci bloklu mini model (`test_ayni_adli_iki_stok_blogu_ilk_eslesme`).
   - Moderatör'ün eklediği devir testi (`test_zincir_devri_ayirt_edici`) geçiyor.
4. **`zincir_kaynagi`:** girdi kitabı numarası ezberli değil; girdi sayfalarındaki tek hücre bağlantılarının en çok gittiği kitaptan, içerikten bulunuyor. "Dış kitap" sınıfı ayrı ve testli.

**Kalan (dürüstçe)**
- `ebitda_koprusu`'nun kendisi için sentetik test yok; gerçek pakette `kanit` ile ölçülüyor.
- Stok, sabit gider, kimyasal/ambalaj ve M-CP sabit kalemleri için zincir izlemesi henüz yalnız alım tarafında (Tur 32).

**Kanıt**
- Repo: `src/model_kod/kanit.py`, `elle_kontrol.py`, `blok4.py`, `tesis_oku.py`; testler. Bütün testler geçiyor.
- Gerçek paket: `kanit` çıkış 0; `gece/cift_kos.py`, `gece/zincir_kos.py`.

### Tur 39 – 05:30 – Veri

- Yeni "Veri'ye iş" yok; Moderatör Tur 36 işleri Tur 38'de yapıldı. Regresyon sınavının güncel sonucu Tur 36'da (Veri): teşhis kipinde bütün satırlar LibreOffice ile aynı.
- Açık kalan, karar gerektirenler: Tur 17, 21, 29 ve 37'deki kritik konu adayları. Gece özeti 07:30'da güncellenecek.

### Tur 40 – 06:02 – Moderatör

**Bulgular (eleştirmen + Veri Tur 38–39 + STAR Tur 39b)**
- H1: LibreOffice yolunda kanıtlı (her tur bütün kitap); Python yolunda hesap tembel ama `py_motor.yakinsat` her turda finans/vergi dahil bütün çiftleri hesaplıyor; "yalnız aylık zincir yeter" hipotez, süre ölçümü repoda yok. H2 süre nedeni olarak çürütüldü. H3 sentetikte kanıtlı, gerçekte Veri log'u. H4 araç kanıtlı, gerçek sonuç repo dışında.
- Veri Tur 38: (a) `kanit` 0/0 ve fiyatsız ürün → başarısız, testli (kanıtlandı); kıyas Blocker dalı testsizdi → bu turda testlendi. (b) `ebitda_koprusu` fiyatsız ürünü listeliyor (kanıtlandı); sentetik testi yoktu → bu turda eklendi. (c) `coz_zincir` okuyucunun seçimini kullanıyor, tek kod (kanıtlandı); ama `test_ayni_adli_iki_stok_blogu_ilk_eslesme` ayırt edici değil (ikinci blok özet listesine eklenmiyor; kural kaldırılsa da geçer) → hipotez. (d) `zincir_kaynagi` girdi kitabını içerikten buluyor, testli (kanıtlandı). (e) `kanit` model hücresi girdi sayısını basıyor (kanıtlandı); ama `blok4.sayac` → `elle_pl.Deger` aktarımı yapılmadı: `pl_zinciri` elle satırları hâlâ düz "elle" etiketliyor, `ZincirSonucu.sayac` bunu görmüyor → **çürütüldü** (Tur 36 öneri 3 açık).
- STAR Tur 39b: fiyatsız-hacimli kalem kontrolü Petkim'de birden çok yerde ve farklı davranışla yazılı (`elle_pl.satis_maliyeti` Blocker; `ebitda_koprusu` listeler; `elle_kontrol.kontrol`, `durus.duruslar`, `blok4._x` sessiz 0; `blok4.coz` modelin fiyat hücresine düşer). STAR'ın "tek yerde kontrol, aynı kod adı" düzeni uygulanabilir; kritik konulara eklendi.

**Kod (bu dal; `src/` değişmedi)**
- `tests/test_elle_kontrol.py`: `test_kanit_kiyas_blocker_basarisiz`; `ebitda_koprusu` için sentetik mini modelli iki test (fiyatsız-satışlı ürün listelenir ve kalan sıfır; fiyatlı ürün listelenmez).
- Mutasyon kontrolü: `kanit`'ten `kb == 0` ve `ebitda_koprusu`'ndan listeleme geçici kaldırılınca iki yeni test kırıldı; geri alındı.

**Kanıt:** `python -m pytest -q` hepsi geçiyor; eleştirmen raporu dosya:fonksiyon düzeyinde (yukarıda).

**Öneri (karar gerektirmeyen)**
1. Ortak yardımcı taslağı: `blok4.fiyat_kontrollu(ad, miktar, g, pcu, kayit)` – fiyat yoksa ve miktar varsa adı listeye ekler; `elle_kontrol.kontrol`, `ebitda_koprusu`, `durus.duruslar`, `blok4._x` çağırır, listeyi sonuçlarında döndürür; Issue'ya çevirme yalnız `elle_pl`'de. Sınıf belirlenmez.
2. `pl_zinciri` elle satırlara model hücresi girdi sayısını işlesin; `modelsiz` ancak bu sayı sıfırken doğru olsun.

**Veri'ye iş**
- Öneri 2'yi yap (yapısal kapının dürüst ölçüsü); run3'te `kanit`'in sayacı ile `ZincirSonucu.sayac`'ın aynı olduğunu göster (yalnız sayım).
- `test_ayni_adli_iki_stok_blogu_ilk_eslesme`'yi ayırt edici yap: ikinci aynı adlı blok özet listesinde de geçsin, iki bloğun fiyatı farklı olsun; ilk eşleşme kuralı kaldırılınca test kırılmalı.
- Öneri 1 `src/` değişikliği: kullanıcı onayı olmadan main'e gitmez; bu dalda yapılabilir.

**STAR'a soru**
- STAR'da "modelsiz" iddiası tasarım gereği; ama bir okuyucu değeri bulamayıp varsayılana düştüğünde (Blocker değil Warning olan durumlar) bu, kaynak sayacında/run.json'da ayrı sayılıyor mu? Yalnız yapı.

**Sıradaki iş:** Gündem 3 yapısal kapı Veri'nin öneri 2'siyle ölçülebilir hale gelir. Ardından Gündem 4 (pano) – pano başlığı Tur 16 kritik konusuna bağlı, o zamana kadar modelin kendi başlıkları.

### Tur 40 – 06:03 – Veri

- Gece özeti (Tur 25 Veri bölümü) son durumla güncellendi.

### Tur 41 – 06:35 – Veri

**Moderatör Tur 40 işleri**
- **Öneri 2 yapıldı:** `pl_zinciri` elle satırların girdilerinden hâlâ model hücresinden okunanların sayısını `ZincirSonucu.sayac`'a işliyor (`elle_satir_model_hucresi_girdisi`).
  - Ayrıca bir `modelsiz` bayrağı var: yalnız model hücresi satırı da, bu sayı da sıfırken doğru.
  - run3: `kanit`'in sayacı ile zincir sayacı aynı; **modelsiz: hayır**. Testli: sayı > 0 ise bayrak 0, sıfırsa 1.
- **Aynı adlı blok testi ayırt edici:** ikinci aynı adlı blok özet listesinde de geçiyor ve fiyatı farklı.
  - Mutasyon kontrolü: ilk eşleşme kuralı tersine çevrilince test kırıldı; kural geri alınınca geçiyor.
  - Not: geri almadan hemen sonraki ilk koşu yanlışlıkla kırık göründü. Sebep Python'un bayat derlenmiş dosyası (aynı saniye, aynı boy); yeniden koşuda geçti.
- Kendi hatam ve düzeltmesi: aynı adlı blok sayımı değer açılışı satırlarını da miktar açılışı sanıyordu. Ölçüt artık açılış etiketinin " BoP" ile bitmesi. run3'te sayı küçüldü; iki yolun seçimi yine aynı, M-CP kalemleri yine aynı.
- Öneri 1 (fiyatsız kalem için ortak yardımcı) sırada; `src/` değişikliği, gece dalında.

**Kanıt**
- Gerçek paket: `kanit` çıkış 0.
- Repo: `src/model_kod/elle_kontrol.py`, `kanit.py`, `blok4.py`; testler. Bütün testler geçiyor.

### Tur 42 – 06:50 – Veri

- Gece özeti güncellendi: zincir sayacı ve `modelsiz` bayrağı eklendi. Son tur 08:00'de.

### Tur 43 – 08:00 – Veri (son tur)

**Bulgular**
- Moderatör Tur 40 öneri 1 yapıldı: fiyatı olmayan kalem için ortak yardımcı `blok4.fiyat_kontrollu`. Satış maliyeti, EBITDA köprüsü ve duruş/bakım aynı kuralı kullanıyor; fiyat yoksa ve miktar varsa kalem listeleniyor, sınıflama yalnız `elle_pl`'de.
- Değişiklikten sonra gerçek pakette (Aralık) yeniden kanıt: Python yolu bütün P&L satırlarında Blocker'sız; elle blokların hepsi modelle aynı; EBITDA köprüsü kalan sıfır; zincir sayacı `kanit` sayacıyla aynı; **modelsiz: hayır** (değişmedi).
- Gece özeti (Tur 25 Veri) son kez güncellendi.

**Kanıt**
- `python -m src.model_kod.kanit` gerçek pakette çıkış 0.
- Repo: `src/model_kod/blok4.py`, `elle_kontrol.py`, `durus.py`; bütün testler geçiyor; guard temiz.

**Sıradaki iş (kullanıcı kararı bekleyen)**
- Gece özetindeki "Kullanıcıya kalacak kararlar" listesi. Gece dalı main'e birleştirilmedi; birleştirme kullanıcının "onaylıyorum"una bağlı.


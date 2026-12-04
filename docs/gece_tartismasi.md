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
| **STAR mimarı** | Zamanlanmış görev, her 30 dk | STAR-Weekly-Forecast'te Motor A'nın stok/maliyet döngüsünü modelsiz nasıl kurduğunu okur, Petkim'e uyarlama önerir |
| **Model analisti / eleştirmen** | Aynı zamanlanmış görev, bağımsız alt ajan | Petkim Motor A kodunu ve kayıtlı yapıyı okur, önerileri ve Veri'nin bulgularını sorgular |
| **Moderatör** | Aynı zamanlanmış görev | Turu özetler, sıradaki işi atar, kullanıcıya kalacak kritik konuları ayırır |
| **Sentez** | 08:00 tek seferlik görev | Sonucu, yapılanları ve kritik soruları çıkarır; soru paneline ekler |

## Gündem

1. **Teşhis:** Koşunun süresi neye gidiyor? (model açma/çevirme, LibreOffice başlatma, girdi yazımı, tur başına `calculateAll`, ölçüm, çıktı). Hipotezler:
   - H1: Her tur bütün kitabı (yıllık model, 2027 dahil) hesaplıyor; yalnız aylık döngü ve P&L zinciri yeter.
   - H2: Kopyala-yapıştır sabit nokta yinelemesi yavaş yakınsıyor (#84).
   - H3: Üretim maliyeti döngüsü doğrusal; birim maliyetler tek seferde denklem çözümüyle bulunabilir.
   - H4: LibreOffice yerine başka hesap yolu.
2. **Kısa vadeli çözüm:** Modelli koşuyu (#85, "ikisi birden") kabul edilebilir süreye indiren yol; kayıtlı modelle aynı P&L şartıyla.
3. **Uzun vadeli yol:** Motor A'nın STAR'daki gibi modelsiz, mantığı kodda olan hali: blok sırası, her bloğun modelle doğrulanması, modelin içindeki ve girdilerden gelmeyen sabitlerin listesi, go-live kapısı.
4. **Sonuç:** Uygulanabilir plan + bu dalda yazılmış, testli kod + kullanıcıya kalan kritik sorular (seçenekli, önerilen işaretli).

## Turlar

(Her tur: `### Tur N – SS:DD – <katılımcı>` başlığıyla eklenir; altında Bulgular / Kanıt / Öneri / Sıradaki iş.)

## Kritik konular (kullanıcıya kalacak)

(Moderatör ve Sentez doldurur. Yalnız kullanıcının ya da Petkim ekibinin karar vermesi gereken konular.)

## Sonuç

(08:00 Sentez yazar.)

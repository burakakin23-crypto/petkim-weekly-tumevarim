# Faz 2 planı

Durum: Plan 30.11.2026'da eski `Petkim-Weekly` reposunda onaylanmıştı; 04.12.2026'da kullanıcı kararıyla bu repoya alındı ve sırasıyla kurulmaya başlandı (`KARAR_GUNLUGU.md` "STAR mimarisinin uyarlanması"). Rakam ve kişi adı içermez.

Kaynak: 30.11.2026 tarifi ("girdileri tanıyan ajanlar; girdiler iletilince bir bağımsız motor ve bir model aynası motoru; result'a verilen düzeltmeler bridge gibi ayrıca görünsün") ve eski repodaki Faz 1 keşfi.

**Kodlar hakkında:** Bu belgedeki K-, M-, A- ve E- kodları eski repodaki kayıtların kimlikleridir; o kayıtlar bu repoya alınmadı. Bu repoda karar `KARAR_GUNLUGU.md`'ye, açık soru `ACIK_SORULAR.md`'ye yazılır. Bir adım eski bir M- ya da A- koduna bağlıysa, o konu adım başlamadan önce kullanıcıya yeniden sorulur; eski cevap kabul sayılmaz.

## Hedef

Kullanıcı bir periyodun dosyalarını sohbete ekler. Sistem dosyaları tanır, denetler, iki motoru çalıştırır ve model EBITDA'sından result EBITDA'sına giden köprüyü basamak basamak gösterir. Açıklanamayan fark hedefi sıfırdır (K-020).

## Çalışma ilkesi: ajan yorumlar, kod hesaplar

| Kim | Ne yapar | Ne yapmaz |
|---|---|---|
| Ajan (Claude) | Dosyayı tanır, tutarsızlığı fark eder, soru sorar, farkı sınıflandırır, bulguyu Blocker / Warning / Info olarak raporlar | Rakam tahmin etmez; kodun vermediği bir sonucu yazmaz |
| Kod (bu repo) | Tanıma kurallarını uygular, motorları çalıştırır, köprüyü hesaplar; aynı girdiyle her seferinde aynı sonucu verir | Belirsiz durumda kendi başına karar vermez; durur ve ajana bildirir |

Her ajanın bir yönergesi (`docs/runbooks/`) ve arkasında testli kodu olur.

## Dört parça

| Parça | Girdi | Yaptığı | Çıktı |
|---|---|---|---|
| 1. Intake ajanı | Kullanıcının eklediği dosyalar | Dosyayı içeriğinden tanır (sayfa adları, etiketler), rolünü ve periyodunu belirler; paketi denetler | Rakamsız intake raporu; eksik ya da şüpheli durumda soru |
| 2. Model aynası (Motor A) | Modelin okuduğu girdiler | Ekibin modelini aynı girdilerle yeniden üretir | Modelle satır satır karşılaştırma; fark F3 adayıdır |
| 3. Bağımsız motor (Motor B) | Karar bekliyor (aşağıda) | Ekibin modeline bakmadan kendi P&L'ini kurar | Motor A ile karşılaştırma; fark F1 ya da F2 adayıdır |
| 4. Bridge | Model, Motor A, düzeltme kaynakları, result | Model EBITDA'sından result EBITDA'sına basamakları hesaplar | Rakamlı köprü `_runs/` altında; rakamsız özet sohbette ve `KARAR_GUNLUGU.md`'de |

### Intake kontrolleri

| Kontrol | Tutmazsa |
|---|---|
| Beklenen her rol için dosya geldi mi | Blocker |
| Dosya adındaki periyot, modelin Actual/Forecast işaretleriyle ve periyot adlarıyla (E14) uyumlu mu | Blocker |
| Bağlantı önbellekleri eldeki hedef dosyalarla tutuyor mu | Warning; modele giden zincirdeyse Blocker |
| Bağlantılar tek periyot klasörünü mü gösteriyor | Warning |
| Modelin kontrol sayfası temiz mi | Karar bekliyor (M-010) |
| Forecast sütunlarında hata hücresi var mı | Blocker |
| Model Alt Çalışması'na bağlı olmayan bir üründen hacim geldi mi | Kullanıcı uyarılır; yapı o zaman söylenir (E3) |
| Hiçbir dosyanın okumadığı dosya var mı | Info |

### Bridge'in basamakları

| Sıra | Basamak | Kaynak |
|---|---|---|
| 1 | Model EBITDA'sı | Ekibin modeli |
| 2 | Motor A farkı | Motor A eksi model; sıfır beklenir |
| 3 | Hesaplanan düzeltmeler, kalem kalem | Düzeltme kaynak dosyaları; her kalem kendi adı, kaynağı ve sahibiyle |
| 4 | Yönetim düzeltmeleri, kalem kalem | Elle girilen tutarlar; her kalem adıyla ve sahibiyle |
| 5 | Result EBITDA'sı | Ekibin result dosyası |
| 6 | Açıklanamayan kalan | Beşinci basamak eksi ilk dört basamağın toplamı; hedef sıfır |

Düzeltme kalemlerinin ilk listesi eski repodaki Faz 1 keşif raporu bölüm 6'dadır. Köprü ay bazında kurulur.

## Önerilen sıra

Her adım ayrı bir PR olarak gelir.

| Adım | İş | Bağımlı olduğu |
|---|---|---|
| 2.1 | Intake: tanıma kuralları, periyot okuma, intake kontrolleri | – (kuruldu 06.12.2026: periyot önerisi, n+m, koşu ayı, hata hücresi, onay; kalan: bağlantı önbelleği ve tek klasör kontrolü, okunmayan dosya) |
| 2.2 | Motor A: fabrika maliyet blokları, birim maliyet yakınsaması, stok, ticari mallar, EBITDA'ya kadar gelir tablosu; yalnız forecast ayları | M-010, M-013 |
| 2.3 | Bridge: düzeltme kataloğu ve köprü çıktısı | M-003, M-004, M-007 |
| 2.4 | Motor B | Aşağıdaki karar; M-019, M-024 |
| 2.5 | Hakem: farkların F1 / F2 / F3 olarak sınıflanması | A-005 |

Bilanço, nakit akışı, vergi ve modelin yıllık sayfaları ilk kapsamın dışındadır.

## Karar bekleyenler

| Konu | Seçenekler | Durum |
|---|---|---|
| Motor B nereden başlar | (a) Ham girdilerden: satış, üretim, hammadde, fiyatlar. (b) Model Alt Çalışması'nın hazırladığı girdilerden | Karar: (a) (K-028). Normların kaynağı açık (A-010) |
| Hedef EBITDA satırı | STAR özkaynak payı dahil ya da hariç | Açık (M-007, A-009) |
| Model kontrolü hata verirken Motor A çalışsın mı | Çalışsın ve uyarsın, ya da dursun | Karar: çalışır, Blocker olarak raporlar (K-030) |
| Model Alt Çalışması yeniden kurulacak mı | Hazır girdi olarak alınır, ya da yeniden kurulur | Karar: ilk aşamada hazır girdi (K-029) |
| Rakamlı koşu kayıtlarının kalıcı yeri | Kullanıcıya dosya teslimi, Project dosya alanı ya da başka | Açık (A-002) |

## Başlamak için gerekenler

- Düzeltme kaynak dosyalarının pakete girmesi (M-003); gelmezse bridge yalnız result'taki değerleri gösterebilir, yeniden hesaplayamaz.
- Model kontrol hatalarının cevabı (M-010) ve makronun çalışma kuralı (M-013).

# Petkim Weekly Forecast — Tümevarım

> **Durum: İLK TASLAK (24.11.2026).** "Taslak – kullanıcıya sorulacak" işaretli bölümler henüz karara bağlanmadı; cevap gelene kadar boş kalır.

Petkim haftalık forecast'ının tek projesi ("Tek proje, iki şerit"): forecast'a giren input dosyaları tek tek tanıtılır; her birinin yapısı, hangi alanın neye yaradığı ve forecast'a nasıl bağlandığı kayda geçirilir. Bu dosya projenin giriş noktası: her oturum önce bunu, sonra `KARAR_GUNLUGU.md`'yi okur.

## Anayasa (kullanıcı, 26.11.2026)

Kullanıcının "anayasa olarak al" dediği kurallar. Diğer bütün kuralların üstündedir; yalnız kullanıcı değiştirir.

1. **Claude kendisi karar vermez.** Rakamlar ya da konular hakkında Claude kendisi karar vermez; dosyadan okuduğu yorumu kural gibi kayda yazmaz.
2. **Sorun varsa tekrar sorar.** Cevap belirsizse ya da yeni bir sorun çıkarsa Claude yeniden sorar; cevapsız soru açık soru olarak kalır, varsayımla kapatılmaz.
3. **Çıktıyı Claude üretir.** Girdiler verilir; Claude bunlardan modeli, ara çıktıları ve sunumu üretir. Sunum besleme Excel'i gönderilmez.
4. **Nihai hedef Petkim yönetim sunumudur.** Yönetimin bildiği ve anladığı format budur; bu kolda yapılacak dashboard da bu verileri göstermelidir.

## İlkeler

1. **Varsayımla devam edilmez.** Kullanıcının cevaplamadığı hiçbir konu kabul sayılmaz. Claude önerisini söyleyebilir; karar kullanıcınındır. Claude rakamlar ya da konular hakkında kendisi karar vermez; dosyadan okuduğunu kural gibi kayda yazmaz, sorar (26.11.2026). Cevapsız kalan soru açık soru olarak kalır.
2. **Emin olunmayan konu açık soru olur.** Petkim ekibinin bilmesi gereken konu "Petkim ekibine sorulacak" diye işaretlenir ve `ACIK_SORULAR.md`'ye eklenir. Bu sorular kullanıcı ve Petkim ekibiyle birlikte cevaplanır.
3. **Soru-cevap düzeni.** Her seferinde en fazla 3–4 soru sorulur; mümkünse seçenekli.
4. **Model doğru cevap sayılmaz; hata düzeltilmez, bildirilir.** Modelde hata ya da mantıksızlık görülürse Claude kendisi düzeltmez, ekibi uyarır. Elle girilmiş değer görülürse kaynağı sorulur; elle düzeltme uydurulmaz. Ekibin teyit ettiği hata dahil, her hatada ne yapılacağı önce sorulur (30.11.2026).
5. **Rakam yazılmaz.** `inputs/` dosyalarına, skill'lere ve listelere gerçek rakam ya da şirket verisi yazılmaz; yalnız yapı ve anlam.
6. **Kişi adı yazılmaz.** Repoda yalnız ekip adı tutulur (ticaret, planlama, bütçe, enerji / strateji).
7. **Taşıma sınırı (04.12.2026).** STAR-Weekly-Forecast'ten mimari, kod iskeleti (intake, Motor A, Motor B, bridge, hakem), pano ve runbook yapısı Petkim'e uyarlanarak alınır (`docs/mimari.md`). STAR'ın eşikleri, hesap eşlemeleri ve sayısal kuralları taşınmaz; Petkim'inkiler Petkim dosyalarından çıkarılır, belirsiz olan kullanıcıya sorulur. Başka projeden taşıma yoktur.

## Bilgi nerede durur

| Bilgi | Yeri |
|---|---|
| Kalıcı kurallar: klasör yapısı, isimlendirme, birimler, dönem tanımları, input tanıtım şablonu | `CLAUDE.md` (bu dosya) |
| Alınan kararlar (tarih + kısa gerekçe) | `KARAR_GUNLUGU.md` |
| Açık sorular (Petkim ekibine sorulacaklar dahil) | `ACIK_SORULAR.md` |
| Input tanımları | `inputs/<dosya_adı>.md` (input başına tek dosya) |
| Girdi kontrol listesi (hangi input var, durumu) | `GIRDI_LISTESI.md` |
| İş sıraları (skill) ve ajanlar | `.claude/skills/`, `.claude/agents/` (katalog: `skills/README.md`) |
| Petkim ekibiyle yapılan toplantıların notu | `toplanti/<YYYY-AA-GG>_<konu>.md` (şablon: `toplanti/README.md`) |
| Mimari (parçalar, STAR'dan alınan ve alınmayan) | `docs/mimari.md` |
| Kurulum planı ve sırası | `docs/faz2_plan.md` |
| Koşu yönergeleri | `docs/runbooks/` (şablon: `SABLON.md`) |
| Kod, testler, ayar dosyaları (kural şeridi) | `src/`, `tests/`, `config/`, `requirements.txt` |
| Rakam kontrolü (guard) ve izin listesi | `tools/guard.py`; `tools/guard_allow.txt` (gerekirse açılır) |
| Gerçek girdi, onaylı girdi ve rakamlı koşu çıktısı | `_inputs/`, `_staging/`, `_runs/` (repo dışı, `.gitignore`) |
| Tanıtılan dosyanın kendisi ve şirket verisi | Sohbete eklenir; repoya girmez (`.gitignore`) |

## Klasör yapısı

```
CLAUDE.md
KARAR_GUNLUGU.md
ACIK_SORULAR.md
GIRDI_LISTESI.md
inputs/
skills/
  README.md
toplanti/
  README.md
docs/
  mimari.md
  faz2_plan.md
  runbooks/
src/
  intake.py  readers/  engine_a/  engine_b/  bridge.py  referee/  outputs/  run.py
tests/
config/
tools/
  guard.py
.claude/
  skills/  agents/
requirements.txt
```

## Tek proje, iki şerit (04.12.2026)

Petkim haftalık forecast'ı tek projede ve tek repoda (bu repo) yürür; ayrı bir tümden gelim kolu ve ikinci bir repo yoktur. Repo adı değişmez. İki iş türü şeritle ayrılır:

| | Bilgi şeridi (öğrenme) | Kural şeridi (sistem) |
|---|---|---|
| İş | Input tanıtımı, yöntem, Petkim ekibine sorular, toplantı notları | Kod, testler, ayar dosyaları, üretilen çıktılar (model, ara çıktı, sunum), ajanlar |
| Yeri | `inputs/`, `GIRDI_LISTESI.md`, `ACIK_SORULAR.md`, `toplanti/` | `src/`, `tests/`, `config/`, `docs/` |
| Değişiklik yolu | Doğrudan `main` ("Çalışma düzeni") | Ayrı dal → testler → kullanıcı onayı → `main` |
| Durum | Yürüyor | Başladı (04.12.2026); sıra `docs/faz2_plan.md` |

- **Tek kayıt.** Kararlar yalnız `KARAR_GUNLUGU.md`'de, açık sorular yalnız `ACIK_SORULAR.md`'de, kalıcı kurallar yalnız bu dosyada durur. İkinci bir karar defteri, soru listesi ya da yol haritası açılmaz; cevaplanmış soru yeniden sorulmaz.
- **Bilgi kurala şöyle dönüşür:** input tanıtımı ya da ekip cevabı → gerekiyorsa kullanıcıya soru → karar (`KARAR_GUNLUGU.md`) → ayrı dal, test ve kullanıcı onayıyla kod. Bilgi şeridindeki bir not tek başına hiçbir rakamı değiştirmez.
- **Onay yolu.** Soru paneli yalnız cevap toplar; cevap, kullanıcı onu bu projenin sohbetinde onayladığında geçerlidir. GitHub yorumu ya da panel kaydı tek başına onay sayılmaz. Değişiklik isteğini kullanıcı sohbette açık "onaylıyorum" ifadesiyle onaylar; Claude birleştirir, onay gelmeden birleştirmez (04.12.2026).
- **Kural şeridinin başlangıcı (04.12.2026).** Kural şeridi kullanıcı kararıyla başladı; ilk iş `docs/faz2_plan.md` sırasıdır ve her adım ayrı değişiklik isteğiyle gelir. Rakam kontrolü `tools/guard.py`'dir. Testler kendi verisini çalışma anında üretir; repoya Excel dosyası girmez. Ajanlar ve iş sırası skill'leri `.claude/` altındadır (katalog: `skills/README.md`). Mimari: `docs/mimari.md`; taşıma sınırı: İlke 7.

## İsimlendirme

- `inputs/` altındaki tanım dosyasının adı **dönemsiz sabit addır**: dosya adındaki dönem, tarih ve sürüm kısmı atılır, boşluk ve Türkçe karakter sadeleştirilir (ör. `Hammadde Planı 10 2 11.2026_RAW DATA.xlsx` → `inputs/Hammadde_Plani_RAW.md`). Her hafta aynı tanım dosyası güncellenir.
- RAW DATA ve Planned çiftleri iki ayrı tanım dosyasıdır (`<ad>_RAW.md`, `<ad>_Planned.md`); RAW → Planned dönüşümü Planned tarafında yazılır.
- Dosyanın gerçek ad kalıbı (dönemin nasıl yazıldığı dahil) tanım dosyasının içinde yazılır.

## Birimler

- Miktar **ton**, fiyat **USD/ton**, Financial Results tutarı **USD mn**.
- Bu kuraldan sapan birim (ör. KG etiketi) ilgili input'un tanım dosyasında yazılır ve teyit edilene kadar açık sorudur.

## Dönem tanımları

- **Kapsam yalnız verilen forecast ayıdır.** Forecast ayı dışındaki aylarla ilgilenilmez; tek istisna stoktur.
- Yılın kalan aylarını içeren aylık n+m verisinden (ör. 10+2) yalnız ilgili ay kullanılır.
- **"Planned" periyoda verilen addır**, dosya türü değildir. Dosya ve klasör adına anlam yüklenmez; dönem dosyanın içeriğinden okunur.
- **Bir ay içindeki periyot sırası:** 1) 0+30/31, 2) Planned, 3) sonraki haftalar "bir önceki cuma + ayı tamamlayan gün sayısı" (ör. Aralık 2026: 0+31, Planned, 11+20, 18+13). Planned, ayın ilk cumasına denk gelen haftanın yerine geçer. Ayın son cumasına denk gelen periyot çalışılmaz; onun yerine gelecek ayın 0+30/31'i çalışılır, çünkü her haftalık forecast sonraki haftanın salı günü sunulur.
- a+p adlı periyotta girdiler ayın tamamını içerir (ilk günler gerçekleşen, kalan günler forecast); bu ayrım hesabı değiştirmez.
- **Versiyon:** çıktı yalnız son versiyondan üretilir. v2, CFO yorumlarından sonra yapılan güncellemedir; her hafta oluşmaz. Güncel girdi gelmediğinde önceki versiyonla devam etmek yalnız Gas Power Prices için serbesttir; diğer girdilerde sorulur.
- **Stok:** her çalışma stokludur. Önceki ayın kapanış stoğu yetiştiyse forecast çalışılan aydan başlar; yetişmediyse bir önceki aydan başlatılır ve aradaki ayın kapanış stoğu forecast verisiyle tahmin edilir. Ticari ürünler stoksuzdur: alış miktarı = satış miktarı. Haftalıkta stok, aylık çalışmadaki stoktan devam eder.
- Haftalık çalışmada yalnız P&L forecast'i çıkarılır.
- **Yıl toplamı** aylık forecast verisinden alınır; yalnız çalışılan ay haftalıkla güncellenir.

## Petkim yapısı

- **Üretimden satış ürünleri** (Financial Results'taki adlarıyla): Etilen, Aromatik Yağ, Py-Gas, PS Propilen (PSP), KS Propilen (KSP), C4, Benzen, C5 Karışımı, Toluen, Ortoksilen, Ağır Arom, Paraksilen, Naphtha-Aromatic, ACN, Reformate, MEG, AYPE, AYPE-T, YYPE, PP, PTA, PA, Kostik, PVC.
- **Grup adları:** LDPE = AYPE, LDPE-T = AYPE-T, HDPE = YYPE. G1-21 AYPE'ye; I457 UV ve S 00356 YY, YYPE üretim satışına aittir. Bir ürünün üretimden satış kolonu üretim grubuna, ticari satış kolonu ticariye gider.
- **Reformat ihracatı** Toluen'e eklenmez; ayrı satırda izlenir (yeni satır test edilir, sorun çıkarsa sorulur).
- **Ticari ürünler** sabit liste değildir; Forecast verisinin ticari ürün bölümünde ne varsa odur; ticari blokların ve sunumdaki ticari ürün listesinin adları RAW'daki adlardır. Her RAW ürünü kendi adıyla tek blokta yer alır.
- **RAW belirleyicidir:** RAW'daki bütün ürünlerin sonuca akması beklenir. Yeni ürün doğru stok ve maliyet yapısına bağlanır; hangi yapıya bağlanacağı sorulur, tahmin edilmez. Modele bağlı olmayan bir üründen hacim gelirse Claude uyarır, yapıyı ekip söyler.
- **Forecast ufku:** "Dönem tanımları"na bakınız.
- **Input listesi:** `GIRDI_LISTESI.md`.

## Input tanıtım şablonu

Her input için `inputs/<dosya_adı>.md` açılır. Başlıklar:

- **Kaynak**
- **Sahibi**
- **Güncellenme sıklığı**
- **Dönem ve versiyon:** veri dönemi; gerçekleşen ve forecast dönemi; versiyon; önceki versiyonla devam edilebilir mi
- **Sayfa / kolon yapısı**
- **Birimler**
- **Forecast'teki kullanımı**
- **Açık sorular** (ayrıca `ACIK_SORULAR.md`'de listelenir)

**Önce göster, sonra yaz:** Tanım dosyasına yazılacak içerik önce sohbette gösterilir; kullanıcı onayından sonra repoya girer. Teyitsiz her şey "Açık sorular"da durur.

## Oturum rutini

**Başlangıç**
1. Repoyu oturuma ekle ve klonla (klonluysa `git pull --rebase`).
2. `CLAUDE.md`, ardından `KARAR_GUNLUGU.md` oku.
3. Paketleri ve kancaları kur: `pip install -r requirements.txt`, sonra `python3 tools/guard.py install`. Kancalar klonla gelmez; her yeni klonda kurulur.
4. Gerçek dosya geldiyse `_inputs/` altına koy ve `python3 tools/guard.py index` çalıştır. Okunamayan içerik çıkarsa kullanıcıya bildir.

**Bitiş**
1. Oturumda alınan kararları tarih ve kısa gerekçeyle `KARAR_GUNLUGU.md`'ye yaz.
2. Değişiklikleri commit'le ve push'la.
3. Neyin değiştiğini kullanıcıya iki üç cümleyle özetle.

## Çalışma düzeni

- **Git:** Tek dal, `main`. Değişiklik doğrudan `main`'e gider; açık dal bırakılmaz. Tek istisna kural şerididir ("Tek proje, iki şerit"): kod, test ve ayar dosyası değişikliği ayrı dalda hazırlanır, kullanıcı onayıyla `main`'e girer ve dal silinir.
- **Eşzamanlı çalışma:** Aynı anda iki oturum çalışabilir.
  - Her yazmadan hemen önce `git pull --rebase`.
  - Değişiklik küçük commit'lerle hemen push edilir.
  - Dosya baştan yazılmaz; yalnız ilgili satır eklenir ya da değiştirilir (özellikle `KARAR_GUNLUGU.md`).
  - Push reddedilirse yeniden `git pull --rebase`.
  - Çakışmada diğer kişinin satırı silinmez; iki satır birleştirilir. Anlamca çelişiyorsa kullanıcıya sorulur.
- **Guard:** `tools/guard.py` her commit'i ve commit mesajını tarar; gerçek dosyayı ve gerçek rakamı (yuvarlanmışı ve ölçeklenmişi dahil) engeller. `--no-verify` kullanılmaz. Guard bir rakamı engellerse rakam çıkarılır; rakam gerçek veriden gelmiyorsa ve çakışma tesadüfse `tools/guard_allow.txt`'ye gerekçesiyle eklenir ve değişiklik isteğinde görünür.
- **Devir paketi:** Eski hesaptaki Petkim çalışması (20.11.2026 devir paketi) yalnız arka plan bilgisidir; ondan bir şey ancak kullanıcı teyidiyle kayda girer (`KARAR_GUNLUGU` "Devir paketi").

## Dil

Türkçe.

# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

**Yukarıdaki blok hakkında not** ("# CLAUDE.md – Behavioral guidelines" başlığından itibaren; kaynak: `forrestchang/andrej-karpathy-skills`, eklenme 21.12.2026): yalnız genel kodlama rehberidir. Bu dosyanın önceki bölümleriyle çeliştiği yerde **projenin kendi kuralları geçerlidir**. Bilinen çelişkiler:

- "State your assumptions explicitly" → varsayımı yazmak yetmez; sorulur (Anayasa 1–2, İlke 1).
- "No error handling for impossible scenarios" → intake, hakem ve guard kontrolleri kaldırılmaz; görülen hata bildirilir (İlke 4).
- "For trivial tasks, use judgment" → kod değişikliği her zaman ayrı dal → testler → kullanıcı onayı yolundan geçer ("Tek proje, iki şerit").
- "Loop until verified / loop independently" → kullanıcının "onaylıyorum" ifadesinin yerine geçmez ("Onay yolu").

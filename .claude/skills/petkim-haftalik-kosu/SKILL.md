---
name: petkim-haftalik-kosu
description: Petkim haftalık forecast koşusunun iş sırası – girdileri al, intake (içerikten rol, paket kontrolleri, onay tablosu), koşu, hakem, bağımsız not, teslim. Kullanıcı Petkim girdilerini ekleyip "koş" dediğinde kullan. İSKELET – koşu adımlarının çoğu henüz kurulmadı.
---
# Petkim haftalık koşu

## Kip (TASLAK – gece otomasyonu 07.12.2026, K-G14 / K-G20; kullanıcı teyidi bekliyor)
- **Kipi dosyaların varlığı belirler**, skill seçmez; onay tablosunda gösterilir, kullanıcı onaylar:
  - **geçiş:** haftalık model gelmiş → modelli koşu + kendi kod blokları + çapraz kontrol; regresyon kayıtları biriktirilir (K-G16, saklama
    yeri kullanıcıdan).
  - **modelsiz:** haftalık model yok → referans dosyaları (haftalık model, Financial Results) motor klasöründe fiziksel olarak bulunmaz;
    LibreOffice yolu çalıştırılmaz; aylık n+m modeli izinli değer kaynağı rolüdür.
- Modelsiz kipte bugün üretilemeyen her adım (P&L'in kendi kodla tamamı, result) yazılı durur ve **"kurulmadı"** işaretlidir; atlanmış ya da
  yapılmış sayılmaz. "Modelsiz" sonucu yalnız `src/kapi.temiz_kosu`'dur (kapsam tam, erişim kaydı var ve boş değil, izin listesi var);
  skill onu aynen aktarır, yorumlamaz.

**Durum: kısmi (05.12.2026).** Intake'in rol tanıması, Motor A (Python yolu, #90) ve köprü çalışır. Aşağıda "kurulmadı" yazan adım atlanmaz, yapılmış gibi de raporlanmaz: kullanıcıya o adımın henüz olmadığı söylenir. Kurallar `CLAUDE.md`'dedir; bu dosya yalnız sırayı tutar. Rakam yazılmaz.

## 0. Girdileri al
- Ekleri `_inputs/` altına kopyala; ham dosyalar değiştirilmez, commit edilmez. `python3 tools/guard.py index` çalıştır.
- Forecast ayını ve periyodu mesajdan al; yoksa SOR (`CLAUDE.md` "Dönem tanımları").
- Kıyas: sohbetler birbirini görmez. Önceki haftanın `pano.html`'i girdilerle birlikte yüklendiyse o da `_inputs/` altına girer; intake onu içeriğinden "önceki pano" diye tanır (zorunlu değil, motorlara girmez) ve pano onu varsayılan kıyas yapar. Yüklenmediyse ve bu oturumda önceki koşu yoksa kullanıcıya bir kez hatırlat: "Kıyas için geçen haftanın pano.html'ini ekleyebilirsin" (06.12.2026).
- Taşıma paketi (17.12.2026): kullanıcı önceki haftanın teslim zip'ini verdiyse onu `_inputs/` dışına (`_staging/`) koy ve intake'i `--onceki-zip <zip>` ile çalıştır. Gelmeyen dosyalar zip'in `_girdiler/` klasöründen alınır ve tabloda "ÖNCEKİ HAFTADAN" diye işaretlenir; işaretli dosyaları kullanıcıya göster. Zip verilmediyse ve dosya eksikse zip'i iste.
- Her hafta değişmesi gereken beş dosyadan biri gelmediyse (`haftalik_dosya_gelmedi`) DUR ve SOR. `--eski-kabul <rol>` yalnız kullanıcı o dosya için açıkça "eskisini kullan" derse.
- Aylık kalıpla koşuda (`python -m src.kalip.kos`) `--girdi-klasoru _inputs` ver ki teslim zip'i gelecek haftanın girdilerini taşısın; önceki pano `--onceki-pano` ile verilir.

## 1. Intake ve onay
- `python -m src.intake _inputs --year Y --month M` → rol tablosu, ONAY TABLOSU (koşu ayının modeldeki türü, n+m model ↔ dosya adları, dosya adlarından periyot ve versiyon ÖNERİSİ, koşu adı) ve bulgular. Koşu ayı kolonundaki Excel hata hücreleri burada Warning'dir; EBITDA zincirinde olup olmadıkları koşuda belirlenir.
- Blocker varsa DUR ve kullanıcıya göster. Tanınmayan ya da aynı rolde birden çok dosya varsa hangisinin kullanılacağını SOR; seçme.
- Onay tablosunu kullanıcıya göster ve SOR. Kullanıcı bu koşu için açıkça "onaylıyorum" demeden `--approve` ÇALIŞTIRMA ("koş", girdiler ya da periyot onay değildir). Onayla: `python -m src.intake _inputs --year Y --month M --approve` (kullanıcı periyodu ya da versiyonu düzelttiyse `--periyot`, `--versiyon`). Onay `_staging/onay/` altına dosyaların içerik parmak iziyle yazılır.

## 2. Koşu
- `python -m src.run _inputs --year Y --month M --version "<periyot ve versiyon>" --motor-a` → intake, Motor A (Python yolu; model `.xlsx` olarak gerekir), köprü; Excel `_runs/PETKIM_<YYYY-MM>_<versiyon>_run<n>/` altına yazılır. LibreOffice yolu yalnız kontrol içindir: `--motor-a-yol libreoffice`.
- Koşu, onaylanan girdilerle aynı dosyaları ve onaylanan sürümü (`--version` = onaydaki periyot_versiyon) ister; onay yoksa ya da girdiler değiştiyse Blocker (`intake_onayi_yok`, `intake_onayi_farkli`).
- Koşu ayı kolonundaki hata hücresi EBITDA zincirindeyse Blocker (`hata_hucresi_ebitda`), değilse Warning (kullanıcı kararı 06.12.2026).
- Blocker varsa DUR ve göster. Aynı rolde iki dosya varsa hangisinin kullanılacağını SOR.
- Bulunamayan değer (#91): girdisi pakette olmayan dış kitap Blocker'dır (`py_bagsiz_dis_baglanti`, `py_dis_onbellek`). Kitabı pakete eklemeyi ya da kabul listesine (`config/engine_a.yaml › kabul_edilen_dis_kitaplar`) almayı kullanıcıya SOR; listeye kendin ekleme. Boş kaynak hücre, hesaplanmayan ad ve döngüsel başvuru Warning'dir; sayısıyla raporla.
- Elle bloklarla kanıt: `python -m src.model_kod.kanit --model … --source … --year Y --month M` – Python yolu + elle bloklar (blok 4, satış maliyeti, duruş) + EBITDA köprüsü; çıktı yalnız sayım. Eşit olmayan blok ya da köprü kalanı varsa DUR ve kullanıcıya göster.
- Regresyon (kod değişikliğinden sonra): `python -m src.engine_a.sinav --model … --source … --year Y --month M` – iki yolu bozuk girdi kopyasıyla kıyaslar (kopya `_staging/`'de).
- **Yıllık kalıpla koşu (yeni yıl; KARAR_GUNLUGU "Yıl geçişi", 24–26.12.2026).** Kalıp yılın bütçe modelidir; tarif her koşuda yıllık dosyalardan öğrenilir:
  - Yılda bir kez: `python -m src.kalip.yil_kalibi <bütçe modeli .xlsx kopyası> <önceki yılın haftalık kalıbı .xlsx> <hedef .xlsx>` – açılış stoğunu stok raporlarına bağlar (kopyalar `python -m src.kalip.model_hazirla` ile hazırlanır). Sonraki haftalarda hazır kalıp önceki haftanın zip'indeki `_girdiler/` altından alınır.
  - Her koşu: `python -m src.kalip.kos --aylik-model <bütçe modeli .xlsb> --hazir-xlsx <hazır kalıp .xlsx> --yillik-model-alt … --yillik-forecast … --yillik-hammadde … --yillik-uretim … --paket-ek <hazır kalıp .xlsx>` ve haftanın RAW'ları, STAR dosyaları, stok raporları. Gaz / elektrik fiyatı koşu ayından başka bir aydan okunacaksa `--gaz-ayi YYYY-AA` (yalnız kullanıcı söylediyse). `--baska-ay-duzelt` yalnız kullanıcı kararıyla verilir.
  - Karşılığı bulunamayan satır bağlanmaz ve bulguda listelenir (`hb_…`, `yil_…` kodları); bunları onay tablosunda ve teslimde kullanıcıya göster.
  - Kurulmadı: üç ara dosyanın yıllık kalıptan üretimi (`--kalip-*` yıllık dosyalarla henüz çalışmaz).
- Kurulmadı: Motor B (2.4), hakem (2.5).

- Ara dosyalar (kullanıcı kararı 15.12.2026): her koşunun çıktısıdır. Kalıp koşusuna ekibin son ara dosyaları `--kalip-forecast`, `--kalip-hammadde`, `--kalip-uretim`, `--kalip-model-alt` ile verilir; dört dosya koşu klasörünün `ara/` altına üretilir ve pakete girer. Kalıp verilmediyse kullanıcıya söyle (son üretilen ara dosyalar bir sonraki haftanın kalıbıdır). Değişen hücre sayısı ve Model Alt'ın iki yolunun karşılaştırması bulgularda; fark varsa kullanıcıya göster ve SOR.
- Paket (zip): pano, P&L, açık sorular (`Sorular.xlsx`), üretilen ara dosyalar, bulgular.

## 3. Hakem ve bağımsız not
- Kurulmadı: hakem (2.5). Hakem kurulunca `petkim-bagimsiz-not` ajanı ayrı bağlamda çağrılır.

## 4. Teslim
- Koşu klasöründe Excel (köprü) ve Python yolu koşusunda pano (`pano.html`, STAR iskeleti, modelin kendi başlıklarıyla; #99) ile `ozet.json` yazılır. Pano bu koşuyu ve kıyas için önceki koşuları içinde taşır; kullanıcıya "gelecek haftanın sohbetine bu panoyu ekle" diye hatırlat. Pano ve Excel kullanıcıya dosya olarak teslim edilir; rakamlı çıktı `_runs/` altında kalır, repoya girmez.
- Kurulmadı: yönetim sunumunun S07 düzeni (Waterfall eşlemesi teyit edilince), bütçe kolonları, sunum beslemesi.

## Her koşuda
- Cevaplanmayan konu kabul sayılmaz; model hatası düzeltilmez, bildirilir (Anayasa, İlke 4).
- Koşudan öğrenilen rakamsız not `KARAR_GUNLUGU.md`'ye yazılır.

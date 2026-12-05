---
name: petkim-haftalik-kosu
description: Petkim haftalık forecast koşusu – girdileri al, periyodu teyit et, intake (içerikten rol, eksik/tekrar dosya), Motor A (model aynası), köprü (model EBITDA → result EBITDA), bağımsız not ajanı, teslim. Kullanıcı Petkim girdilerini ekleyip "koş", "bu haftayı koş", "haftalık koşu" dediğinde kullan.
---
# Petkim haftalık koşu

Ana oturum komutları DOĞRUDAN çalıştırır. Sorular kullanıcıya AskUserQuestion ile, seçenekli ve önerilen işaretli sorulur; cevap gelmeden sonraki adıma geçilmez. Kurallar `CLAUDE.md`'dedir (Anayasa, İlkeler, "Dönem tanımları"); bu dosya yalnız sırayı tutar. Operasyonel koşu yalnız `main` üzerinde. Rakam ne repoya ne bu dosyaya yazılır.

**Kurulmamış adım** ("Kurulmadı" yazan) atlanmaz ve yapılmış gibi raporlanmaz; kullanıcıya o adımın henüz olmadığı söylenir.

## 0. Hazırlık
- `git pull --rebase`; guard kancaları kurulu mu (`python3 tools/guard.py install`).
- Ekleri `_inputs/<YYYY-MM>_<periyot>/` altına kopyala. Ham dosyalar değiştirilmez, commit edilmez. `python3 tools/guard.py index` (okunamayan içerik çıkarsa kullanıcıya söyle).
- `python3 -m pytest -q` – kırmızı test varsa DUR.

## 1. Periyot ve versiyon (ilk soru)
- Forecast ayını ve periyodu (0+30/31, Planned, a+p) mesajdan al; dosya adına anlam yükleme (CLAUDE.md "Dönem tanımları"). Mesajda yoksa ya da dosyaların içeriğiyle çelişiyorsa SOR.
- Versiyon: yalnız son versiyon. Bir girdinin güncel versiyonu yoksa önceki versiyonla devam etmek yalnız Gas Power Prices için serbest; diğerlerinde SOR.

## 2. Intake
- `python -m src.intake _inputs/<klasör>` → rol tablosu ve bulgular.
- **Blocker** (okunamayan dosya, belirsiz rol, zorunlu rol eksik) → DUR, kullanıcıya göster.
- **Aynı rolde birden çok dosya** (Warning) → hangisinin kullanılacağını SOR; seçme.
- **Tanınmayan dosya** (Info) → ne olduğunu SOR; tanınma işareti açık soruysa (`ACIK_SORULAR.md`) onu da belirt.
- Kurulmadı: periyot okuma, bağlantı/önbellek kontrolü, modelin kontrol sayfası, onay tablosu. O zamana kadar rol tablosunu kullanıcıya göster ve AskUserQuestion ile "Bu girdilerle koşulsun mu?" diye sor; açık "onaylıyorum" gelmeden koşma.

## 3. Koşu (Motor A + köprü)
- `python -m src.run _inputs/<klasör> --year Y --month M --version "<periyot> <versiyon>" --motor-a`
- Motor A uzun sürer (döngü tam kapanana kadar; kullanıcı kararı #84); arka planda çalıştır, ara durumu kısa mesajla bildir.
- Model `.xlsb` ise ve "xlsb_formul_kaybi" Blocker'ı gelirse: modelin `.xlsx` kopyası var mı bak; yoksa kullanıcıdan iste (#85). Kendi kendine dönüştürülmüş kopyayla devam etme.
- Bulgular: `dongu_kapanmadi` üretim maliyetinde Blocker, diğer döngülerde Warning. `F3_model_baglantisi` → result'ın gördüğü model değeri Motor A'dan farklı: model hatası adayı; düzeltilmez, kullanıcıya ve ekibe bildirilir (İlke 4).
- Köprü: `aciklanamayan_fark` Blocker'dır; teslim edilmez.
- Kurulmadı: Motor B (2.4), hakem (2.5).
- **Python yolu (gece dalı denemesi; kullanıcı kararına kadar seçenek, varsayılan değil):** `python -m src.engine_a.py_motor --model <model.xlsx> --year Y --month M --source <girdi> …`. LibreOffice'siz; run3'te P&L satır satır kayıtlı modelle aynı. Bulguları: `py_bagsiz_dis_baglanti` (girdisi pakette olmayan kitap), `py_karma_girdi_formulu` (girdi bağlantısı + elle işlem; LibreOffice yolu bu hücreleri güncellemez), `py_istisna` (Blocker). Hangi yolun koşu yolu olacağı ve bu bulguların sınıfı kullanıcı kararıdır; karar gelmeden iki yolun sonucu farklıysa SOR.
- Elle bloklarla kanıt (gece dalı denemesi): `python -m src.model_kod.kanit --model … --source … --year Y --month M` – Python yolu + elle bloklar (blok 4, satış maliyeti, duruş) + EBITDA köprüsü; çıktı yalnız sayım. Eşit olmayan blok ya da köprü kalanı varsa DUR ve kullanıcıya göster (sınıfı kullanıcı kararı).
- Regresyon (kod değişikliğinden sonra): `python -m src.engine_a.sinav --model … --source … --year Y --month M` – iki yolu bozuk girdi kopyasıyla kıyaslar (kopya `_staging/`'de).

## 4. Bağımsız not
- `petkim-bagimsiz-not` ajanını yalnız koşu klasörünün yoluyla çağır (Motor A panosu üretildiyse klasörde `ozet.json` olur; önceki koşunun `ozet.json` yolu da verilebilir); koşunun bağlamını verme. Not `_runs/<koşu>/bagimsiz_not.md`'ye yazılır.
- DİKKAT maddelerini ve soru adaylarını kullanıcıya göster; aday soru ancak kullanıcı onaylarsa `ACIK_SORULAR.md`'ye (rakamsız) girer.

## 5. Teslim ve kayıt
- `_runs/<koşu>/<koşu>.xlsx` dosyasını SendUserFile (display attach) ile ver.
- Pano (gece dalı denemesi): `python -m src.outputs.pano_motor --model … --source … --year Y --month M --version "<periyot> <versiyon>" --out _runs/<koşu>/pano.html` → SendUserFile (display render). Sekmeler: P&L, üretim satışı, hammadde, tesis maliyeti, ticari, bulgular. Ürün grupları modelin fabrika başlıklarıdır; bütçe kolonları bütçe girdisi gelene kadar boş. Teslimden önce ekran görüntüsüyle bak (konsol hatası yok).
- Kullanıcıya kısa özet: intake, Motor A (tur, açık hücre), köprü (açıklanamayan kalan), F3 adayları, açık sorular. Rakam yalnız dosyada.
- Koşuyu `KARAR_GUNLUGU.md`'ye rakamsız yaz; yeni soruları `ACIK_SORULAR.md`'ye ekle (Petkim ekibine sorulacaksa işaretle). Commit + push (guard çalışır).
- Hatırlat: "Dosyayı indirip şirket klasörüne kaydedin – oturum geçicidir."

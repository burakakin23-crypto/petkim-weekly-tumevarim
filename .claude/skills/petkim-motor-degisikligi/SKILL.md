---
name: petkim-motor-degisikligi
description: Petkim sisteminde intake, okuyucu, Motor A, köprü, Motor B, hakem ya da çıktı kodunu değiştirirken kullan. Dal aç → kararı kontrol et → kod + test → bütün testler → guard → gerçek pakette regresyon → değişiklik isteği → kullanıcının "onaylıyorum"u → birleştir.
---
# Petkim motor değişikliği

1. **Dal:** güncel `main`'den yeni dal (`faz2/<adım>-<konu>`). Birleşmiş dal yeniden kullanılmaz; dalı silmek kullanıcıya kalır.
2. **Karar var mı:** değişikliğin dayandığı karar `KARAR_GUNLUGU.md`'de yoksa önce kullanıcıya SOR. STAR'dan eşik, eşleme ya da sayısal kural taşıma (İlke 7). Modeldeki bir kuralı koda çeviriyorsan kaynağını (sayfa ve satır etiketi) koda yorum olarak yaz.
3. **Kod ve test birlikte:** testler kendi verisini çalışma anında üretir; gerçek rakam ve onun yuvarlanmışı yazılmaz. Hesap motoru gereken testler motor yoksa atlanır (`skipif`).
4. `python3 -m pytest -q` – hepsi geçmeli.
5. **Guard:** commit sırasında kendiliğinden çalışır; `--no-verify` yok. Engellenen rakam çıkarılır; tesadüfi çakışma `tools/guard_allow.txt`'ye gerekçeyle.
6. **Regresyon (gerçek paket, repo dışı):** son teslim edilen koşunun girdileriyle `python -m src.run … --motor-a` tekrar koş; aynı P&L ve köprü sonucu çıkmalı. Fark varsa satır satır açıkla ve kullanıcıya sor. Süre değiştiyse eski ve yeni süreyi yaz. Motor A ya da hesapçı (`src/model_kod/hesapci.py`, `src/engine_a/py_motor.py`) değiştiyse ayrıca `python -m src.engine_a.sinav --model … --source … --year Y --month M` (LibreOffice ↔ Python, bozuk girdi kopyası `_staging/`'de); farklı satır varsa teşhis kipinin sonucunu (`_staging/sinav/sonuc.json`) da göster.
7. **Değişiklik isteği:** "Amaç:" satırı, ne var / ne yok / gerçek pakette sonuç (rakamsız). Kişi adı yok.
8. Kullanıcı sohbette açık "onaylıyorum" demeden birleştirme. Birleştirince kararı ve yapılanı `KARAR_GUNLUGU.md`'ye yaz; `docs/mimari.md`'deki parça durumunu güncelle.

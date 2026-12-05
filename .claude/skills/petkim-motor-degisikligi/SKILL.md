---
name: petkim-motor-degisikligi
description: Petkim sisteminde okuyucu, intake, motor, bridge, hakem ya da çıktı kodunu değiştirirken kullan. Dal aç → değiştir → testler → guard → değişiklik isteği → kullanıcı onayı → birleştir. Motor A değişikliğinde regresyon sınavı koşulur.
---
# Petkim motor değişikliği

**Durum: kısmi (05.12.2026).** Motor A için regresyon sınavı var (`src/engine_a/sinav.py`); teslim edilmiş koşuyla regresyon henüz yok.

1. Güncel `main`'den yeni dal aç; birleşmiş dal yeniden kullanılmaz.
2. Değişikliğin dayandığı kararı kontrol et: `KARAR_GUNLUGU.md`'de yoksa önce kullanıcıya SOR. STAR'dan eşik, eşleme ya da sayısal kural taşıma (İlke 7).
3. Kodu ve testini birlikte yaz. Testler kendi verisini çalışma anında üretir; gerçek rakam yazılmaz.
4. `python3 -m pytest -q` – hepsi geçmeli.
5. Commit: guard kendiliğinden çalışır; `--no-verify` kullanılmaz. Engellenen rakam çıkarılır.
6. Motor A (Python yolu, hesapçı, girdi bağlama) değiştiyse gerçek pakette regresyon sınavı: `python -m src.engine_a.sinav --model <model.xlsx> --source <Model Alt> --year Y --month M`. Çıkış kodu 0 olmalı (teşhis kipinde iki yol satır satır aynı); değilse açıkla ve onay iste. Sınav gerçek paket ister; paket yoksa kullanıcıya söyle, geçti diye raporlama.
   Kurulmadı: son teslim edilen koşuyla aynı girdilerde yeniden koşma (fark sıfır).
7. Değişiklik isteği aç ("Amaç:" satırıyla; rakam ve kişi adı yok). Kullanıcı sohbette açık "onaylıyorum" demeden birleştirme.
8. Birleştirince kararı ve yapılanı `KARAR_GUNLUGU.md`'ye işle; dalın silinmesini kullanıcıya hatırlat.

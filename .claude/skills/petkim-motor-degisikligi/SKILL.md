---
name: petkim-motor-degisikligi
description: Petkim sisteminde okuyucu, intake, motor, bridge, hakem ya da çıktı kodunu değiştirirken kullan. Dal aç → değiştir → testler → guard → değişiklik isteği → kullanıcı onayı → birleştir. İSKELET – regresyon adımı henüz kurulmadı.
---
# Petkim motor değişikliği

**Durum: iskelet (04.12.2026).** Regresyon koşusu, teslim edilmiş bir koşu olmadığı için henüz yok.

1. Güncel `main`'den yeni dal aç; birleşmiş dal yeniden kullanılmaz.
2. Değişikliğin dayandığı kararı kontrol et: `KARAR_GUNLUGU.md`'de yoksa önce kullanıcıya SOR. STAR'dan eşik, eşleme ya da sayısal kural taşıma (İlke 7).
3. Kodu ve testini birlikte yaz. Testler kendi verisini çalışma anında üretir; gerçek rakam yazılmaz.
4. `python3 -m pytest -q` – hepsi geçmeli.
5. Commit: guard kendiliğinden çalışır; `--no-verify` kullanılmaz. Engellenen rakam çıkarılır.
6. Kurulmadı: regresyon (son teslim edilen koşuyla aynı girdilerde yeniden koş, fark sıfır olmalı; fark varsa açıkla ve onay iste).
7. Değişiklik isteği aç ("Amaç:" satırıyla; rakam ve kişi adı yok). Kullanıcı sohbette açık "onaylıyorum" demeden birleştirme.
8. Birleştirince kararı ve yapılanı `KARAR_GUNLUGU.md`'ye işle; dalın silinmesini kullanıcıya hatırlat.

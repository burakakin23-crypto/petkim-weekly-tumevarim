---
name: petkim-haftalik-kosu
description: Petkim haftalık forecast koşusunun iş sırası – girdileri al, intake (içerikten rol, paket kontrolleri, onay tablosu), koşu, hakem, bağımsız not, teslim. Kullanıcı Petkim girdilerini ekleyip "koş" dediğinde kullan. İSKELET – koşu adımlarının çoğu henüz kurulmadı.
---
# Petkim haftalık koşu

**Durum: iskelet (04.12.2026).** Yalnız intake'in rol tanıması çalışır. Aşağıda "kurulmadı" yazan adım atlanmaz, yapılmış gibi de raporlanmaz: kullanıcıya o adımın henüz olmadığı söylenir. Kurallar `CLAUDE.md`'dedir; bu dosya yalnız sırayı tutar. Rakam yazılmaz.

## 0. Girdileri al
- Ekleri `_inputs/` altına kopyala; ham dosyalar değiştirilmez, commit edilmez. `python3 tools/guard.py index` çalıştır.
- Forecast ayını ve periyodu mesajdan al; yoksa SOR (`CLAUDE.md` "Dönem tanımları").

## 1. Intake
- `python -m src.intake _inputs` → rol tablosu ve bulgular.
- Blocker varsa DUR ve kullanıcıya göster. Tanınmayan ya da aynı rolde birden çok dosya varsa hangisinin kullanılacağını SOR; seçme.
- Kurulmadı: periyot okuma, bağlantı ve model kontrolleri, onay tablosu (Faz 2 adım 2.1'in kalanı).

## 2. Koşu
- Kurulmadı: okuyucular, Motor A (2.2), bridge (2.3), Motor B (2.4).

## 3. Hakem ve bağımsız not
- Kurulmadı: hakem (2.5). Hakem kurulunca `petkim-bagimsiz-not` ajanı ayrı bağlamda çağrılır.

## 4. Teslim
- Kurulmadı: koşu kaydı, Excel, pano, sunum beslemesi. Rakamlı çıktı `_runs/` altında kalır; kullanıcıya dosya olarak teslim edilir.

## Her koşuda
- Cevaplanmayan konu kabul sayılmaz; model hatası düzeltilmez, bildirilir (Anayasa, İlke 4).
- Koşudan öğrenilen rakamsız not `KARAR_GUNLUGU.md`'ye yazılır.

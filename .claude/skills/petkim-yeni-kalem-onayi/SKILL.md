---
name: petkim-yeni-kalem-onayi
description: Petkim girdilerinde bilinmeyen bir kalem çıktığında kullan – RAW'da yeni ürün ya da ticari ürün, modele bağlı olmayan üründen hacim, eşleşmeyen stok satırı, Financial Results'ta kaynağı bilinmeyen terim. Kalemi göster, hangi yapıya bağlanacağını sor, onayla kayda işle, koşuyu tekrarla.
---
# Petkim yeni kalem onayı

Yeni kalem **asla tahmin edilmez** (CLAUDE.md "Petkim yapısı": RAW belirleyicidir; yapıyı ekip söyler). Onaylanmamış kalem değer taşıyorsa koşu teslim edilmez.

1. **Göster (rakamsız):** hangi dosya, hangi sayfa, hangi etiket; değer taşıyor mu; hangi döneme ait. Modelde benzer adlı satır varsa adını göster, eşleştirme.
2. **Etkisini anlat:** kalem hangi blokları etkiler (gelir, satış maliyeti, stok, ticari ürün, result düzeltmesi); büyüklüğü yalnız koşu dosyasında gösterilir.
3. **Sor (AskUserQuestion, seçenekli):** hangi yapıya bağlanacak? Seçenekler: mevcut bir ürün/grup (adıyla), yeni ticari ürün bloğu (stoksuz), yeni üretim ürünü (stok ve maliyet yapısı ekipten), kapsam dışı. "Ekibe sorulsun" seçeneği her zaman olur; seçilirse `ACIK_SORULAR.md`'ye "Petkim ekibine sorulacak" diye yazılır ve kalem açık kalır.
4. **Kayıt:** cevap `KARAR_GUNLUGU.md`'ye tarih ve gerekçeyle yazılır. Kalıcı bir eşleme gerekiyorsa (ör. ürün grubu) `CLAUDE.md` "Petkim yapısı"na eklenir.
5. **Kod gerekiyorsa:** `petkim-motor-degisikligi` skill'iyle ayrı dalda, testle; kullanıcının açık "onaylıyorum"u ile `main`'e.
6. Koşuyu tekrarla ve kalemin sonuca aktığını göster.

Kurulmadı: kalem kataloğu ve otomatik değişiklik raporu (intake her koşuda yeni/kaybolan kalemleri listeleyecek). O zamana kadar yeni kalem Motor A, köprü ya da kullanıcı tarafından fark edildiğinde bu skill kullanılır.

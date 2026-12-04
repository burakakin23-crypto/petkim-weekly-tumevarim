---
name: petkim-yeni-kalem-onayi
description: Petkim girdilerinde bilinmeyen bir kalem çıktığında (RAW'da yeni ürün, modele bağlı olmayan üründen hacim, eşleşmeyen stok satırı) kullan. Kalemi göster, hangi yapıya bağlanacağını sor, onayla kayda işle. İSKELET – kalem kataloğu henüz yok.
---
# Petkim yeni kalem onayı

**Durum: iskelet (04.12.2026).** Petkim'in kalem kataloğu ve stok eşlemesi henüz kurulmadı; bu skill o zamana kadar yalnız soru sorar.

1. Yeni kalemi göster: hangi dosyada, hangi sayfada, hangi etiketle geldi; değer taşıyor mu (rakam yazmadan).
2. Tahmin etme. Hangi stok ve maliyet yapısına bağlanacağını kullanıcıya SOR (`CLAUDE.md` "Petkim yapısı": RAW belirleyicidir; yapıyı ekip söyler). Ekibin bilmesi gerekiyorsa `ACIK_SORULAR.md`'ye "Petkim ekibine sorulacak" diye yaz.
3. Cevap gelince kararı `KARAR_GUNLUGU.md`'ye işle.
4. Kurulmadı: kataloğun dalda güncellenmesi, testler, koşunun tekrarı.

Onaylanmamış kalem değer taşıyorsa koşu teslim edilmez.

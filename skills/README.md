# Petkim tümevarım – Skill kataloğu

Skill, bir işin **sırasını** ya da bir **bakış açısını** tutan dosyadır. Kurallar `CLAUDE.md`'de, kararlar `KARAR_GUNLUGU.md`'dedir; skill onlara bölüm başlığıyla atıf yapar, metnini kopyalamaz. Yapı STAR tümevarım reposundan alındı (`KARAR_GUNLUGU` "STAR yapısından alınanlar").

## Hangi işte hangi skill

Skill ve ajan dosyaları `.claude/` altındadır (oturum oradan yükler); bu dosya kataloğudur. 04.12.2026'da açıldı; gece tartışmasında (`docs/gece_tartismasi.md`) STAR'daki ayrıntı düzeyine çıkarıldı, Petkim'in kurulu komutlarıyla (intake, Motor A, köprü). Kurulmamış adımlar dosyalarda "Kurulmadı" diye yazılı.

| İş | Skill | Amaca katkısı |
|---|---|---|
| Haftalık koşu | `.claude/skills/petkim-haftalik-kosu` | Koşunun sabit sırası; kurulmamış adım yapılmış gibi raporlanmaz |
| Bilinmeyen kalem | `.claude/skills/petkim-yeni-kalem-onayi` | Yeni kalem tahmin edilmez; sorulur, onayla işlenir |
| Kod değişikliği | `.claude/skills/petkim-motor-degisikligi` | Dal, test, guard, onay sırası |
| Blok taşıma (taslak) | `.claude/skills/petkim-blok-tasima` | Bir model bloğunu girdiden etiketle okuyan kendi koda taşıma sırası; ölçütler günlükte (K-G11, K-G15, K-G17) |

## Ajanlar

| Ajan | Görevi | Yetkisi |
|---|---|---|
| `.claude/agents/petkim-bagimsiz-not.md` | Bitmiş koşuya ayrı bağlamda ikinci göz | Yalnız koşu çıktılarını okur; komut çalıştırmaz, hesap yapmaz, Blocker koyamaz |
| `.claude/agents/petkim-intake.md` | Intake komutunu çalıştırıp rakamsız özetler | Dosya seçmez; kod, ayar ve girdi değiştirmez |

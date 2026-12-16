"""Hakem – iskelet.

İki hesabın (A: modelin aynası, B: bağımsız) satır satır farkını açıklamalarla kapatır. Mimari STAR'dan
uyarlanmıştır (adım adım açıklama, fark sınıfları, "açıklanamayan fark kapıyı kapatır"); STAR'ın eşikleri ve
iş kuralları taşınmaz (İlke 7). Tolerans bir sayısal kuraldır: kodda varsayılanı YOKTUR, kullanıcı kararıyla
ayardan gelir; verilmezse hakem Blocker döner. Rakam içermez.

Sınıflar: F1 yöntem farkı · F2 kapsam farkı · F3 model / girdi hata şüphesi.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..common import BLOCKER, INFO, WARNING, Issue

F1, F2, F3 = "F1", "F2", "F3"
SINIFLAR = {F1: "yöntem farkı", F2: "kapsam farkı", F3: "model / girdi hata şüphesi"}


@dataclass
class Aciklama:
    satir: str            # P&L satırının anahtarı
    sinif: str            # F1 | F2 | F3
    tutar: float          # B − A yönünde
    neden: str
    kaynak: str = ""      # dosya / sayfa / hücre ya da karar numarası


def yargila(a: dict, b: dict, aciklamalar: list[Aciklama], tolerans: float | None) -> dict:
    """Her satır için B − A farkı, açıklanan ve açıklanamayan kısım; kapı yalnız Blocker yoksa açıktır."""
    if tolerans is None:
        return {"satirlar": [], "kapi": False, "issues": [Issue(
            BLOCKER, "hakem_toleransi_tanimsiz", "açıklanamayan fark toleransı tanımlı değil; sayısal kural kullanıcı kararıyla ayara girer")]}
    issues, satirlar = [], []
    gecersiz = [x for x in aciklamalar if x.sinif not in SINIFLAR]
    if gecersiz:
        issues.append(Issue(BLOCKER, "hakem_sinif_gecersiz", "açıklama sınıfı F1 / F2 / F3 dışında",
                            "; ".join(sorted({f"{x.satir}:{x.sinif}" for x in gecersiz}))))
    sahipsiz = sorted({x.satir for x in aciklamalar if x.satir not in a and x.satir not in b})
    if sahipsiz:
        issues.append(Issue(WARNING, "hakem_aciklama_satirsiz", "açıklamanın satırı iki hesapta da yok", "; ".join(sahipsiz)))
    kaynaksiz = sorted({x.satir for x in aciklamalar if not str(x.kaynak).strip()})
    if kaynaksiz:                                   # sınıf dışarıdan verilir; hakem doğruluğunu sınayamaz, kanıtı ister
        issues.append(Issue(WARNING, "hakem_aciklama_kaynaksiz", "açıklamanın kaynağı (dosya / hücre / karar) yazılmamış",
                            "; ".join(kaynaksiz)))
    for anahtar in list(dict.fromkeys(list(a) + list(b))):
        va, vb = a.get(anahtar), b.get(anahtar)
        ilgili = [x for x in aciklamalar if x.satir == anahtar and x.sinif in SINIFLAR]
        if va is None or vb is None:
            issues.append(Issue(WARNING, "hakem_satir_tek_tarafta", "satır yalnız bir hesapta var; kıyaslanmadı",
                                f"{anahtar} ({'B' if va is None else 'A'})"))
            satirlar.append({"satir": anahtar, "a": va, "b": vb, "fark": None, "aciklanan": None, "aciklanamayan": None,
                             "sinif": {}})
            continue
        fark = vb - va
        aciklanan = sum(x.tutar for x in ilgili)
        kalan = fark - aciklanan
        sinif = {s: sum(x.tutar for x in ilgili if x.sinif == s) for s in SINIFLAR if any(x.sinif == s for x in ilgili)}
        satirlar.append({"satir": anahtar, "a": va, "b": vb, "fark": fark, "aciklanan": aciklanan, "aciklanamayan": kalan,
                         "sinif": sinif})
        if abs(kalan) > tolerans:
            issues.append(Issue(BLOCKER, "hakem_aciklanamayan", "açıklanamayan fark toleransın üstünde", anahtar))
    acik_f3 = sorted({x.satir for x in aciklamalar if x.sinif == F3})
    if acik_f3:
        issues.append(Issue(WARNING, "hakem_f3", "model / girdi hata şüphesi ekibe sorulur", "; ".join(acik_f3)))
    if not any(i.severity == BLOCKER for i in issues):
        issues.append(Issue(INFO, "hakem_kapi_acik", f"{sum(1 for s in satirlar if s['fark'] is not None)} satır kıyaslandı"))
    return {"satirlar": satirlar, "kapi": not any(i.severity == BLOCKER for i in issues), "issues": issues}


def tek_tarafli_kalemler(a_urun: dict, b_urun: dict, ad_eslemesi: dict | None = None) -> dict:
    """Ürün bazında: yalnız B'de olan (modele akmayan hacim adayı) ve yalnız A'da olan kalemler.
    Ad eşlemesi (B adı → A adı) verilmezse adlar olduğu gibi karşılaştırılır; eşleme uydurulmaz."""
    es = ad_eslemesi or {}
    b_adlari = {es.get(k, k): k for k in b_urun}
    return {"yalniz_b": sorted(b_adlari[k] for k in b_adlari if k not in a_urun),
            "yalniz_a": sorted(k for k in a_urun if k not in b_adlari)}

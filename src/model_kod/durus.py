"""Duruş blokları (M-Idle T & Maintanance S), elle (gece tartışması, Tur 23).

Modelden okunan yapı (ekip teyidi yok, kural değil):
- Duruş tüketimi (Idle Time Costs), tesis başına:
    duruş saati = duruş günü × günlük saat;  tüketim_k = duruş saati × saatlik tüketim_k (girdi);
    fiyat_k: kategori "Raw Materials" → hammadde alım fiyatı; "Auxiliaries & Chemcials" → kimyasal fiyatı;
             diğer (utility, ürün, yan ürün) → stok fiyatı (blok 4 + stok ağırlıklı ortalama; döngüye bağlı).
    maliyet = Σ tüketim × fiyat.
- Bakım duruş gideri (Maintanance Shutdown Costs), tesis başına:
    gider_k = sabit gider_k (M-Fix C Inputs) × duruş günü / toplam gün.  (Çalışılan gün payı üretim maliyetine girer.)
Girdi değerleri hesapçıdan (döngü dışı hücreler); stok fiyatı `blok4.stok_fiyati` ile elle.
"""
from __future__ import annotations

import re

from . import blok4


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def duruslar(h, S: dict, K: str, g: "blok4.Girdiler", pcu: dict, sheet: str = "M-Idle T & Maintanance S",
             kayit: list | None = None):
    """Döner: [(bölüm, tesis, elle tutar, modelin tutarı)] – bölüm: 'durus_tuketimi' | 'bakim'."""
    D = S[sheet]
    P = S.get("M-Purchases", {})
    lab = lambda r, c="D": " ".join(str(D.get(f"{c}{r}", (None, ""))[1] or "").split())
    plab = lambda r: " ".join(str(P.get(f"D{r}", (None, ""))[1] or "").split())
    val = lambda sh, c: _num(h.cell(sh, c))
    out = []
    toplamlar = sorted(int(k[1:]) for k, (_, v) in D.items() if re.fullmatch(r"D\d+", k) and v == "Total Cost")
    # bakım bölümünün başı: bu başlığın ilk geçtiği satır (adres ezberlenmez)
    bas_bakim = min((int(k[1:]) for k, (_, v) in D.items() if re.fullmatch(r"D\d+", k)
                     and isinstance(v, str) and v.startswith("Maintanance Shutdown Costs")), default=None)
    for t in toplamlar:
        f = D.get(f"{K}{t}", (None,))[0] or ""
        m = re.fullmatch(rf"=SUM\({K}(\d+):{K}(\d+)\)", f)
        if not m:
            continue
        r1, r2 = int(m.group(1)), int(m.group(2))
        # tesis adı: yukarıdaki "x.y | <Tesis> Factory" başlığı
        tesis = next((lab(r, "C") for r in range(t, 0, -1) if lab(r, "C").endswith("Factory")), "")
        if bas_bakim is not None and t > bas_bakim:
            # bakım: satır = sabit gider × duruş günü / toplam gün (formül biçiminden okunur)
            elle = 0.0
            for r in range(r1, r2 + 1):
                fr = D.get(f"{K}{r}", (None,))[0] or ""
                mm = re.fullmatch(rf"='([^']+)'!{K}(\d+)\*{K}(\d+)/{K}(\d+)", fr)
                if mm:
                    elle += val(mm.group(1), f"{K}{mm.group(2)}") * val(sheet, f"{K}{mm.group(3)}") / (val(sheet, f"{K}{mm.group(4)}") or 1.0)
            out.append(("bakim", tesis, elle, val(sheet, f"{K}{t}")))
            continue
        elle = 0.0
        for r in range(r1, r2 + 1):
            fr = D.get(f"{K}{r}", (None,))[0] or ""
            mm = re.fullmatch(rf"={K}(\d+)\*{K}(\d+)", fr.replace(" ", ""))
            if not mm:
                continue
            fiyat_r, tuk_r = int(mm.group(1)), int(mm.group(2))
            tuk = val(sheet, f"{K}{tuk_r}")
            if not tuk:
                continue
            ff = D.get(f"{K}{fiyat_r}", (None,))[0] or ""
            mad = re.search(r"MATCH\(\$D(\d+)", ff)
            ad = lab(int(mad.group(1))) if mad else ""
            kat = lab(fiyat_r, "F")
            aralik = [tuple(map(int, x)) for x in re.findall(r"'M-Purchases'!\$D\$(\d+):\$D\$(\d+)", ff)]   # formülün kendi aralıkları
            if kat == "Raw Materials" and aralik:
                fiyat = next((val("M-Purchases", f"{K}{r_}") for r_ in range(aralik[0][0], aralik[0][1] + 1) if plab(r_) == ad), 0.0)
            elif kat == "Auxiliaries & Chemcials" and len(aralik) > 1:
                fiyat = next((val("M-Purchases", f"{K}{r_}") for r_ in range(aralik[1][0], aralik[1][1] + 1) if plab(r_) == ad), 0.0)
            else:
                fiyat = blok4.fiyat_kontrollu(ad, tuk, g, pcu, kayit)    # fiyatsız kalem listelenir
            elle += tuk * fiyat
        out.append(("durus_tuketimi", tesis, elle, val(sheet, f"{K}{t}")))
    return out

"""EBITDA zinciri: koşu ayının EBITDA hücresini hesaplarken okunan bütün hücreler (model ve girdi dosyaları).

Dinamik izleme: Motor A'nın son hesapçısında önbellek geçici olarak boşaltılır, EBITDA hücresi yeniden hesaplanır ve
okunan her hücre kaydedilir (yalnız gerçekten alınan IF dalı; IFERROR'un sardığı hücre de okunduğu için zincirdedir).
Döngülerde yapıştırma hücreleri sabittir; zincire giren her yapıştırma hücresinin kopya hücresi de izlenir.
Girdi bağlantısı olan model hücresi kaynak dosyadaki hücresiyle zincire girer. Sonuç değeri değiştirmez; önbellek geri konur.
"""
from __future__ import annotations

from pathlib import Path

from .py_motor import _alan
from ..model_kod.hesapci import col2n, n2col


def ebitda_zinciri(ma: dict, etiket: str = "EBITDA", pl_sheet: str = "M-PL", tek: set | None = None
                  ) -> set[tuple[str, str, str]] | None:
    """(dosya adı, sayfa, hücre) kümesi; EBITDA satırı ya da hesapçı yoksa None.
    tek: küme verilirse yalnız tek hücre olarak okunan (aralık taraması dışı) model hücreleri (sayfa, hücre) eklenir."""
    h = ma.get("hesapci")
    if h is None:
        return None
    satir = next((l["row"] for l in ma.get("lines", []) if l["label"] == etiket), None)
    if satir is None:
        return None
    hedef = (pl_sheet, f"{ma['kolon']}{satir}")
    # yapıştırma hücresi → kopya hücresi (döngü çiftleri, tanımlı adların alanlarından)
    adlar = ma.get("adlar") or {}
    yapis_kopya = {}
    for kopya, yapis in ma.get("ciftler") or []:
        (cs, cc), (ps, pc) = _alan(adlar[kopya]), _alan(adlar[yapis])
        for a, b in zip(cc, pc):
            yapis_kopya[(ps, b)] = (cs, a)
    izle, eski = set(), h.memo
    h.memo, h.izle, h.izle_tek = {}, izle, (set() if tek is not None else None)
    try:
        kuyruk, gidilen = [hedef], set()
        while kuyruk:
            k = kuyruk.pop()
            if k in gidilen:
                continue
            gidilen.add(k)
            h.cell(*k)
            for y in [x for x in izle if x in yapis_kopya and yapis_kopya[x] not in gidilen]:
                kuyruk.append(yapis_kopya[y])
    finally:
        if tek is not None:
            tek |= h.izle_tek
        h.memo, h.izle, h.izle_tek = eski, None, None
    model = ma.get("model_adi", "")
    kaynak, kitap = ma.get("kaynak") or {}, ma.get("kitap") or {}
    out = set()
    for x in izle:
        if x and x[0] == "#dis":
            _, n, sh, ref = x
            if n in kitap:
                out.add((kitap[n], sh, ref))
            continue
        sh, ref = x
        for hucre in _hucreler(ref):
            out.add((model, sh, hucre))
            if (sh, hucre) in kaynak:
                out.add(kaynak[(sh, hucre)])
    return out


def _hucreler(ref: str) -> list[str]:
    """'A1' ya da 'A1:B3' → tek hücreler (aralık başvurusu hücre hücre okunur)."""
    if ":" not in ref:
        return [ref]
    import re
    a, b = ref.split(":", 1)
    ma, mb = re.match(r"([A-Z]+)(\d+)", a), re.match(r"([A-Z]+)(\d+)", b)
    if not ma or not mb:
        return [ref]
    c1, c2 = sorted((col2n(ma.group(1)), col2n(mb.group(1))))
    r1, r2 = sorted((int(ma.group(2)), int(mb.group(2))))
    return [f"{n2col(c)}{r}" for c in range(c1, c2 + 1) for r in range(r1, r2 + 1)]

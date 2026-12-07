"""EBITDA zinciri: koşu ayının EBITDA hücresini hesaplarken okunan bütün hücreler (model ve girdi dosyaları).

Dinamik izleme: Motor A'nın son hesapçısında önbellek geçici olarak boşaltılır, EBITDA hücresi yeniden hesaplanır ve
okunan her hücre kaydedilir (yalnız gerçekten alınan IF dalı; IFERROR'un sardığı hücre de okunduğu için zincirdedir).
Döngülerde yapıştırma hücreleri sabittir; zincire giren her yapıştırma hücresinin kopya hücresi de izlenir.
Girdi bağlantısı olan model hücresi kaynak dosyadaki hücresiyle zincire girer. Sonuç değeri değiştirmez; önbellek geri konur.
"""
from __future__ import annotations

import re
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


_REF = re.compile(r"(?:(\[\d+\])?(?:'((?:[^']|'')+)'|([A-Za-z0-9_.\- ]+?))!)?(\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?)(?![\w(])")


def statik_kapanis(ma: dict, etiket: str = "EBITDA", pl_sheet: str = "M-PL", aralik_siniri: int = 5000) -> dict:
    """YANLIŞLANDI – RAPORLARDA KULLANILMAZ (gece otomasyonu Tur 3, K-G12): gerçek pakette dinamik izi kapsamadı (OFFSET yaygın).
    Yalnız inceleme aracı olarak durur; hiçbir komut ya da rapor çağırmaz (test bunu sınar).
    Statik başvuru kapanışı (bütün IF dalları dahil üst küme): hedef hücreden formül metinlerindeki başvurularla geriye.
    Tanımlı adlar alanlarına açılır; tam kolon başvuruları (A:A) ve dinamik başvurular (OFFSET/INDIRECT) açılamaz, sayılır.
    Döner: {"hucreler": {(sayfa, hücre)}, "dis": {(kitap no, sayfa, hücre)}, "acilamayan": sayaç}."""
    S = ma["sayfalar"]
    adlar = ma.get("adlar") or {}
    satir = next((l["row"] for l in ma.get("lines", []) if l["label"] == etiket), None)
    if satir is None:
        return {"hucreler": set(), "dis": set(), "acilamayan": {}, "tam": False}
    hedef = (pl_sheet, f"{ma['kolon']}{satir}")
    gor, dis, acilamayan = set(), set(), {"tam_kolon": 0, "dinamik": 0, "buyuk_aralik": 0}
    yapis_kopya = {}                                   # döngü: yapıştırma hücresinden kopya hücresine atla (dinamik izdeki gibi)
    for kopya, yapis in ma.get("ciftler") or []:
        (cs, cc), (ps, pc) = _alan(adlar[kopya]), _alan(adlar[yapis])
        yapis_kopya.update({(ps, b): (cs, a) for a, b in zip(cc, pc)})
    kuyruk = [hedef]
    while kuyruk:
        k = kuyruk.pop()
        if k in gor:
            continue
        gor.add(k)
        if k in yapis_kopya:
            kuyruk.append(yapis_kopya[k])
        sh, ref = k
        f = S.get(sh, {}).get(ref, (None, None))[0]
        if not (isinstance(f, str) and f.startswith("=")):
            continue
        metin = re.sub(r'"[^"]*"', '""', f[1:])
        if re.search(r"\b(OFFSET|INDIRECT)\(", metin):
            acilamayan["dinamik"] += 1
        if re.search(r"(?<![A-Z0-9$])\$?[A-Z]{1,3}:\$?[A-Z]{1,3}(?![\w(])", metin):
            acilamayan["tam_kolon"] += 1
        for ad, alan in adlar.items():
            if re.search(rf"(?<![\w.]){re.escape(ad)}(?![\w(])", metin):
                try:
                    ash, acells = _alan(alan)
                except Exception:
                    continue
                kuyruk += [(ash, c) for c in acells[:aralik_siniri]]
        for m in _REF.finditer(metin):
            kit, q, u, r = m.groups()
            hsh = (q.replace("''", "'") if q else (u.strip() if u else sh))
            mk = re.match(r"\[(\d+)\](.*)$", hsh)
            if mk:                                   # '[n]Sayfa'!A1 – tırnak içinde dış kitap
                kit, hsh = f"[{mk.group(1)}]", mk.group(2)
            hucreler = _hucreler(r.replace("$", ""))
            if len(hucreler) > aralik_siniri:
                acilamayan["buyuk_aralik"] += 1
                hucreler = hucreler[:aralik_siniri]
            if kit:
                n = int(kit[1:-1])
                dis |= {(n, hsh, c) for c in hucreler}
            else:
                kuyruk += [(hsh, c) for c in hucreler]
    # üst küme ancak açılamayan başvuru yoksa iddia edilebilir (STAR Tur 3): yoksa rapor "eksik" işaretlidir
    return {"hucreler": gor, "dis": dis, "acilamayan": acilamayan, "tam": not any(acilamayan.values())}

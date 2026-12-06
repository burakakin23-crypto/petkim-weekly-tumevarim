"""Girdi envanteri: koşu ayının EBITDA'sının dayandığı yaprak değerler ve nereden geldikleri.

Amaç (gece otomasyonu, 06.12.2026): model verilmediğinde hangi değerlerin girdilerden geleceğini, hangilerinin
ekipten istenmesi gerektiğini bilmek. EBITDA zinciri (`etki.py`) içindeki her model hücresi sınıflanır:

- girdi:            model hücresi pakette gelen bir girdi dosyasına bağlı (dosya, sayfa, hücre bilinir)
- paket_disi:       formül pakette olmayan bir dış kitaba başvuruyor (önbellek değeri okundu)
- elle:             formülsüz sayı (elle yazılmış), koşu ayı ya da forecast kolonunda ya da kolonsuz
- gerceklesen:      formülsüz sayı, Actual (gerçekleşen) ay kolonunda – önceki dönemlerden gelen değer
- formul_sabiti:    formül hesaplanıyor ama içinde elle yazılmış sayı var (ör. =A1*sabit)
- etiket:           metin (arama anahtarı, ad); değer taşımaz
Formüllü ve sabitsiz hücreler yaprak değildir (hesaplanır). Döngü yapıştırma hücreleri hesaplanır sayılır.
Rakam üretmez: yalnız konum, satır etiketi ve sınıf.
"""
from __future__ import annotations

import re
from collections import Counter

from ..model_kod.hesapci import col2n

_SAYI = re.compile(r"(?<![A-Za-z_$:!\d.])(\d+\.?\d*(?:[eE][+-]?\d+)?)(?![\d(:A-Za-z_!])")
_TIRNAK = re.compile(r'"[^"]*"')
_DIS = re.compile(r"\[\d+\]")


def _formul_sabitleri(f: str) -> list[str]:
    """Formüldeki elle yazılmış sayılar (hücre başvurusu, sayfa adı ve metin dışı). 0 ve 1 sayılmaz (yapısal)."""
    g = _TIRNAK.sub('""', f)
    g = re.sub(r"'[^']*'!", "", g)                 # tırnaklı sayfa adı
    g = re.sub(r"\$?[A-Z]{1,3}\$?\d+", "", g)      # hücre başvuruları
    return [x for x in _SAYI.findall(g) if float(x) not in (0.0, 1.0)]


def _baslik(cells: dict) -> tuple[dict, dict]:
    """Sayfanın 'Period type' satırı (kolon → tür) ve ilk satırlarındaki etiketler."""
    tur = {}
    for ref, (_f, v) in cells.items():
        m = re.match(r"([A-Z]+)(\d+)$", ref)
        if m and int(m.group(2)) <= 10 and isinstance(v, str) and v.strip() == "Period type":
            r = m.group(2)
            for ref2, (_f2, v2) in cells.items():
                m2 = re.match(r"([A-Z]+)(\d+)$", ref2)
                if m2 and m2.group(2) == r and isinstance(v2, str):
                    tur[m2.group(1)] = v2.strip()
            break
    return tur, {}


def _satir_etiketi(cells: dict, satir: int, kolon: int) -> str:
    for c in range(1, min(kolon, 10)):
        from ..model_kod.hesapci import n2col
        v = cells.get(f"{n2col(c)}{satir}", (None, None))[1]
        if isinstance(v, str) and len(v.strip()) > 2:
            return v.strip()
    return ""


def envanter(ma: dict, zincir: set) -> list[dict]:
    """EBITDA zincirindeki model hücrelerinin yaprak sınıfları. ma: py_motor sonucu; zincir: etki.ebitda_zinciri."""
    S = ma["sayfalar"]
    model = ma.get("model_adi", "")
    kaynak = ma.get("kaynak") or {}
    yapis = set()
    from .py_motor import _alan
    adlar = ma.get("adlar") or {}
    for _k, p in ma.get("ciftler") or []:
        ps, pc = _alan(adlar[p])
        yapis |= {(ps, x) for x in pc}
    turler = {sh: _baslik(cells)[0] for sh, cells in S.items()}
    out = []
    for dosya, sh, ref in sorted(zincir):
        if dosya != model:
            continue
        cells = S.get(sh, {})
        f, v = cells.get(ref, (None, None))
        m = re.match(r"([A-Z]+)(\d+)$", ref)
        if not m:
            continue
        kol, sat = m.group(1), int(m.group(2))
        if (sh, ref) in kaynak:
            sinif, yer = "girdi", "!".join(kaynak[(sh, ref)])
        elif (sh, ref) in yapis:
            continue
        elif isinstance(f, str) and f.startswith("="):
            if _DIS.search(f) and not any((sh, ref) == k for k in kaynak):
                sinif, yer = "paket_disi", ""
            elif _formul_sabitleri(f[1:]):
                sinif, yer = "formul_sabiti", ""
            else:
                continue
        elif isinstance(v, bool) or v is None:
            continue
        elif isinstance(v, (int, float)):
            sinif = "gerceklesen" if turler.get(sh, {}).get(kol) == "Actual" else "elle"
            yer = ""
        elif isinstance(v, str):
            sinif, yer = "etiket", ""
        else:
            continue
        out.append({"sinif": sinif, "sayfa": sh, "hucre": ref, "etiket": _satir_etiketi(cells, sat, col2n(kol)),
                    "kolon_turu": turler.get(sh, {}).get(kol, ""), "kaynak": yer})
    return out


def ozet(liste: list[dict]) -> dict:
    """Rakamsız sayım: sınıf başına ve (sınıf, sayfa) başına."""
    return {"sinif": dict(Counter(x["sinif"] for x in liste)),
            "sinif_sayfa": {f"{a} | {b}": n for (a, b), n in Counter((x["sinif"], x["sayfa"]) for x in liste).most_common()}}

"""Girdi envanteri: koşu ayının EBITDA'sının dayandığı yaprak değerler ve nereden geldikleri.

Amaç (gece otomasyonu, 06.12.2026): model verilmediğinde hangi değerlerin girdilerden geleceğini, hangilerinin
ekipten istenmesi gerektiğini bilmek. EBITDA zinciri (`etki.py`) içindeki her model hücresi sınıflanır:

- girdi:            model hücresi pakette gelen bir girdi dosyasına bağlı (dosya, sayfa, hücre bilinir)
- paket_disi:       formül pakette olmayan bir dış kitaba başvuruyor (önbellek değeri okundu)
- elle:             formülsüz sayı (elle yazılmış), koşu ayı ya da forecast kolonunda ya da kolonsuz
- gerceklesen:      formülsüz sayı, Actual (gerçekleşen) ay kolonunda – önceki dönemlerden gelen değer
- karma:            formül paketteki bir girdi kitabına başvuruyor ama tek hücrelik bağlantı değil (bağlantı + işlem)
- formul_sabiti:    formül hesaplanıyor ama içinde elle yazılmış sayı var (ör. =A1*sabit); desenine göre gruplanır
- bos_tek:          zincirde TEK hücre olarak okunan boş hücre (gerçek soru: boş mu, sıfır mı, eksik mi)
- bos_aralik:       yalnız aralık taramasında okunan boş hücre (yapısal boşluk)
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


def desen(f: str, kolon: int, satir: int) -> str:
    """Formülün göreli (R1C1 benzeri) deseni: aynı desen başka hücrelerde de olsa tek grup sayılır."""
    def rep(mo):
        cd, c, rd, r = mo.groups()
        cc = f"C{col2n(c)}" if cd else f"C[{col2n(c) - kolon}]"
        rr = f"R{r}" if rd else f"R[{int(r) - satir}]"
        return rr + cc
    return re.sub(r"(\$?)([A-Z]{1,3})(\$?)(\d+)(?![\d(])", rep, f)


def basliksiz_sayfalar(ma: dict, liste: list[dict]) -> list[str]:
    """Zincirde yaprağı olan ama 'Period type' başlığı bulunamayan sayfalar (gerçekleşen ayrımı yapılamadı)."""
    S = ma["sayfalar"]
    return sorted({x["sayfa"] for x in liste if not _baslik(S.get(x["sayfa"], {}))[0]})


def ikinci_kat(liste: list[dict], kitaplar: dict, paket_disi_kitap: dict | None = None) -> None:
    """'girdi' sınıfındaki yaprağın kaynak hücresi kendi kitabında ne: elle / formul / dis_baglanti / bos.
    kitaplar: dosya adı → {sayfa: {hücre: (formül, değer)}} (okunmuş girdi kitapları). Yerinde 'kaynak_turu' ekler.
    paket_disi_kitap: dosya adı → paket dışı dış kitap numaraları (üçüncü kat); bunlara bağlı kaynak 'paket_disi' olur."""
    for x in liste:
        if x["sinif"] != "girdi" or not x.get("kaynak"):
            continue
        d, sh, ref = x["kaynak"].split("!", 2)
        f, v = kitaplar.get(d, {}).get(sh, {}).get(ref, (None, None))
        if isinstance(f, str) and f.startswith("="):
            nos = {int(n) for n in re.findall(r"\[(\d+)\]", f)}
            if nos and paket_disi_kitap is not None and nos & set(paket_disi_kitap.get(d, ())):
                x["kaynak_turu"] = "paket_disi"
            else:
                x["kaynak_turu"] = "dis_baglanti" if nos or "[" in f else "formul"
        elif v is None:
            x["kaynak_turu"] = "bos"
        else:
            x["kaynak_turu"] = "elle"


def envanter(ma: dict, zincir: set, tek: set | None = None) -> list[dict]:
    """EBITDA zincirindeki model hücrelerinin yaprak sınıfları. ma: py_motor sonucu; zincir: etki.ebitda_zinciri;
    tek: tek hücre olarak okunan (sayfa, hücre) kümesi (verilmezse boş hücreler 'bos_tek' sayılır, ayrım yapılmaz)."""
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
    kitap = ma.get("kitap") or {}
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
            dis = [int(x) for x in re.findall(r"\[(\d+)\]", f)]
            if dis and any(n not in kitap for n in dis):
                sinif, yer = "paket_disi", ""
            elif dis:
                sinif, yer = "karma", ", ".join(sorted({kitap[n] for n in dis}))
            elif _formul_sabitleri(f[1:]):
                sinif, yer = "formul_sabiti", desen(f, col2n(kol), sat)
            else:
                continue
        elif v is None and f is None:
            sinif, yer = ("bos_tek" if tek is None or (sh, ref) in tek else "bos_aralik"), ""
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
            "kaynak_turu": dict(Counter(x.get("kaynak_turu", "?") for x in liste if x["sinif"] == "girdi")),
            "formul_sabiti_desen": len({(x["sayfa"], x["kaynak"]) for x in liste if x["sinif"] == "formul_sabiti"}),
            "sinif_sayfa": {f"{a} | {b}": n for (a, b), n in Counter((x["sinif"], x["sayfa"]) for x in liste).most_common()}}

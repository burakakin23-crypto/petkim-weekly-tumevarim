"""Elle bloklarla Motor A kontrolü (gece denemesi; hakem değil, onun ön adımı).

Python yolunun hesapladığı model hücreleri, modelin formülleri kullanılmadan elle kurulan bloklarla karşılaştırılır:
blok 4 (M-CP kalemleri), üretimden satış maliyeti, duruş tüketimi, bakım duruş gideri. Çıktı yalnız sayımdır.
"""
from __future__ import annotations

import re

from . import blok4, durus


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def _esit(a, b, goreli=1e-6):
    return abs(a - b) <= goreli * max(1.0, abs(b))


def kontrol(h, S: dict, K: str, tol: float = 1e-3) -> list[dict]:
    """tol: döngü kalemleri için mutlak tolerans – modelin kendi yakınsama toleransı (Motor A döngüyü bununla kapatır)."""
    out = []
    g = blok4.okuyucu_girdileri(h, S, K)
    pcu, x, tur, bl = blok4.coz(g)
    CP = S["M-CP"]
    lab = lambda D, r: " ".join(str(D.get(f"D{r}", (None, ""))[1] or "").split())
    kop = {}
    # kopya alanı: aynı adın İLK formüllü satırı (aşağıdaki kontrol satırları aynı adı taşır)
    for r in sorted(int(k[len(K):]) for k, (f, _v) in CP.items() if re.fullmatch(rf"{K}\d+", k) and isinstance(f, str)):
        a = lab(CP, r)
        if a in x and a not in kop:
            kop[a] = _num(h.cell("M-CP", f"{K}{r}"))
    e = sum(1 for a, v in kop.items() if abs(x[a] - v) <= tol)
    out.append({"blok": "Üretim maliyeti döngüsü (M-CP kalemleri)", "toplam": len(kop), "esit": e,
                "not": bl or f"{tur} tur; tolerans modelinki", "bulgular": g.bulgular})
    # üretimden satış maliyeti
    OC, PL = S["M- OC"], S["M-PL"]
    q = {}
    for k, (f, v) in OC.items():
        m = re.fullmatch(r"D(\d+)", k)
        if m and isinstance(v, str):
            mq = re.fullmatch(r"(.+?) (?:Domestic|Export) - Sales Quantity", " ".join(v.split()))
            if mq:
                q[mq.group(1)] = q.get(mq.group(1), 0.0) + _num(h.cell("M- OC", f"{K}{m.group(1)}"))
    rows = {lab(PL, int(k[1:])): int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k)}
    tg = sorted(int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k) and lab(PL, int(k[1:])) == "Trade Goods")
    son = rows.get("Total Sales", 0)
    n = es = 0
    for k in PL:
        m = re.fullmatch(r"D(\d+)", k)
        if not m:
            continue
        r = int(m.group(1))
        l = lab(PL, r)
        if son < r < (tg[1] if len(tg) > 1 else 10 ** 6) and l.endswith(" - Cost of Sales"):
            a = l[: -len(" - Cost of Sales")]
            u = blok4.stok_fiyati(a, g, pcu)
            n += 1
            es += _esit(-q.get(a, 0.0) * (u or 0.0), _num(h.cell("M-PL", f"{K}{r}")))
    out.append({"blok": "Üretimden satış maliyeti (M-PL)", "toplam": n, "esit": es, "not": "", "bulgular": []})
    if "M-Idle T & Maintanance S" in S:
        L = durus.duruslar(h, S, K, g, pcu)
        for b, ad in (("durus_tuketimi", "Duruş tüketimi"), ("bakim", "Bakım duruş gideri")):
            sec = [(e_, m_) for bb, _t, e_, m_ in L if bb == b]
            out.append({"blok": ad, "toplam": len(sec), "esit": sum(1 for e_, m_ in sec if _esit(e_, m_)), "not": "", "bulgular": []})
    return out

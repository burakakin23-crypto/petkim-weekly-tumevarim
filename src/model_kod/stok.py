"""Blok 2 – ürün / hammadde stok blokları (model sayfası M-Inv, bölüm 2.x).

Her blok aynı yapıdadır: açılış (miktar, değer), üretim, alım, tüketim, satış;
birim maliyet = (açılış değeri + üretim değeri + alım değeri) / (açılış + üretim + alım),
payda 0 ise 0; tüketim ve satış bu birim maliyetle değerlenir; kapanış sonraki aya devreder.
Girdiler (miktarlar, üretim ve alım birim maliyetleri) blok dışından gelir.
"""
from __future__ import annotations

from dataclasses import dataclass

# Başlık satırına göre göreli satırlar (M-Inv bölüm 2.x yapısı)
OFS = {"open": 5, "bop": 9, "prod": 10, "purch": 11, "cons": 12, "sales": 13, "eop": 14,
       "uc_prod": 18, "uc_purch": 19, "uc": 20,
       "v_bop": 24, "v_prod": 25, "v_purch": 26, "v_cons": 27, "v_sales": 28, "v_eop": 29}


@dataclass
class Ay:
    bop_qty: float
    bop_value: float
    unit_cost: float
    cons_value: float
    sales_value: float
    eop_qty: float
    eop_value: float


def hesapla(opening: tuple[float, float], aylar: list[dict], utility: bool = False) -> list[Ay]:
    """aylar: her ay için prod, purch, cons, sales, uc_prod, uc_purch.

    utility=True: modelin utility bloklarındaki kural – kapanış artıysa 0'a çekilir,
    eksi kalırsa olduğu gibi devreder (miktar ve değer ayrı ayrı).
    """
    q, v = opening
    out = []
    for a in aylar:
        giris_q = q + a["prod"] + a["purch"]
        giris_v = v + a["uc_prod"] * a["prod"] + a["uc_purch"] * a["purch"]
        uc = giris_v / giris_q if giris_q else 0.0
        cv, sv = uc * a["cons"], uc * a["sales"]
        eq = giris_q - a["cons"] - a["sales"]
        ev = giris_v - cv - sv
        if utility:
            eq = min(eq, 0.0)
            ev = min(ev, 0.0)
        out.append(Ay(q, v, uc, cv, sv, eq, ev))
        q, v = eq, ev
    return out

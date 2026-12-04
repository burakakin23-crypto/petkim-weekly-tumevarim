"""Blok 1 – Ticari ürünler (ana model: 'M-Traded G.Inputs', 'M-Traded G.Calc', 'M-Traded G.Inv').

Modelde okunan kural (04.12.2026, ekip teyidi yok):
- Açılış (BoP): forecast başlangıç ayında stok girdisinden ('Traded G.Inv Inputs': miktar ve değer),
  sonraki aylarda bir önceki ayın kapanışı.
- Birim maliyet = (açılış değeri + alış değeri) / (açılış miktarı + alış miktarı); payda sıfırsa sıfır
  ('… Sales Cost per Unit' = IFERROR(SUM(BoP değer, alış değer) / SUM(BoP miktar, alış miktar), 0)).
- Alış değeri = alış miktarı × alış fiyatı. Satış miktarı = yurt içi + ihracat.
- Satış maliyeti = birim maliyet × satış miktarı. Gelir = kanal miktarı × kanal fiyatı.
- Kapanış = açılış + alış − satış (miktar ve değer). Brüt kâr = gelir − satış maliyeti.
Not: CLAUDE.md "Ticari ürünler stoksuzdur" der; model ise stok tutuyor. Hangisinin geçerli olduğu kullanıcıya
sorulur (docs/gece_tartismasi.md, kritik konular). Bu blok modeli aynalar.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SUFFIX = {
    "purchase_qty": " Purchase Quantity",
    "purchase_price": " Purchase Price",
    "dom_qty": " Domestic - Sales Quantity",
    "exp_qty": " Export - Sales Quantity",
    "dom_price": " Domestic Sales - Unit Price",
    "exp_price": " Export Sales - Unit Price",
}


@dataclass
class Month:
    purchase_qty: float = 0.0
    purchase_price: float = 0.0
    dom_qty: float = 0.0
    exp_qty: float = 0.0
    dom_price: float = 0.0
    exp_price: float = 0.0


@dataclass
class Result:
    bop_qty: float
    bop_value: float
    unit_cost: float
    sales_qty: float
    revenue_dom: float
    revenue_exp: float
    cogs: float
    eop_qty: float
    eop_value: float

    @property
    def revenue(self) -> float:
        return self.revenue_dom + self.revenue_exp

    @property
    def gross_profit(self) -> float:
        return self.revenue - self.cogs


def _num(v) -> float:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def norm(label: str) -> str:
    """Etiketteki fazla boşluklar tek boşluğa indirilir (modelde aynı ürün farklı boşlukla yazılabiliyor)."""
    return " ".join(label.split())


def read_inputs(cells: dict, columns: list[str], label_col: str = "D") -> dict[str, dict[str, Month]]:
    """cells: {hücre: (formül, değer)}. Ürünler '<ad> Purchase Quantity' etiketlerinden bulunur (adres ezberlenmez)."""
    labels = {}
    for ref, (_, v) in cells.items():
        m = re.fullmatch(rf"{label_col}(\d+)", ref)
        if m and isinstance(v, str):
            labels[norm(v)] = int(m.group(1))
    products = [l[: -len(SUFFIX["purchase_qty"])] for l in labels if l.endswith(SUFFIX["purchase_qty"])]
    out: dict[str, dict[str, Month]] = {}
    for p in products:
        out[p] = {}
        for col in columns:
            m = Month()
            for key, suf in SUFFIX.items():
                row = labels.get(p + suf)
                if row is not None:
                    setattr(m, key, _num(cells.get(f"{col}{row}", (None, None))[1]))
            out[p][col] = m
    return out


def compute(months: dict[str, Month], columns: list[str], opening: tuple[float, float]) -> dict[str, Result]:
    """columns: forecast başlangıç ayından itibaren sıralı aylar; opening: (miktar, değer)."""
    out = {}
    bop_q, bop_v = opening
    for col in columns:
        m = months[col]
        pv = m.purchase_qty * m.purchase_price
        den = bop_q + m.purchase_qty
        unit = (bop_v + pv) / den if den else 0.0
        sales = m.dom_qty + m.exp_qty
        cogs = unit * sales
        eop_q, eop_v = bop_q + m.purchase_qty - sales, bop_v + pv - cogs
        out[col] = Result(bop_q, bop_v, unit, sales, m.dom_qty * m.dom_price, m.exp_qty * m.exp_price, cogs, eop_q, eop_v)
        bop_q, bop_v = eop_q, eop_v
    return out

"""Ticari ürün bloğu testleri; değerler uydurmadır."""
import pytest

from src.model_kod import ticari


def cells():
    rows = {21: "Ürün X Purchase Quantity", 22: "Ürün X Purchase Price", 26: "Ürün X Domestic - Sales Quantity",
            27: "Ürün X Export - Sales Quantity", 29: "Ürün X Domestic Sales - Unit Price", 30: "Ürün X Export Sales - Unit Price",
            40: "Başka satır"}
    c = {f"D{r}": (None, t) for r, t in rows.items()}
    vals = {"U": {21: 10, 22: 5, 26: 6, 27: 2, 29: 9, 30: 8}, "V": {21: 4, 22: 7, 26: 3, 27: 0, 29: 9, 30: 8}}
    for col, d in vals.items():
        for r, v in d.items():
            c[f"{col}{r}"] = (None, float(v))
    return c


def test_read_inputs_by_label():
    p = ticari.read_inputs(cells(), ["U", "V"])
    assert list(p) == ["Ürün X"]
    assert p["Ürün X"]["U"].purchase_qty == 10 and p["Ürün X"]["V"].dom_price == 9


def test_compute_wac_and_roll():
    p = ticari.read_inputs(cells(), ["U", "V"])["Ürün X"]
    r = ticari.compute(p, ["U", "V"], (2.0, 6.0))
    u, v = r["U"], r["V"]
    assert u.unit_cost == pytest.approx((6 + 50) / 12)
    assert u.cogs == pytest.approx(u.unit_cost * 8) and u.revenue == pytest.approx(6 * 9 + 2 * 8)
    assert (u.eop_qty, u.eop_value) == pytest.approx((4, 56 - u.cogs))
    assert (v.bop_qty, v.bop_value) == pytest.approx((u.eop_qty, u.eop_value))
    assert v.unit_cost == pytest.approx((u.eop_value + 28) / 8)


def test_zero_denominator_gives_zero_cost():
    p = {"U": ticari.Month(dom_qty=1, dom_price=3)}
    r = ticari.compute(p, ["U"], (0.0, 0.0))["U"]
    assert r.unit_cost == 0 and r.cogs == 0 and r.revenue == 3 and r.eop_qty == -1


def test_label_spacing_is_normalised():
    c = cells()
    c["D21"] = (None, "Ürün  X  Purchase Quantity")
    assert ticari.norm("  Ürün  X ") == "Ürün X"
    assert ticari.read_inputs(c, ["U"])["Ürün X"]["U"].purchase_qty == 10

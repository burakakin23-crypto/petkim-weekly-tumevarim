"""Ticari blok dikey dilimi – etiketli okuyucu ve mutabakat (sentetik)."""
from src.model_kod import okuyucu_ticari as ot, ticari


def _hucreler(fiyat):
    return {"D3": (None, "LDPE Purchase Quantity"), "D4": (None, "LDPE  Purchase Price"),
            "D5": (None, "LDPE Domestic - Sales Quantity"), "V3": (None, 10.0), "V4": (None, fiyat), "V5": (None, 4.0)}


def test_etiketli_okuyucu_kaynak_ve_mutabakat():
    g, k = ot.etiketli_oku(_hucreler(2.0), ["V"], "alt.xlsx", "M-Traded G.Inputs")
    assert g["LDPE"]["V"].purchase_price == 2.0
    assert k[("LDPE", "V", "purchase_price")] == ("alt.xlsx", "M-Traded G.Inputs", "V4", "LDPE Purchase Price")
    m = ot.mutabakat(g, ticari.read_inputs(_hucreler(2.0), ["V"]))
    assert m["esit"] == m["toplam"] == 6 and not m["farkli"]
    m = ot.mutabakat(g, ticari.read_inputs(_hucreler(2.5), ["V"]))
    assert m["farkli"] == [("LDPE", "V", "purchase_price")]
    assert ot.mutabakat(g, {})["eksik_urun"] == ["LDPE"]

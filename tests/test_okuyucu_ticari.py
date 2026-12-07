"""Ticari blok dikey dilimi – etiketli okuyucu ve mutabakat (sentetik)."""
from src.model_kod import okuyucu_ticari as ot, ticari


def _hucreler(fiyat):
    return {"D3": (None, "LDPE Purchase Quantity"), "D4": (None, "LDPE  Purchase Price"),
            "D5": (None, "LDPE Domestic - Sales Quantity"), "V3": (None, 10.0), "V4": (None, fiyat), "V5": (None, 4.0)}


def test_etiketli_okuyucu_kaynak_ve_mutabakat():
    g, k, b = ot.etiketli_oku(_hucreler(2.0), ["V"], "alt.xlsx", "M-Traded G.Inputs")
    assert ("LDPE", "exp_qty") in b["varsayilan"] and b["belirsiz"] == []          # eksik etiket sessiz sıfır değil
    assert g["LDPE"]["V"].purchase_price == 2.0
    assert k[("LDPE", "V", "purchase_price")] == ("alt.xlsx", "M-Traded G.Inputs", "V4", "LDPE Purchase Price")
    m = ot.mutabakat(g, ticari.read_inputs(_hucreler(2.0), ["V"]))
    assert m["esit"] == m["toplam"] == 6 and not m["farkli"]
    m = ot.mutabakat(g, ticari.read_inputs(_hucreler(2.5), ["V"]))
    assert m["farkli"] == [("LDPE", "V", "purchase_price")]
    assert ot.mutabakat(g, {})["eksik_urun"] == ["LDPE"]


def test_cift_etiket_belirsiz_ve_kolon_kendi_basligindan():
    import datetime as dt
    c = _hucreler(2.0)
    c["D9"] = (None, "LDPE Purchase Price")
    assert ot.etiketli_oku(c, ["V"], "a", "s")[2]["belirsiz"] == ["LDPE Purchase Price"]
    c = {"H6": (None, "End of period"), "W6": (None, dt.datetime(2031, 4, 30)), "X6": (None, dt.datetime(2031, 5, 31))}
    assert ot.ay_kolonlari(c, 2031, 4, 5) == (["W", "X"], [])        # kolon harfi modelden değil kaynağın başlığından
    assert ot.ay_kolonlari(c, 2031, 4, 6) == (["W", "X"], [6])

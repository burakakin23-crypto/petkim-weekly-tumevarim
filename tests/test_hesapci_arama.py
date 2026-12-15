"""VLOOKUP / HLOOKUP, hata sabiti ve dış aralıkta INDEX – testler kendi küçük verisini üretir."""
from src.model_kod.hesapci import Hesapci, XErr


def _h(cells, dis=None):
    h = Hesapci({"S": cells}, hesaplanan=["S"])
    if dis is not None:
        h.dis_deger = lambda n, sh, c: dis.get((n, sh, c.replace("$", "")))
    return h


TABLO = {"A1": (None, "a"), "B1": (None, 10.0), "A2": (None, "b"), "B2": (None, 20.0), "A3": (None, "c"), "B3": (None, 30.0),
         "D1": (None, 1.0), "E1": (None, 5.0), "F1": (None, 9.0), "D2": (None, 100.0), "E2": (None, 500.0), "F2": (None, 900.0)}


def test_vlookup_tam_ve_yaklasik():
    c = dict(TABLO, **{"H1": ('=VLOOKUP("b",A1:B3,2,0)', None), "H2": ('=VLOOKUP("z",A1:B3,2,FALSE)', None),
                       "H3": ("=HLOOKUP(5,D1:F2,2,0)", None), "H4": ("=HLOOKUP(6,D1:F2,2)", None),
                       "H5": ('=IFERROR(VLOOKUP("z",A1:B3,2,0),-1)', None), "H6": ('=VLOOKUP("a",A1:B3,3,0)', None)})
    h = _h(c)
    assert h.cell("S", "H1") == 20.0
    assert isinstance(h.cell("S", "H2"), XErr) and str(h.cell("S", "H2")) == "#N/A"
    assert h.cell("S", "H3") == 500.0 and h.cell("S", "H4") == 500.0          # yaklaşık: 6'dan küçük son başlık 5
    assert h.cell("S", "H5") == -1.0
    assert str(h.cell("S", "H6")) == "#REF!"


def test_hata_sabiti_ve_dis_aralikta_index():
    c = {"A1": ("=#REF!+1", None), "A2": ("=IFERROR('Eski'!#REF!,7)", None),
         "A3": ("=INDEX('[3]K'!B1:B3,MATCH(\"y\",'[3]K'!A1:A3,0))", None), "A4": ("=VLOOKUP(\"y\",'[3]K'!A1:B3,2,0)", None)}
    dis = {(3, "K", "A1"): "x", (3, "K", "A2"): "y", (3, "K", "A3"): "z", (3, "K", "B1"): 1.0, (3, "K", "B2"): 2.0, (3, "K", "B3"): 3.0}
    h = _h(c, dis)
    assert str(h.cell("S", "A1")) == "#REF!" and h.cell("S", "A2") == 7.0
    assert h.cell("S", "A3") == 2.0 and h.cell("S", "A4") == 2.0

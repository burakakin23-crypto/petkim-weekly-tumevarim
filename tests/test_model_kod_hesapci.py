from src.model_kod.hesapci import Hesapci, XErr


def _h(cells, sabit=None):
    return Hesapci({"A": cells, "B": {"A1": (None, 7.0), "B1": ("='[3]X'!A1", 9.0)}}, ["A"], sabit)


def test_aritmetik_ve_baska_sayfa():
    h = _h({"A1": (None, 2.0), "A2": ("=A1*3+B!A1", None), "A3": ("=SUM(A1:A2)-1", None)})
    assert h.cell("A", "A2") == 13 and h.cell("A", "A3") == 14


def test_iferror_index_match_iserror():
    c = {"D1": (None, "x"), "D2": (None, "y"), "E1": (None, 1.0), "E2": (None, 5.0),
         "F1": ("=IFERROR(INDEX(E1:E2,MATCH(\"y\",D1:D2,0)),0)", None),
         "F2": ("=IFERROR(INDEX(E1:E2,MATCH(\"z\",D1:D2,0)),-1)", None),
         "F3": ("=IF(ISERROR(MATCH(\"z\",D1:D2,0)),0,1)", None),
         "F4": ("=IFERROR(E2/0,)", None)}
    h = _h(c)
    assert h.cell("A", "F1") == 5 and h.cell("A", "F2") == -1 and h.cell("A", "F3") == 0 and h.cell("A", "F4") == 0


def test_sumifs_birlestirme_ve_dis_baglanti():
    c = {"D1": (None, "p Sales"), "D2": (None, "q Sales"), "E1": (None, 4.0), "E2": (None, 6.0), "G1": (None, "p"),
         "F1": ("=SUMIFS(E1:E2,D1:D2,G1 & \" Sales\")", None), "F2": ("='[3]X'!A1", 9.0)}
    h = _h(c)
    assert h.cell("A", "F1") == 4 and h.cell("A", "F2") == 9.0


def test_sabitle():
    h = _h({"A1": (None, 2.0), "A2": ("=A1*2", None)}, {("A", "A1"): 10.0})
    assert h.cell("A", "A2") == 20


def test_hata_degeri():
    h = _h({"A1": ("=1/0", None)})
    assert isinstance(h.cell("A", "A1"), XErr)


def test_ppmt_ipmt():
    h = _h({"A1": ("=PPMT(0.1,1,1,1000)", None), "A2": ("=IPMT(0.1,1,1,1000)", None), "A3": ("=PMT(0,4,100)", None)})
    assert abs(h.cell("A", "A1") + 1000) < 1e-9 and abs(h.cell("A", "A2") + 100) < 1e-9 and h.cell("A", "A3") == -25

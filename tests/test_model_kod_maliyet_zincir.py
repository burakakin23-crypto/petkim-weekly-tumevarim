"""Üretim maliyeti zinciri – sentetik veri, gerçek rakam yok."""
import pytest

from src.model_kod.maliyet_cozucu import jacobi
from src.model_kod.maliyet_zincir import AyGirdi, coz_zincir

URUN = ["X", "Y"]
IC = {("X", "Y"): 2.0, ("Y", "X"): 3.0}


def _ay(ic=IC):
    return AyGirdi(dogrudan={"X": 30.0, "Y": 20.0}, ic_tuketim=ic, uretim={"X": 10.0, "Y": 5.0},
                   alim={"Y": (1.0, 4.0)}, dis_tuketim={"X": 1.0}, satis={"X": 4.0, "Y": 2.0})


def test_kapanis_sonraki_ayin_acilisi():
    r = coz_zincir(URUN, {"X": (2.0, 6.0)}, [_ay(), _ay()])
    for u in URUN:
        assert r[1].stok[u].bop_qty == pytest.approx(r[0].stok[u].eop_qty)
        assert r[1].stok[u].bop_value == pytest.approx(r[0].stok[u].eop_value)


def test_deger_korunumu():
    """Üretime giren iç ürün değeri = stoktan iç tüketimle çıkan değer; toplam değer dengesi."""
    acilis = {"X": (2.0, 6.0)}
    r = coz_zincir(URUN, acilis, [_ay()])[0]
    a = _ay()
    uretim_degeri = sum(r.birim_maliyet[u] * a.uretim[u] for u in URUN)
    assert uretim_degeri == pytest.approx(sum(a.dogrudan.values())
                                          + sum(q * r.fiyat[j] for (_, j), q in IC.items()))
    giris = 6.0 + uretim_degeri + 4.0
    cikis = sum(b.cons_value + b.sales_value + b.eop_value for b in r.stok.values())
    assert giris == pytest.approx(cikis)


def test_her_ay_makronun_yinelemesiyle_ayni():
    r = coz_zincir(URUN, {"X": (2.0, 6.0)}, [_ay(), _ay()])
    b = r[0].stok
    stok_giris = {"X": (b["X"].eop_qty, b["X"].eop_value, 0.0, 0.0),
                  "Y": (b["Y"].eop_qty, b["Y"].eop_value, 1.0, 4.0)}
    j, _ = jacobi(URUN, _ay().dogrudan, IC, _ay().uretim, stok_giris)
    assert all(r[1].birim_maliyet[u] == pytest.approx(j[u]) for u in URUN)


def test_utility_kapanis_kirpilir_ve_eksi_devreder():
    a = AyGirdi(dogrudan={"U": 10.0}, ic_tuketim={}, uretim={"U": 5.0}, satis={"U": 3.0})
    r = coz_zincir(["U"], {}, [a, a], utility={"U"})
    assert r[0].stok["U"].eop_qty == 0.0 and r[0].stok["U"].eop_value == 0.0
    b = AyGirdi(dogrudan={"U": 10.0}, ic_tuketim={}, uretim={"U": 5.0}, satis={"U": 7.0})
    r = coz_zincir(["U"], {}, [b, a], utility={"U"})
    assert r[0].stok["U"].eop_qty < 0 and r[1].stok["U"].bop_qty == r[0].stok["U"].eop_qty


def test_tekil_sistem_zinciri_durdurur():
    tekil = AyGirdi(dogrudan={"X": 1.0}, ic_tuketim={("X", "X"): 10.0}, uretim={"X": 10.0})
    r = coz_zincir(["X"], {}, [tekil, tekil])
    assert len(r) == 1 and r[0].blocker and r[0].blocker[0].startswith("ay 1:")

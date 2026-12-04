"""Doğrusal üretim maliyeti çözücüsü – sentetik veri, gerçek rakam yok."""
import pytest

from src.model_kod.maliyet_cozucu import coz, jacobi
from src.model_kod.stok import hesapla

URUN = ["X", "Y"]
DOG = {"X": 30.0, "Y": 20.0}
URET = {"X": 10.0, "Y": 5.0}
STOK = {"X": (2.0, 6.0, 0.0, 0.0), "Y": (0.0, 0.0, 1.0, 4.0)}
IC = {("X", "Y"): 2.0, ("Y", "X"): 3.0}


def _kalan(s, urunler, dog, ic, uret, stok):
    """Her ürün için: birim maliyet × üretim − (doğrudan + Σ iç tüketim × fiyat)."""
    return {i: s.birim_maliyet[i] * uret[i] - dog[i]
            - sum(q * s.fiyat[j] for (ii, j), q in ic.items() if ii == i) for i in urunler if uret.get(i)}


def test_iki_urunlu_cevrim_kapanir():
    s = coz(URUN, DOG, IC, URET, STOK)
    assert not s.blocker
    assert all(abs(v) < 1e-9 for v in _kalan(s, URUN, DOG, IC, URET, STOK).values())


def test_jacobi_limitiyle_ayni():
    s = coz(URUN, DOG, IC, URET, STOK)
    j, tur = jacobi(URUN, DOG, IC, URET, STOK)
    assert tur > 1
    assert all(abs(s.birim_maliyet[u] - j[u]) < 1e-9 for u in URUN)


def test_kendi_kendini_tuketme():
    ic = {("X", "X"): 1.0}
    s = coz(["X"], {"X": 30.0}, ic, {"X": 10.0}, {"X": (0.0, 0.0, 0.0, 0.0)})
    # x·10 = 30 + 1·x  →  x = 30/9
    assert s.birim_maliyet["X"] == pytest.approx(30 / 9)


def test_uretim_sifir_birim_maliyet_sifir():
    s = coz(URUN, DOG, IC, {"X": 0.0, "Y": 5.0}, STOK)
    assert s.birim_maliyet["X"] == 0.0


def test_tekil_sistem_blocker():
    # Ürün yalnız kendini tüketir ve stok girişi yok: x·1 = 0 + 1·x → tekil
    s = coz(["X"], {"X": 0.0}, {("X", "X"): 1.0}, {"X": 1.0}, {"X": (0.0, 0.0, 0.0, 0.0)})
    assert s.blocker and not s.birim_maliyet


def test_stok_blogu_ile_tutarli():
    s = coz(URUN, DOG, IC, URET, STOK)
    for u in URUN:
        bq, bv, aq, av = STOK[u]
        r = hesapla((bq, bv), [{"prod": URET[u], "purch": aq, "cons": 0.0, "sales": 0.0,
                                 "uc_prod": s.birim_maliyet[u], "uc_purch": av / aq if aq else 0.0}])
        assert r[0].unit_cost == pytest.approx(s.fiyat[u])


def test_bilinmeyen_urun_hata():
    with pytest.raises(KeyError):
        coz(["X"], {"X": 1.0}, {("X", "Z"): 1.0}, {"X": 1.0}, {})

from src.engine_a import dogrusal, py_motor


def _kitap():
    # x1 = 0.5·x2 + 3, x2 = 0.25·x1 + 1
    return {"X": {"A1": (None, 0.0), "A2": (None, 0.0), "B1": ("=0.5*A2+3", 0.0), "B2": ("=0.25*A1+1", 0.0)}}


ADLAR = {"p_copy_area_m": "X!$B$1:$B$2", "p_paste_area_m": "X!$A$1:$A$2"}


def test_katsayi_ve_cozum_makroyla_ayni():
    A, b, pc, cc, sapma = dogrusal.katsayilar(_kitap(), set(), ADLAR, "p_copy_area_m", "p_paste_area_m")
    assert abs(A[0, 1] - 0.5) < 1e-12 and abs(A[1, 0] - 0.25) < 1e-12 and list(b) == [3.0, 1.0] and sapma < 1e-12
    x, hata = dogrusal.coz(A, b)
    h, acik, tur, neden = py_motor.yakinsat(_kitap(), set(), ADLAR, [("p_copy_area_m", "p_paste_area_m")], {}, 1e-12, 500, 3)
    assert hata is None and abs(x[0] - h.cell("X", "B1")) < 1e-9 and abs(x[1] - h.cell("X", "B2")) < 1e-9


def test_iraksayan_blocker():
    import numpy as np
    x, hata = dogrusal.coz(np.array([[1.5]]), np.array([1.0]))
    assert x is None and "spektral" in hata

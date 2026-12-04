from src.engine_a import py_motor


def _sayfa():
    return {"X": {"A1": (None, 0.0), "B1": ("=A1*0.5+1", 0.0), "C1": (None, 0.001)}}


ADLAR = {"x_copy_m": "'X'!$B$1:$B$1", "x_paste_m": "'X'!$A$1:$A$1", "Tolerance": "X!$C$1"}


def test_dongu_makro_gibi_kapanir():
    h, acik, tur, neden = py_motor.yakinsat(_sayfa(), set(), ADLAR, [("x_copy_m", "x_paste_m")], {}, 1e-9, 200, 3)
    assert neden == "kapandı" and acik == {"x_copy_m": 0}
    assert abs(h.cell("X", "B1") - 2.0) < 1e-6


def test_tur_siniri():
    h, acik, tur, neden = py_motor.yakinsat(_sayfa(), set(), ADLAR, [("x_copy_m", "x_paste_m")], {}, 1e-12, 3, 3)
    assert neden == "tur sınırı" and acik["x_copy_m"] == 1


def test_girdi_sabiti_ve_adlar():
    h = py_motor.hesapci_kur(_sayfa(), set(), ADLAR, {("X", "A1"): 4.0})
    assert h.cell("X", "B1") == 3.0 and h.adlar["Tolerance"] == 0.001

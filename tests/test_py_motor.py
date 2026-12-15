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
    assert h.cell("X", "B1") == 3.0 and py_motor.ad_degeri(h, "Tolerance") == 0.001


def test_istisna_blocker_olur(tmp_path):
    p = tmp_path / "bozuk.xlsx"
    p.write_bytes(b"zip degil")
    out = py_motor.run(p, 2030, 3)
    assert out["lines"] == [] and out["issues"][0].severity == "Blocker" and out["issues"][0].code == "py_istisna"


def test_tek_hucre_adi_hesaplanir():
    s = {"X": {"A1": (None, 2.0), "B1": ("=A1*3", 0.0), "C1": ("=Carpan+1", None)}}
    h = py_motor.hesapci_kur(s, set(), {"Carpan": "X!$B$1", "Dis": "[2]Y!$A$1"})
    assert h.cell("X", "C1") == 7.0 and py_motor.ad_degeri(h, "Carpan") == 6.0 and h.atlanan_adlar == ["Dis"]


def test_main_cikis_kodu_blocker(tmp_path, capsys):
    p = tmp_path / "bozuk.xlsx"
    p.write_bytes(b"zip degil")
    assert py_motor.main(["--model", str(p), "--year", "2030", "--month", "3"]) == 1
    assert "py_istisna" in capsys.readouterr().out


def test_duran_cift_kapanan_cifti_kesmez():
    # Y çifti salınır (hiç kapanmaz), X çifti yavaş kapanır: X'in kapanması beklenir, Y ilerlemiyor kalır.
    s = {"X": {"A1": (None, 0.0), "B1": ("=A1*0.9+1", 0.0), "A2": (None, 0.0), "B2": ("=1-A2", 0.0)}}
    adlar = {"x_copy_m": "'X'!$B$1:$B$1", "x_paste_m": "'X'!$A$1:$A$1",
             "y_copy_m": "'X'!$B$2:$B$2", "y_paste_m": "'X'!$A$2:$A$2"}
    h, acik, tur, neden = py_motor.yakinsat(s, set(), adlar, [("x_copy_m", "x_paste_m"), ("y_copy_m", "y_paste_m")],
                                            {}, 1e-6, 500, 3)
    assert acik["x_copy_m"] == 0 and acik["y_copy_m"] == 1 and neden == "ilerlemiyor"

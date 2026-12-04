"""Motor A testleri. Dosyalar testte üretilir; değerler uydurmadır."""
import shutil

import openpyxl
import pytest
from openpyxl.workbook.defined_name import DefinedName

from src import engine_a
from src.engine_a import loops, offset_fix


@pytest.mark.parametrize("src,want,n", [
    ("SUM(OFFSET(C1,,,,-2))", "SUM(OFFSET(C1,,(0)-(2)+1,,(2)))", 1),
    ("OFFSET(A1,,-1,,-MIN(B1,C1-1))", "OFFSET(A1,,(-1)-(MIN(B1,C1-1))+1,,(MIN(B1,C1-1)))", 1),
    ("OFFSET(A1,1,2)", "OFFSET(A1,1,2)", 0),
    ("OFFSET(A1,,,,3)", "OFFSET(A1,,,,3)", 0),
    ('IF(A1="a,b(",OFFSET(B1,,,,-C1),0)', 'IF(A1="a,b(",OFFSET(B1,,(0)-(C1)+1,,(C1)),0)', 1),
    ("OFFSET(OFFSET(A1,,,,-2),,,,-3)", "OFFSET(OFFSET(A1,,(0)-(2)+1,,(2)),,(0)-(3)+1,,(3))", 2),
])
def test_rewrite_formula(src, want, n):
    assert offset_fix.rewrite_formula(src) == (want, n)


def test_loop_pairs_from_names():
    names = dict.fromkeys(["x_copy_area_m", "x_paste_area_m", "y_copy_m", "y_paste_m",
                           "y_copy_a", "y_paste_a", "y_check_m", "Tolerance"], "")
    assert loops.loop_pairs(names, "m") == [("x_copy_area_m", "x_paste_area_m"), ("y_copy_m", "y_paste_m")]
    assert loops.loop_pairs(names, "a") == [("y_copy_a", "y_paste_a")]
    with pytest.raises(KeyError):
        loops.loop_pairs({"z_copy_m": ""}, "m")


def test_month_column_and_lines():
    import datetime as dt
    serial = lambda y, m: float((dt.date(y, m, 1) - engine_a._EPOCH).days)
    rows = [["", "Start of period", serial(2030, 1), serial(2030, 2)],
            ["", "Satış geliri", 5.0, 7.0], ["", "", 1.0, 2.0], ["", "Maliyet", -3.0, "x"]]
    found = engine_a.month_column(rows, "Start of period", 2030, 2)
    assert found == (0, 3) and engine_a.month_column(rows, "Start of period", 2031, 2) is None
    assert engine_a.pl_lines(rows, found[1], found[0]) == [{"row": 2, "label": "Satış geliri", "value": 7.0}]


def _model(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "M-PL"
    import datetime as dt
    ws["B1"], ws["C1"] = "Start of period", dt.date(2030, 3, 1)
    ws["B2"], ws["C2"] = "Birim maliyet", "=Hesap!B1"
    ws["B3"], ws["C3"] = "Üç aylık toplam", "=SUM(OFFSET(Hesap!F1,,,,-3))"
    h = wb.create_sheet("Hesap")
    h["A1"] = 0                      # yapıştırma alanı (elle değer)
    h["B1"] = "=10+A1/2"             # kopya alanı (hesaplanan); çözüm 20
    h["C1"] = 0.001
    for c, v in zip("DEF", (1, 2, 4)):
        h[f"{c}1"] = v
    for name, ref in [("z_paste_m", "Hesap!$A$1"), ("z_copy_m", "Hesap!$B$1"), ("Tolerance", "Hesap!$C$1")]:
        wb.defined_names[name] = DefinedName(name, attr_text=ref)
    wb.save(path)


def test_wrong_format_is_blocker(tmp_path):
    p = tmp_path / "model.xlsb"
    p.write_bytes(b"x")
    out = engine_a.run(p, 2030, 3)
    assert [i.code for i in out["issues"]] == ["model_bicimi"] and out["lines"] == []


@pytest.mark.skipif(shutil.which("soffice") is None, reason="hesap motoru yok")
def test_run_converges_and_reads_month(tmp_path):
    pytest.importorskip("uno")
    p = tmp_path / "model.xlsx"
    _model(p)
    out = engine_a.run(p, 2030, 3)
    codes = {i.code for i in out["issues"]}
    assert "dongu_kapanmadi" not in codes and "model_yakinsamamis" in codes and "offset_yeniden_yazildi" in codes
    lines = {l["label"]: l["value"] for l in out["lines"]}
    assert abs(lines["Birim maliyet"] - 20.0) < 0.01
    assert lines["Üç aylık toplam"] == 7.0
    assert out["pairs"] == 1 and out["rounds"] >= 1


@pytest.mark.skipif(shutil.which("soffice") is None, reason="hesap motoru yok")
def test_loop_that_cannot_close_stops_and_is_reported(tmp_path):
    pytest.importorskip("uno")
    p = tmp_path / "model.xlsx"
    _model(p)
    wb = openpyxl.load_workbook(p)
    wb["Hesap"]["B1"] = "=A1+1"          # hiçbir zaman kapanmayan döngü
    wb.save(p)
    cfg = dict(engine_a.load_config(), blocking_pairs=["z_copy_m"], max_rounds=50, stall_rounds=2)
    out = engine_a.run(p, 2030, 3, cfg)
    stuck = [i for i in out["issues"] if i.code == "dongu_kapanmadi"]
    assert [i.severity for i in stuck] == ["Blocker"] and stuck[0].location == "z_copy_m"
    assert out["rounds"] == 2
    cfg["blocking_pairs"] = []
    out = engine_a.run(p, 2030, 3, cfg)
    assert [i.severity for i in out["issues"] if i.code == "dongu_kapanmadi"] == ["Warning"]

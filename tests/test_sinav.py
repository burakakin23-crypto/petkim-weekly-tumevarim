import openpyxl

from src.engine_a import sinav


def test_karsilastir():
    a = [{"row": 1, "label": "Total Sales", "value": 10.0}, {"row": 2, "label": "EBITDA", "value": 3.0}]
    b = [{"row": 1, "label": "Total Sales", "value": 10.0}, {"row": 2, "label": "EBITDA", "value": 3.5}]
    k = sinav.karsilastir(a, b)
    assert k["esit"] == 1 and k["farkli"] == 1 and not k["ebitda_esit"]
    assert sinav.karsilastir(a, a)["ebitda_esit"]


def test_bozuk_kopya_yalniz_ay_kolonlari(tmp_path):
    import datetime as dt
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "G"
    ws["B5"], ws["C5"] = dt.datetime(2030, 1, 1), dt.datetime(2030, 2, 1)
    ws["A20"], ws["B20"], ws["C20"] = 777, 2.0, 4.0          # kod kolonu, ay kolonları
    p = tmp_path / "g.xlsx"
    wb.save(p)
    n = sinav.bozuk_kopya(p, tmp_path / "b.xlsx", 2.0, ["G"])
    w2 = openpyxl.load_workbook(tmp_path / "b.xlsx")["G"]
    assert n == 2 and w2["A20"].value == 777 and w2["B20"].value == 4.0 and w2["C20"].value == 8.0


def test_bozuk_kopya(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "G"
    ws["A1"], ws["A2"], ws["A3"], ws["A4"] = 2, "metin", True, 2030
    wb.create_sheet("H")["A1"] = 4
    p = tmp_path / "g.xlsx"
    wb.save(p)
    n = sinav.bozuk_kopya(p, tmp_path / "b.xlsx", 1.5, ["G"])
    w2 = openpyxl.load_workbook(tmp_path / "b.xlsx")
    assert n == 1 and w2["G"]["A1"].value == 3.0 and w2["G"]["A3"].value is True and w2["H"]["A1"].value == 4 and w2["G"]["A4"].value == 2030

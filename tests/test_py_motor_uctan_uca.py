"""Python yolu uçtan uca (sentetik model): #91 sınıfları ve P&L okuma. Gerçek veri yok."""
import datetime as dt

import openpyxl
from openpyxl.workbook.defined_name import DefinedName

from src.engine_a import py_motor

CFG = {"pl_sheet": "M-PL", "period_label": "Start of period", "tolerance_name": "Tolerance", "scope": "m",
       "max_rounds": 20, "stall_rounds": 3, "blocking_pairs": [], "input_sheets": ["G"]}


def _model(tmp_path, karma=True):
    wb = openpyxl.Workbook()
    pl = wb.active
    pl.title = "M-PL"
    pl["A1"] = "Start of period"
    pl["B1"] = dt.datetime(2030, 3, 1)
    pl["A2"], pl["B2"] = "Total Sales", "=G!B4*2"
    pl["A3"], pl["B3"] = "EBITDA", "=B2-1"
    pl["A4"], pl["B4"] = "Other Item", "=G!B3"     # dış başvurulu hücreyi hesaba sokar (önbellek boş)
    g = wb.create_sheet("G")
    g["C1"] = 0.001
    g["B2"] = "='[1]Src'!B2"                       # tek hücre bağlantı (bağlanmamış dış kitap)
    g["B3"] = "='[1]Src'!B3*2" if karma else 5    # formül içinde dış başvuru
    g["B4"] = 10
    wb.defined_names["Tolerance"] = DefinedName("Tolerance", attr_text="G!$C$1")
    p = tmp_path / "model.xlsx"
    wb.save(p)
    return p


def _kodlar(out):
    return {(i.code, i.severity) for i in out["issues"]}


def test_baglanmamis_dis_kitap_blocker(tmp_path):
    out = py_motor.calistir(_model(tmp_path), 2030, 3, dict(CFG, kabul_edilen_dis_kitaplar=[]))
    k = _kodlar(out)
    assert ("py_bagsiz_dis_baglanti", "Blocker") in k
    assert ("py_dis_onbellek", "Blocker") in k
    satir = {l["label"]: l["value"] for l in out["lines"]}
    assert satir == {"Total Sales": 20.0, "EBITDA": 19.0}


def test_kabul_listesindeki_kitap_warning(tmp_path):
    out = py_motor.calistir(_model(tmp_path), 2030, 3, dict(CFG, kabul_edilen_dis_kitaplar=["dış bağlantı 1"]))
    k = _kodlar(out)
    assert ("py_bagsiz_dis_baglanti", "Warning") in k and ("py_dis_onbellek", "Warning") in k
    assert not any(s == "Blocker" for _c, s in k)


def test_bagli_hucre_iki_kez_sayilmaz(tmp_path):
    out = py_motor.calistir(_model(tmp_path, karma=False), 2030, 3, dict(CFG, kabul_edilen_dis_kitaplar=[]))
    k = _kodlar(out)
    assert ("py_bagsiz_dis_baglanti", "Blocker") in k
    assert not any(c == "py_dis_onbellek" for c, _s in k)


def test_dis_kitap_bulgusu():
    assert py_motor.dis_kitap_bulgusu("x", "Genel Gider 2026.xlsx", 3, "hücre", []).severity == "Blocker"
    assert py_motor.dis_kitap_bulgusu("x", "Genel Gider 2026.xlsx", 3, "hücre", ["genel gider"]).severity == "Warning"
    assert py_motor.dis_kitap_bulgusu("x", "Genel Gider 2026.xlsx", 3, "hücre", ["  "]).severity == "Blocker"


def test_gecici_kabul_hepsini_warning_yapar(tmp_path):
    out = py_motor.calistir(_model(tmp_path), 2030, 3, dict(CFG, kabul_edilen_dis_kitaplar=[], gecici_dis_kitap_kabul=True))
    k = _kodlar(out)
    assert ("py_bagsiz_dis_baglanti", "Warning") in k and ("py_dis_onbellek", "Warning") in k
    assert not any(s == "Blocker" for _c, s in k)
    assert any("Geçici kabul" in i.message for i in out["issues"])


def test_karma_formul_baska_sayfayi_girdiden_okur(tmp_path, monkeypatch):
    # tek hücre bağlantısı "Src" sayfasından; karma formül aynı kitabın "Diger" sayfasını okur
    wb = openpyxl.Workbook()
    pl = wb.active
    pl.title = "M-PL"
    pl["A1"], pl["B1"] = "Start of period", dt.datetime(2030, 3, 1)
    pl["A2"], pl["B2"] = "Total Sales", "=G!B3"
    pl["A3"], pl["B3"] = "EBITDA", "=G!B2"
    g = wb.create_sheet("G")
    g["C1"] = 0.001
    g["B2"] = "='[1]Src'!B2"
    g["B3"] = "='[1]Diger'!B3*2"
    wb.defined_names["Tolerance"] = DefinedName("Tolerance", attr_text="G!$C$1")
    model = tmp_path / "model.xlsx"
    wb.save(model)
    src = openpyxl.Workbook()
    src.active.title = "Src"
    src["Src"]["B2"] = 7
    src.create_sheet("Diger")["B3"] = 4
    sp = tmp_path / "kaynak.xlsx"
    src.save(sp)
    from src.model_kod import girdi
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {1: {"hedef": "kaynak.xlsx", "sayfalar": ["Src", "Diger"]}})
    out = py_motor.calistir(model, 2030, 3, dict(CFG, gecici_dis_kitap_kabul=True), sources=[str(sp)])
    satir = {l["label"]: l["value"] for l in out["lines"]}
    assert satir == {"Total Sales": 8.0, "EBITDA": 7.0}


def test_yalniz_karma_kitap_ad_koku_ile_baglanir(tmp_path, monkeypatch):
    wb = openpyxl.Workbook()
    pl = wb.active
    pl.title = "M-PL"
    pl["A1"], pl["B1"] = "Start of period", dt.datetime(2030, 3, 1)
    pl["A2"], pl["B2"] = "Total Sales", "=G!B3"
    pl["A3"], pl["B3"] = "EBITDA", "=G!B3+1"
    g = wb.create_sheet("G")
    g["C1"] = 0.001
    g["B3"] = "=SUM('[1]Diger'!B3:B4)*2"
    wb.defined_names["Tolerance"] = DefinedName("Tolerance", attr_text="G!$C$1")
    model = tmp_path / "model.xlsx"
    wb.save(model)
    src = openpyxl.Workbook()
    src.active.title = "Diger"
    src["Diger"]["B3"], src["Diger"]["B4"] = 4, 1
    sp = tmp_path / "Stok Raporu Kasım.xlsx"
    src.save(sp)
    from src.model_kod import girdi
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {1: {"hedef": "Stok Raporu Ekim.xlsx", "sayfalar": ["Diger"]}})
    out = py_motor.calistir(model, 2030, 3, dict(CFG, gecici_dis_kitap_kabul=True), sources=[str(sp)])
    assert {l["label"]: l["value"] for l in out["lines"]} == {"Total Sales": 10.0, "EBITDA": 11.0}
    # dosya adı kökü tutmazsa bağlanmaz (önbellekte kalır)
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {1: {"hedef": "Başka Dosya.xlsx", "sayfalar": ["Diger"]}})
    out = py_motor.calistir(model, 2030, 3, dict(CFG, gecici_dis_kitap_kabul=True), sources=[str(sp)])
    assert any(i.code == "py_dis_onbellek" for i in out["issues"])

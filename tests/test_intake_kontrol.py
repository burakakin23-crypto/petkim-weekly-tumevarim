"""Intake kontrolleri ve EBITDA zinciri – sentetik veri."""
import datetime as dt

import openpyxl

from src import intake_kontrol as ik
from src.engine_a import etki
from src.model_kod.hesapci import Hesapci


def test_ad_belirtecleri():
    assert ik.ad_belirtecleri("acc0f00d-Model_7_5_Forecast_2031_3_25_v4.xlsx") == {"nm": "7+5", "periyot": "3+25", "versiyon": "v4"}
    assert ik.ad_belirtecleri("Plan_01.02.2031_RAW_DATA.xlsx") == {}
    assert ik.ad_belirtecleri("x_7_5_Planned.xlsx") == {"nm": "7+5", "periyot": "Planned"}


def test_periyot_onerisi_celiski_ve_gun_sayisi():
    o, f = ik.periyot_onerisi(["a_7_5_3_25_v4.xlsx", "b_7_5_3_25_v4.xlsx", "c_RAW.xlsx"], 2031, 2)
    assert o == {"nm": "7+5", "periyot": "3+25", "versiyon": "v4"} and not [i for i in f if i.severity == "Blocker"]
    _, f = ik.periyot_onerisi(["a_7_5_3_25_v4.xlsx", "b_7_5_10_18_v4.xlsx"], 2031, 2)
    assert any(i.code == "ad_periyot_celiskili" for i in f)
    _, f = ik.periyot_onerisi(["a_7_5_3_27_v4.xlsx"], 2031, 2)
    assert any(i.code == "periyot_gun_sayisi" and i.severity == "Blocker" for i in f)


def _model(yol, tipler, hata_hucre=None, yillik=False):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "M-PL"
    ws["H3"], ws["H4"], ws["H5"], ws["H6"] = "Period reference", "Period type", "Start of period", "End of period"
    for i, t in enumerate(tipler):
        c = 11 + i
        ws.cell(4, c, t)
        ws.cell(5, c, dt.datetime(2031, i + 1, 1))
        ws.cell(6, c, dt.datetime(2031, i + 1, 28))
    if yillik:
        a = wb.create_sheet("A-PL")
        a["H4"], a["H5"], a["H6"] = "Period type", "Start of period", "End of period"
        a["K4"], a["K5"], a["K6"] = "Forecast", dt.datetime(2031, 1, 1), dt.datetime(2031, 2, 28)
        a["K30"] = "#DIV/0!"
    if hata_hucre:
        ws[hata_hucre] = "#DIV/0!"
    wb.save(yol)


def test_model_donemi_ve_nm(tmp_path):
    p = tmp_path / "m.xlsx"
    _model(p, ["Actual"] * 7 + ["Forecast"] * 5)
    b, f = ik.model_donemi(p, 2031, 9)
    assert b == {"n": 7, "nm": "7+5", "kosu_ayi_turu": "Forecast"} and not f
    assert ik.nm_kontrolu(b, {"nm": "7+5"}) == []
    assert ik.nm_kontrolu(b, {"nm": "8+4"})[0].severity == "Blocker"
    _, f = ik.model_donemi(p, 2031, 3)
    assert f[0].code == "kosu_ayi_forecast_degil"


def test_hata_hucreleri_yalniz_aylik_kolon(tmp_path):
    p = tmp_path / "m.xlsx"
    _model(p, ["Actual"] * 7 + ["Forecast"] * 5, hata_hucre="S40", yillik=True)   # S = 9. ay
    assert ik.hata_hucreleri(p, 2031, 9) == [("M-PL", "S40", "#DIV/0!")]
    assert ik.hata_hucreleri(p, 2031, 2) == []          # yıllık sayfanın yıl kolonu sayılmaz


def test_hata_bulgulari_sinif():
    h = {"m.xlsx": [("S", "A1", "#DIV/0!"), ("S", "A2", "#N/A")]}
    assert [i.severity for i in ik.hata_bulgulari(h)] == ["Warning"]
    f = ik.hata_bulgulari(h, {("m.xlsx", "S", "A1")})
    assert {(i.severity, i.code) for i in f} == {("Blocker", "hata_hucresi_ebitda"), ("Warning", "hata_hucresi")}


def test_onay_yaz_ve_kontrol(tmp_path):
    a = tmp_path / "a.xlsx"
    a.write_bytes(b"bir")
    kok = tmp_path / "onay"
    assert ik.onay_kontrol([a], 2031, 9, "3+25_v4", kok)[0].code == "intake_onayi_yok"
    ik.onay_yaz([a], {"a.xlsx": "ana_model"}, 2031, 9, "3+25_v4", kok, ek={"hata_hucreleri": {}})
    assert ik.onay_kontrol([a], 2031, 9, "3+25_v4", kok)[0].code == "intake_onayi"
    a.write_bytes(b"iki")
    assert ik.onay_kontrol([a], 2031, 9, "3+25_v4", kok)[0].code == "intake_onayi_farkli"


def test_ebitda_zinciri_alinan_dal_ve_girdi_kaynagi():
    S = {"M-PL": {"B5": (None, "EBITDA"), "V5": ("=X1+IF(X2>0,X3,X4)", None),
                  "X1": ("=7", None), "X2": (None, 1.0), "X3": ("=Y1", None), "X4": ("=Y2", None),
                  "Y1": (None, 2.0), "Y2": (None, 3.0)}}
    h = Hesapci(S, list(S), {("M-PL", "Y1"): 2.0})
    ma = {"hesapci": h, "lines": [{"row": 5, "label": "EBITDA", "value": h.cell("M-PL", "V5")}], "kolon": "V",
          "model_adi": "m.xlsx", "kaynak": {("M-PL", "Y1"): ("alt.xlsx", "Girdi", "C9")}, "kitap": {}}
    z = etki.ebitda_zinciri(ma)
    assert ("m.xlsx", "M-PL", "X3") in z and ("alt.xlsx", "Girdi", "C9") in z
    assert ("m.xlsx", "M-PL", "X4") not in z and ("m.xlsx", "M-PL", "Y2") not in z
    assert h.cell("M-PL", "V5") == 9.0 and h.izle is None


def test_ebitda_zinciri_tek_hucre_ve_aralik_ayrimi():
    S = {"M-PL": {"B5": (None, "EBITDA"), "V5": ("=SUM(X1:X3)+X9", None), "X1": (None, 1.0), "X9": (None, 2.0)}}
    h = Hesapci(S, list(S))
    ma = {"hesapci": h, "lines": [{"row": 5, "label": "EBITDA", "value": h.cell("M-PL", "V5")}], "kolon": "V",
          "model_adi": "m.xlsx", "kaynak": {}, "kitap": {}}
    tek = set()
    z = etki.ebitda_zinciri(ma, tek=tek)
    assert {("m.xlsx", "M-PL", r) for r in ("X1", "X2", "X3", "X9")} <= z
    assert ("M-PL", "X9") in tek and ("M-PL", "X2") not in tek


def test_statik_kapanis_alinmayan_dali_da_kapsar():
    S = {"M-PL": {"B5": (None, "EBITDA"), "V5": ("=X1+IF(X2>0,X3,'Diğer S'!A4)", None), "X2": (None, 1.0),
                  "X3": ("=[2]Kaynak!C1+'[3]Dış S'!D2", None)},
         "Diğer S": {"A4": ("=SUM(B1:B2)", None)}}
    ma = {"sayfalar": S, "lines": [{"row": 5, "label": "EBITDA"}], "kolon": "V", "adlar": {}}
    k = etki.statik_kapanis(ma)
    assert {("M-PL", "X1"), ("M-PL", "X3"), ("Diğer S", "A4"), ("Diğer S", "B1"), ("Diğer S", "B2")} <= k["hucreler"]
    assert (2, "Kaynak", "C1") in k["dis"] and (3, "Dış S", "D2") in k["dis"]


def test_statik_kapanis_dongu_atlar_ve_dinamigi_kapsar():
    S = {"M-PL": {"B5": (None, "EBITDA"), "V5": ("=P1", None), "P1": (None, 3.0), "K1": ("=G1*2", None), "G1": (None, 1.5)}}
    ma = {"sayfalar": S, "lines": [{"row": 5, "label": "EBITDA"}], "kolon": "V",
          "adlar": {"Kopya": "'M-PL'!$K$1:$K$1", "Yapis": "'M-PL'!$P$1:$P$1"}, "ciftler": [("Kopya", "Yapis")]}
    k = etki.statik_kapanis(ma)
    assert {("M-PL", "K1"), ("M-PL", "G1")} <= k["hucreler"] and k["tam"]
    S["M-PL"]["G1"] = ("=OFFSET(A1,1,1)", None)
    assert not etki.statik_kapanis(ma)["tam"]


def test_arama_isabeti_tek_okuma_sayilir():
    S = {"M-PL": {"B5": (None, "EBITDA"),
                  "V5": ('=INDEX(X1:X3,MATCH("b",W1:W3,0))+SUMIFS(Y1:Y3,W1:W3,"c")', None),
                  "W1": (None, "a"), "W2": (None, "b"), "W3": (None, "c"),
                  "X1": (None, 1.0), "X3": (None, 3.0), "Y3": (None, 4.0)}}       # X2 boş: aranan değerin kendisi
    h = Hesapci(S, list(S))
    ma = {"hesapci": h, "lines": [{"row": 5, "label": "EBITDA", "value": h.cell("M-PL", "V5")}], "kolon": "V",
          "model_adi": "m.xlsx", "kaynak": {}, "kitap": {}}
    tek = set()
    etki.ebitda_zinciri(ma, tek=tek)
    assert ("M-PL", "X2") in tek and ("M-PL", "Y3") in tek          # INDEX ve SUMIFS isabeti tek okuma
    assert ("M-PL", "X1") not in tek and ("M-PL", "Y1") not in tek   # yalnız taranan hücreler aralık

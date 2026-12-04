"""Köprü ve result okuyucusu testleri. Dosya testte üretilir; değerler uydurmadır."""
import datetime as dt
import zipfile

import pytest

from src import bridge
from src.readers import result_file

SERIAL = float((dt.date(2030, 3, 1) - result_file._EPOCH).days)

SHEET = f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>
<row r="2"><c r="B2" t="s"><v>0</v></c><c r="C2"><v>{SERIAL}</v></c><c r="D2"><v>{SERIAL}</v></c></row>
<row r="4"><c r="B4" t="s"><v>1</v></c><c r="C4"><f>'[1]M-PL'!V15/100+[2]Duz!A1-$Z$1</f><v>7.5</v></c></row>
<row r="5"><c r="B5" t="s"><v>2</v></c><c r="C5"><f>('[1]M-PL'!V16+'[1]M-PL'!V17)/100</f><v>-3</v></c></row>
<row r="6"><c r="B6" t="s"><v>3</v></c><c r="C6"><f t="shared" ref="C6:D6" si="0">SUM(C4:C5)</f><v>4.5</v></c><c r="D6"><f t="shared" si="0"/></c></row>
<row r="8"><c r="B8" t="s"><v>4</v></c><c r="C8"><f>C6</f><v>4.5</v></c></row>
<row r="1"><c r="Z1"><v>0.5</v></c></row>
</sheetData></worksheet>"""

EXT1 = """<externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><externalBook>
<sheetNames><sheetName val="Bos"/><sheetName val="M-PL"/></sheetNames><sheetDataSet>
<sheetData sheetId="0"/>
<sheetData sheetId="1"><row r="15"><cell r="V15"><v>600</v></cell></row><row r="16"><cell r="V16"><v>-200</v></cell></row>
<row r="17"><cell r="V17"><v>-100</v></cell></row></sheetData></sheetDataSet></externalBook></externalLink>"""

EXT2 = """<externalLink xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><externalBook>
<sheetNames><sheetName val="Duz"/></sheetNames><sheetDataSet>
<sheetData sheetId="0"><row r="1"><cell r="A1"><v>2</v></cell></row></sheetData></sheetDataSet></externalBook></externalLink>"""


def make(path, sheet=SHEET):
    rel = lambda i, t, typ: f'<Relationship Id="rId{i}" Type="{typ}" Target="{t}"/>'
    wbrels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              + rel(1, "worksheets/sheet1.xml", "ws") + rel(2, "externalLinks/externalLink1.xml", "x")
              + rel(3, "externalLinks/externalLink2.xml", "x") + "</Relationships>")
    wb = ('<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
          '<sheets><sheet name="PL" sheetId="1" r:id="rId1"/></sheets>'
          '<externalReferences><externalReference r:id="rId2"/><externalReference r:id="rId3"/></externalReferences></workbook>')
    ss = ('<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          + "".join(f"<si><t>{t}</t></si>" for t in ["Gelir tablosu", "Gelir", "Maliyet", "Brüt", "EBITDA"]) + "</sst>")
    extrel = lambda t: ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                        f'<Relationship Id="rId1" Type="x" Target="{t}" TargetMode="External"/></Relationships>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", wbrels)
        z.writestr("xl/worksheets/sheet1.xml", sheet)
        z.writestr("xl/sharedStrings.xml", ss)
        z.writestr("xl/externalLinks/externalLink1.xml", EXT1)
        z.writestr("xl/externalLinks/externalLink2.xml", EXT2)
        z.writestr("xl/externalLinks/_rels/externalLink1.xml.rels", extrel("file:///x/Model%20dosyasi.xlsb"))
        z.writestr("xl/externalLinks/_rels/externalLink2.xml.rels", extrel("file:///x/Duzeltme.xlsx"))


CFG = {"pl_sheet": "PL", "ebitda_label": "EBITDA", "label_column": "B", "model_sheet": "M-PL"}


def test_reader_shared_formulas_and_external_cache(tmp_path):
    p = tmp_path / "r.xlsx"
    make(p)
    rf = result_file.read(p, ["PL"])
    assert rf.sheets["PL"]["D6"][0] == "=SUM(D4:D5)"
    assert rf.externals == {1: "Model dosyasi.xlsb", 2: "Duzeltme.xlsx"}
    assert rf.ext_values[(1, "M-PL", "V15")] == 600 and (1, "Bos", "V15") not in rf.ext_values
    assert result_file.month_columns(rf.sheets["PL"], 2030, 3) == ["C", "D"]


def test_split_terms():
    assert bridge.split_terms("=+'[1]A-B'!V1/1+[2]X!A1-$Z$1") == [(1, "'[1]A-B'!V1/1"), (1, "[2]X!A1"), (-1, "$Z$1")]
    assert bridge.split_terms("=(A1+B1)/2-SUM(C1:C2)") == [(1, "(A1+B1)/2"), (-1, "SUM(C1:C2)")]


def test_build_closes_and_attributes_sources(tmp_path):
    p = tmp_path / "r.xlsx"
    make(p)
    out = bridge.build(result_file.read(p, ["PL"]), 2030, 3, config=CFG)
    assert out["column"] == "C" and out["ebitda_ref"] == "C8"
    assert [l["ref"] for l in out["lines"]] == ["C4", "C5"]
    st = out["steps"]
    assert st["result_satirlarindaki_model_tutari"] == pytest.approx(3.0)
    assert st["duzeltmeler"] == {"Duzeltme.xlsx": pytest.approx(2.0), "Result dosyası (PL)": pytest.approx(-0.5)}
    assert st["aciklanamayan_kalan"] == pytest.approx(0.0)
    assert [i.code for i in out["issues"]] == ["kopru_kapandi"]
    assert bridge.model_column(out) == "V"


def test_build_reports_unexplained_and_line_mismatch(tmp_path):
    p = tmp_path / "r.xlsx"
    make(p, SHEET.replace("<v>7.5</v>", "<v>9</v>").replace('<c r="C8"><f>C6</f><v>4.5</v>', '<c r="C8"><f>C6</f><v>6</v>'))
    out = bridge.build(result_file.read(p, ["PL"]), 2030, 3, config=CFG)
    codes = [(i.severity, i.code) for i in out["issues"]]
    assert ("Warning", "satir_tutmuyor") in codes and ("Blocker", "aciklanamayan_fark") in codes


def test_motor_a_check_flags_different_model_value(tmp_path):
    p = tmp_path / "r.xlsx"
    make(p)
    rf = result_file.read(p, ["PL"])
    out = bridge.build(rf, 2030, 3, config=CFG)
    same = bridge.motor_a_check(rf, out, {15: 600, 16: -200, 17: -100}, "M-PL")
    assert [i.code for i in same] == ["motor_a_ile_ayni"]
    diff = bridge.motor_a_check(rf, out, {15: 610, 16: -200, 17: -100}, "M-PL")
    assert [(i.code, i.location) for i in diff] == [("F3_model_baglantisi", "C4")]


def test_build_blocks_when_month_or_ebitda_missing(tmp_path):
    p = tmp_path / "r.xlsx"
    make(p)
    rf = result_file.read(p, ["PL"])
    assert bridge.build(rf, 2031, 3, config=CFG)["issues"][0].code == "ay_bulunamadi"
    assert bridge.build(rf, 2030, 3, config=dict(CFG, ebitda_label="Yok"))["issues"][0].code == "ebitda_satiri"

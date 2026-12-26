"""Ara dosya üretimi – testler kendi küçük verisini üretir (uydurma değerler)."""
import openpyxl
import pytest

from src.ara import uret as ara
from src.ara import xlsx_yaz
from src.model_kod.hesapci import XErr

SAYFA = ('<worksheet><sheetData>'
         '<row r="1"><c r="A1" s="2"><v>1</v></c><c r="B1" s="3"><f>A1*2</f><v>2</v></c><c r="D1" t="s"><v>0</v></c></row>'
         '<row r="2"><c r="A2"><f t="shared" ref="A2:A3" si="0">B1+1</f><v>3</v></c><c r="B2" s="4"/></row>'
         '<row r="3"><c r="A3"><f t="shared" si="0"/><v>9</v></c></row>'
         '<row r="5"/></sheetData></worksheet>')


def test_sayfa_yaz_deger_ve_formul():
    x, yz = xlsx_yaz.sayfa_yaz(SAYFA, {"B1": 20.0, "A1": 10.0, "B2": "metin", "C1": 5.0, "A5": XErr("#N/A"), "A9": 1.0},
                               {"A1": "", "B2": "=A1&\"x\""})
    assert '<c r="A1" s="2"><v>10.0</v></c>' in x                     # sabit: formülsüz
    assert '<c r="B1" s="3"><f>A1*2</f><v>20.0</v></c>' in x           # formül korunur, değer yenilenir
    assert '<c r="B2" s="4" t="str"><f>A1&amp;"x"</f><v>metin</v></c>' in x
    assert x.index('r="B1"') < x.index('r="C1"') < x.index('r="D1"')   # olmayan hücre sütun sırasıyla eklenir
    assert '<row r="5"><c r="A5" t="e"><v>#N/A</v></c></row>' in x
    assert yz == ["A9"]                                                # satırı olmayan hücre bildirilir


def test_sayfa_yaz_paylasilan_formul_cozulur():
    x, _ = xlsx_yaz.sayfa_yaz(SAYFA, {"A2": 7.0}, {"A2": "=B1*3"}, formul_metni={"A3": "=B2+1"}.get)
    assert '<c r="A2"><f>B1*3</f><v>7.0</v></c>' in x
    assert '<c r="A3"><f>B2+1</f><v>9</v></c>' in x                    # bağımlı hücre kendi açık formülünü alır
    with pytest.raises(ValueError):
        xlsx_yaz.sayfa_yaz(SAYFA, {}, {"A2": "=1"})                    # açık formül verilmezse sessiz bozulmaz


def test_yaz_dosyada_degerler_ve_formuller(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "S"
    ws["A1"], ws["B1"], ws["A2"] = 1, "=A1*2", "=B1+1"
    kalip, hedef = tmp_path / "k.xlsx", tmp_path / "h.xlsx"
    wb.save(kalip)
    yz = xlsx_yaz.yaz(kalip, hedef, {"S": {"A1": 5.0, "B1": 10.0, "A2": 11.0}}, {"S": {"A1": ""}})
    assert yz == []
    f, v = openpyxl.load_workbook(hedef)["S"], openpyxl.load_workbook(hedef, data_only=True)["S"]
    assert (f["B1"].value, f["A2"].value) == ("=A1*2", "=B1+1")
    assert (v["A1"].value, v["B1"].value, v["A2"].value) == (5, 10, 11)


class _K:
    """Yeni girdi yerine geçen kaynak (bellekte)."""
    def __init__(self, ad, d):
        self.ad, self.d = ad, d

    def sayfa_var(self, s):
        return s in self.d

    def deger(self, s, r):
        return self.d[s].get(r)


def test_uret_bir_yeni_girdi_kural_ve_onbellek(monkeypatch):
    S = {"A": {"A1": ("='[1]R'!B2*2", 20.0), "A2": ("='[2]Eski'!C1+A1", 21.0), "A3": (None, 4.0), "A4": ("=A3*10", 40.0),
               "A5": ("=BILINMEYEN(1)", 3.0), "A6": ("=A1", 20.0)}}
    dis = {1: ("Hammadde 01.01_RAW DATA.xlsx", {("R", "B2"): 10.0}), 2: ("Tarihsel.xlsx", {("Eski", "C1"): 1.0})}
    monkeypatch.setattr(ara, "kalip_oku", lambda p: ({k: dict(v) for k, v in S.items()}, dis, {}))
    yeni = ara.BellekKaynagi("Hammadde 08.01_RAW DATA.xlsx", {"R": {"B2": 50.0, "B9": 7.0}})
    kurallar = {("A", "A4"): "='RAW:hammadde:R'!B9+A3"}
    deger, formuller, baglanti, ozet, bul = ara.uret_bir("hammadde", "k.xlsx", {"hammadde": yeni}, kurallar, {}, 2030, 1,
                                                         lambda ad: "hammadde" if "Hammadde" in ad else None)
    d = deger["A"]
    assert d["A1"] == 100.0 and d["A6"] == 100.0             # yeni girdiden
    assert d["A2"] == 101.0                                  # bağlanmayan kitap kalıbın önbelleğinden
    assert d["A4"] == 11.0 and formuller["A"]["A4"] == "='[1]R'!B9+A3"     # kural kalıptaki formülün yerine geçer
    assert "A5" not in d                                     # hesaplanamayan kalıptaki değeriyle kalır
    kod = {b.code: b.severity for b in bul}
    assert kod == {"ara_hesaplanamayan": "Warning", "ara_onbellek_baglanti": "Info"}
    assert ozet["formul"] == 5 and ozet["hesaplanamayan"] == 1 and set(ozet["degisen"]) == {("A", "A1"), ("A", "A2"), ("A", "A4"), ("A", "A6")}
    assert ozet["tum"]["A"]["A3"] == 4.0 and ozet["tum"]["A"]["A5"] == 3.0


def test_uret_bir_sayfa_yoksa_blocker(monkeypatch):
    S = {"A": {"A1": ("='[1]Yok'!B2", 1.0)}}
    monkeypatch.setattr(ara, "kalip_oku", lambda p: (S, {1: ("Hammadde x_RAW DATA.xlsx", {})}, {}))
    *_x, bul = ara.uret_bir("hammadde", "k.xlsx", {"hammadde": ara.BellekKaynagi("y.xlsx", {"R": {}})}, {}, {}, 2030, 1,
                            lambda ad: "hammadde")
    assert [b.code for b in bul] == ["ara_kaynak_sayfa_yok"] and bul[0].severity == "Blocker"


def test_baglanti_adi_ve_capraz():
    k = {1: ara.BellekKaynagi("Aral_k_Cost_Model_RAW_DATA.xlsx", {}), 2: ara.BellekKaynagi("Yeni Hafta RAW.xlsx", {}),
         3: ara.BellekKaynagi("PETK_MSTAR_Gas.xlsx", {})}
    adlar = ara._baglanti_adlari(k, {1: "Aralık Cost Model_RAW DATA.xlsx", 2: "Eski Hafta RAW.xlsx", 3: "PETKİM&STAR Gas.xlsx"})
    assert adlar == {2: "Yeni Hafta RAW.xlsx"}               # aynı dosyanın adı yüklemede bozulmuşsa kalıptaki ad kalır
    tarif = {"ay_kolonu": {"M": "V"}}
    assert ara.capraz(tarif, {("M", 5): 1.0, ("M", 6): None}, {"M": {"V5": 1.0}})[0].code == "ara_capraz"
    b = ara.capraz(tarif, {("M", 5): 1.0}, {"M": {"V5": 2.0}})
    assert b[0].code == "ara_capraz_fark" and b[0].severity == "Warning" and "M!V5" in b[0].location


def test_sorular_ve_paket(tmp_path):
    from src.kalip import kos
    from src.outputs import sorular
    md = tmp_path / "s.md"
    md.write_text("# Açık\n\n| # | Soru | Etiket | İlgili input | Açılış tarihi |\n|---|---|---|---|---|\n"
                  "| 3 | İlk soru? a | b | [Kullanıcı] | Girdi | 01.01.2030 |\n| 7 | İkinci soru? | [Ekip] | Girdi | 02.01.2030 |\n",
                  encoding="utf-8")
    assert sorular.yaz(md, tmp_path / "Sorular.xlsx") == 2
    ws = openpyxl.load_workbook(tmp_path / "Sorular.xlsx").active
    assert [c.value for c in ws[2]][:3] == [7, "İkinci soru?", "[Ekip]"] and ws["B3"].value == "İlk soru? a | b"
    (tmp_path / "ara").mkdir()
    openpyxl.Workbook().save(tmp_path / "ara" / "Ara.xlsx")
    (tmp_path / "pano.html").write_text("x", encoding="utf-8")
    import zipfile
    adlar = set(zipfile.ZipFile(kos.paketle(tmp_path)).namelist())
    assert {"pano.html", "Sorular.xlsx", "ara/Ara.xlsx"} <= adlar

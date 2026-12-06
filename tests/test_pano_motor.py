import yaml

from src.model_kod.hesapci import Hesapci
from src.outputs import pano_motor
from src.outputs.pano import CONFIG


def _sayfalar():
    pl = {
        "D2": (None, "A Factory"), "D3": (None, "x - Sales Revenue"), "V3": (None, 50.0),
        "D4": (None, "Trade Goods"), "D5": (None, "t - Sales Revenue"), "V5": (None, 20.0),
        "D6": (None, "Total Sales"), "V6": (None, 70.0),
        "D7": (None, "A Factory"), "D8": (None, "x - Cost of Sales"), "V8": (None, -30.0),
        "D9": (None, "Trade Goods"), "D10": (None, "t - Cost of Sales"), "V10": (None, -15.0),
        "D11": (None, "Total Cost of Sales"), "V11": (None, -45.0),
        "D12": (None, "Gross Profit/Loss"), "V12": ("=V6+V11", None),
        "D13": (None, "EBITDA"), "V13": ("=V12", None),
    }
    oc = {"D1": (None, "x Domestic - Sales Quantity"), "V1": (None, 2.0), "D2": (None, "x Export - Sales Quantity"), "V2": (None, 3.0)}
    tg = {"D1": (None, "t Domestic - Sales Quantity"), "V1": (None, 4.0)}
    return {"M-PL": pl, "M- OC": oc, "M-Traded G.Calc": tg}


def test_pano_motor_verisi():
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    s = _sayfalar()
    h = Hesapci(s, list(s))
    d = pano_motor.build_data(h, s, "V", 2030, 3, [], cfg)
    pl = {r["ad"]: r["lf"] for r in d["pl"]}
    assert pl["Gross Profit/Loss"] == 25.0 / 1e6 and pl["EBITDA"] == 25.0 / 1e6
    u = d["uretim"]["A Factory"][0]
    assert u["hacim"] == 5.0 and u["ciro"] == 50.0 and u["smm"] == 30.0 and u["brut"] == 20.0 and u["fiyat"] == 10.0
    t = d["ticari"][0]
    assert t["ad"] == "t" and t["hacim"] == 4.0 and t["brut"] == 5.0


def test_elle_bloklar_yoksa_dogrulama_sekmesi_yok():
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    s = _sayfalar()
    d = pano_motor.build_data(Hesapci(s, list(s)), s, "V", 2030, 3, [], cfg)
    try:
        import src.model_kod.elle_kontrol  # noqa: F401
        return                                   # elle bloklar varsa bu test anlamsız
    except ImportError:
        pass
    assert d["dogrulama"] is None and d["kopru_elle"] is None and d["iskele"] is None


def test_uret_pano_ve_ozet_yazar(tmp_path):
    from src.common import Issue
    s = _sayfalar()
    ma = {"hesapci": Hesapci(s, list(s)), "sayfalar": s, "kolon": "V", "issues": [Issue("Warning", "x", "y")]}
    yol, hata = pano_motor.uret(ma, 2030, 3, "0+31 v1", tmp_path / "kosu")
    assert hata is None and yol.name == "pano.html" and (tmp_path / "kosu" / "ozet.json").exists()
    assert "EBITDA" in yol.read_text(encoding="utf-8")


def test_uret_hesap_yoksa_hata_doner(tmp_path):
    yol, hata = pano_motor.uret({"issues": []}, 2030, 3, "v", tmp_path)
    assert yol is None and hata


def test_kopru_bilesenleri_isareti_ebitdayi_kapatir():
    pl = [{"ad": "S", "lf": 10.0}, {"ad": "C", "lf": -6.0}, {"ad": "Op", "lf": 4.0}, {"ad": "Dep", "lf": 1.0}, {"ad": "EBITDA", "lf": 5.0}]
    b = {x["ad"]: x["isaret"] for x in pano_motor.kopru_bilesenleri(pl, ["Op"])}
    assert b == {"S": 1, "C": 1, "Dep": 1}
    pl[3]["lf"] = -1.0
    assert {x["ad"]: x["isaret"] for x in pano_motor.kopru_bilesenleri(pl, ["Op"])}["Dep"] == -1


def test_result_ozeti_birim_ve_kalan():
    from src.common import Issue
    k = {"steps": {"model_ebitda": 2.0, "motor_a_farki": 0.0, "result_satirlarina_tasinmayan_model": 0.0,
                   "duzeltmeler": {"kaynak x": 0.5}, "result_ebitda": 2.5, "aciklanamayan_kalan": 0.0},
         "lines": [{"label": "L", "value": 2.5, "terms": [{"source": "model", "value": 2.0}, {"source": "kaynak x", "value": 0.5}]}],
         "issues": [Issue("Info", "kopru_kapandi", "")]}
    r = pano_motor.result_ozeti(k, 1e6)
    assert r["result_ebitda"] == 2.5 and r["duzeltmeler"] == {"kaynak x": 0.5} and r["kalan_sifir"] and r["zincir_kapali"]
    k["steps"]["result_satirlarina_tasinmayan_model"] = -0.5
    assert not pano_motor.result_ozeti(k, 1e6)["zincir_kapali"]
    assert pano_motor.result_ozeti(None) is None


def test_uret_onceki_kosuyla_kiyas(tmp_path):
    import json
    s = _sayfalar()
    ma = {"hesapci": Hesapci(s, list(s)), "sayfalar": s, "kolon": "V", "issues": []}
    pano_motor.uret(ma, 2030, 3, "v", tmp_path / "PETKIM_2030-03_v_run1")
    yol, hata = pano_motor.uret(ma, 2030, 3, "v", tmp_path / "PETKIM_2030-03_v_run2",
                                girdiler=[{"rol": "ana_model", "dosya": "m.xlsx"}])
    assert hata is None
    metin = yol.read_text(encoding="utf-8")
    paket = json.loads(metin.split("const D=", 1)[1].split(";\n", 1)[0])
    assert paket["current"] == "PETKIM_2030-03_v_run2" and paket["base"] == "PETKIM_2030-03_v_run1"
    assert [r["id"] for r in paket["runs"]] == ["PETKIM_2030-03_v_run1", "PETKIM_2030-03_v_run2"]
    assert paket["runs"][1]["girdiler"][0]["rol"] == "ana_model" and paket["runs"][1]["kopru_bilesen"]


def test_onceki_pano_yuklenince_kiyas_olur(tmp_path):
    import json
    from src import intake
    s = _sayfalar()
    ma = {"hesapci": Hesapci(s, list(s)), "sayfalar": s, "kolon": "V", "issues": []}
    eski, _ = pano_motor.uret(ma, 2030, 3, "4+27", tmp_path / "sohbet1" / "PETKIM_2030-03_4+27_run1")
    yeni_girdi = tmp_path / "sohbet2_girdi"
    yeni_girdi.mkdir()
    (yeni_girdi / "gecen_hafta.html").write_text(eski.read_text(encoding="utf-8"), encoding="utf-8")
    (yeni_girdi / "baska.html").write_text("<html>baska</html>", encoding="utf-8")
    cards, bulgu = intake.identify(yeni_girdi, {"roles": {}, "required_roles": []})
    roller = {c.path.name: c.roles for c in cards}
    assert roller == {"gecen_hafta.html": ["onceki_pano"]}
    assert any(i.code == "rol_yok" and i.location == "baska.html" for i in bulgu)
    # yeni sohbet: aynı koşu adı (run1) bile olsa iki koşu karışmaz; varsayılan kıyas yüklenen panonun koşusu
    yol, hata = pano_motor.uret(ma, 2030, 3, "11+20", tmp_path / "sohbet2" / "PETKIM_2030-03_11+20_run1",
                                onceki_panolar=[yeni_girdi / "gecen_hafta.html"])
    assert hata is None
    paket = json.loads(yol.read_text(encoding="utf-8").split("const D=", 1)[1].split(";\n", 1)[0])
    assert paket["base"] == "PETKIM_2030-03_4+27_run1"
    ids = [r["id"] for r in paket["runs"]]
    assert ids == ["PETKIM_2030-03_4+27_run1", "PETKIM_2030-03_11+20_run1"]
    assert paket["runs"][0]["yuklenen"] is True
    # zincir: bu panoyu da yükleyen üçüncü sohbet iki eski koşuyu birden görür
    uc, _ = pano_motor.uret(ma, 2030, 3, "18+13", tmp_path / "sohbet3" / "PETKIM_2030-03_18+13_run1", onceki_panolar=[yol])
    p3 = json.loads(uc.read_text(encoding="utf-8").split("const D=", 1)[1].split(";\n", 1)[0])
    assert len(p3["runs"]) == 3 and p3["base"] == "PETKIM_2030-03_11+20_run1"


def test_onceki_pano_okunamazsa_warning(tmp_path):
    s = _sayfalar()
    ma = {"hesapci": Hesapci(s, list(s)), "sayfalar": s, "kolon": "V", "issues": []}
    bozuk = tmp_path / "b.html"
    bozuk.write_text('<meta name="petkim-pano" content="x"> veri yok', encoding="utf-8")
    yol, _ = pano_motor.uret(ma, 2030, 3, "v", tmp_path / "PETKIM_2030-03_v_run1", onceki_panolar=[bozuk])
    assert "onceki_pano_okunamadi" in yol.read_text(encoding="utf-8")

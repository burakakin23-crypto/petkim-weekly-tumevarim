from src.model_kod import elle_kontrol


def test_esit():
    assert elle_kontrol._esit(1.0, 1.0 + 1e-9) and not elle_kontrol._esit(1.0, 1.1)


def test_pl_zinciri_sayac_ve_kiyas():
    kopru = {"elle": {"gelir": 10.0, "maliyet": -7.0}, "model": {"genel gider": -1.0},
             "referans_elle": {"gelir": 10.0, "maliyet": -7.0}, "ebitda": 2.0}
    sonuc, bulgu = elle_kontrol.pl_zinciri(kopru)
    assert sonuc.ebitda == 2.0 and sonuc.sayac["elle"] == 2 and sonuc.sayac["model_hucresi"] == 1
    assert not [b for b in bulgu if b.severity == "Blocker"]


def test_kanit_blocker_cikis_kodu(tmp_path, capsys):
    from src.model_kod import kanit
    p = tmp_path / "bozuk.xlsx"
    p.write_bytes(b"zip degil")
    assert kanit.main(["--model", str(p), "--year", "2030", "--month", "3"]) == 1
    assert "py_istisna" in capsys.readouterr().out


def _sahte(monkeypatch, kontrol_sonucu, kopru):
    from src.model_kod import kanit
    monkeypatch.setattr(kanit.py_motor, "run", lambda *a, **k: {"lines": [1], "issues": [], "rounds": 1,
                                                                  "hesapci": object(), "sayfalar": {}, "kolon": "V"})
    monkeypatch.setattr(kanit, "tahmin_kolonlari", lambda h, S, K: ["V"])
    monkeypatch.setattr(kanit.elle_kontrol, "kontrol", lambda h, S, K: kontrol_sonucu)
    monkeypatch.setattr(kanit.elle_kontrol, "ebitda_koprusu", lambda h, S, K, o, ticari_girdi=None: kopru)
    return kanit


def _kopru(**ek):
    k = {"elle": {"gelir": 3.0}, "model": {"gider": -1.0}, "referans_elle": {"gelir": 3.0}, "ebitda": 2.0,
         "elle_model_ile_esit": {"gelir": True}, "kalan_sifir": True, "fiyatsiz_urun": [], "model_hucresi_girdi": {}}
    k.update(ek)
    return k


def test_kanit_basarili_yol(monkeypatch):
    kanit = _sahte(monkeypatch, [{"blok": "b", "toplam": 2, "esit": 2}], _kopru())
    assert kanit.main(["--model", "x", "--year", "2030", "--month", "3"]) == 0


def test_kanit_sifir_sifir_ve_fiyatsiz_basarisiz(monkeypatch):
    kanit = _sahte(monkeypatch, [{"blok": "b", "toplam": 0, "esit": 0}], _kopru())
    assert kanit.main(["--model", "x", "--year", "2030", "--month", "3"]) == 1
    kanit = _sahte(monkeypatch, [{"blok": "b", "toplam": 1, "esit": 1}], _kopru(fiyatsiz_urun=["p"]))
    assert kanit.main(["--model", "x", "--year", "2030", "--month", "3"]) == 1


def test_kanit_kiyas_blocker_basarisiz(monkeypatch):
    # elle değer referanstan farklı → kiyas Blocker → kanit başarısız (diğer bütün koşullar geçse bile)
    kanit = _sahte(monkeypatch, [{"blok": "b", "toplam": 1, "esit": 1}], _kopru(referans_elle={"gelir": 4.0}))
    assert kanit.main(["--model", "x", "--year", "2030", "--month", "3"]) == 1


class _H:
    def __init__(self, d):
        self.d = d

    def cell(self, sh, c):
        return self.d.get((sh, c), 0.0)


def _mini_model():
    """Sentetik mini P&L: A fiyatlı, B fiyatsız ama satışlı; ticari ve duruş yok, model satırı yok."""
    etiket = ["A - Sales Revenue", "B - Sales Revenue", "Trade Goods", "Total Sales", "A - Cost of Sales",
              "B - Cost of Sales", "Trade Goods", "Total Cost of Sales", "Idle Time Costs",
              "Maintenance Shutdown Expense", "Total Depreciation", "EBITDA"]
    PL = {f"D{i}": (None, e) for i, e in enumerate(etiket, 1)}
    OC = {"D1": (None, "A Domestic - Sales Quantity"), "D2": (None, "A Domestic Sales - Unit Price"),
          "D3": (None, "B Domestic - Sales Quantity"), "D4": (None, "B Domestic Sales - Unit Price")}
    S = {"M-PL": PL, "M- OC": OC, "M-Traded G.Inputs": {}}
    qa, pa, qb, pb, ua = 3.0, 5.0, 2.0, 7.0, 4.0
    ebitda = qa * pa + qb * pb - qa * ua
    h = _H({("M- OC", "V1"): qa, ("M- OC", "V2"): pa, ("M- OC", "V3"): qb, ("M- OC", "V4"): pb,
            ("M-PL", "V1"): qa * pa, ("M-PL", "V2"): qb * pb, ("M-PL", "V5"): -qa * ua, ("M-PL", "V6"): 0.0,
            ("M-PL", "V12"): ebitda})
    return h, S, ua


def _yamalar(monkeypatch, ua):
    from types import SimpleNamespace
    b4 = elle_kontrol.blok4
    monkeypatch.setattr(b4, "okuyucu_girdileri", lambda h, S, K: SimpleNamespace(sayac={"model_hucresi:x": 1}))
    monkeypatch.setattr(b4, "coz", lambda g: (None, None, None, None))
    monkeypatch.setattr(b4, "stok_fiyati", lambda a, g, pcu: {"A": ua}.get(a))


def test_ebitda_koprusu_fiyatsiz_urun_listelenir(monkeypatch):
    h, S, ua = _mini_model()
    _yamalar(monkeypatch, ua)
    k = elle_kontrol.ebitda_koprusu(h, S, "V", ["U"])
    assert k["fiyatsiz_urun"] == ["B"]                 # sessiz 0 değil
    assert k["kalan_sifir"] and all(k["elle_model_ile_esit"].values())
    assert k["model_hucresi_girdi"] == {"model_hucresi:x": 1}


def test_ebitda_koprusu_fiyatli_urun_listelenmez(monkeypatch):
    h, S, ua = _mini_model()
    _yamalar(monkeypatch, ua)
    monkeypatch.setattr(elle_kontrol.blok4, "stok_fiyati", lambda a, g, pcu: {"A": ua, "B": 0.0}.get(a))
    k = elle_kontrol.ebitda_koprusu(h, S, "V", ["U"])
    assert k["fiyatsiz_urun"] == [] and k["kalan_sifir"]


def test_pl_zinciri_model_hucresi_girdisi_sayilir():
    kopru = {"elle": {"gelir": 10.0}, "model": {}, "referans_elle": {"gelir": 10.0}, "ebitda": 10.0,
             "model_hucresi_girdi": {"model_hucresi_sabit_gider": 3}}
    sonuc, _ = elle_kontrol.pl_zinciri(kopru)
    assert sonuc.sayac["elle_satir_model_hucresi_girdisi"] == 3 and sonuc.sayac["modelsiz"] == 0
    kopru["model_hucresi_girdi"] = {}
    sonuc, _ = elle_kontrol.pl_zinciri(kopru)
    assert sonuc.sayac["modelsiz"] == 1

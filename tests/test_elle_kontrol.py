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
    monkeypatch.setattr(kanit.elle_kontrol, "ebitda_koprusu", lambda h, S, K, o: kopru)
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

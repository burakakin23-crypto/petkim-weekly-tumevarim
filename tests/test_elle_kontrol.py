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

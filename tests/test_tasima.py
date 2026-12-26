"""Haftadan haftaya girdi taşıma – sentetik dosyalar."""
import json
import zipfile

import openpyxl
import pytest

from src import intake, tasima
from src.common import BLOCKER, WARNING

CFG = {"roles": {"haftalik": {"sheets_all": ["H"]}, "sabit": {"sheets_all": ["S"]}},
       "required_roles": [], "haftalik_roller": ["haftalik"]}
PANO = '<meta name="petkim-pano" content="1">'


def kitap(yol, sayfa, metin="x"):
    wb = openpyxl.Workbook()
    wb.active.title = sayfa
    wb.active["A1"] = metin
    wb.save(yol)
    return yol


@pytest.fixture
def hafta(tmp_path):
    """Geçen haftanın zip'i (haftalık, sabit, tanınmayan dosya + pano) ve bu haftanın boş klasörü."""
    eski, yeni = tmp_path / "eski", tmp_path / "yeni"
    eski.mkdir(), yeni.mkdir()
    kitap(eski / "h_1.xlsx", "H", "eski"), kitap(eski / "s.xlsx", "S"), kitap(eski / "ek.xlsx", "Bilinmeyen")
    zp = tmp_path / "gecen.zip"
    with zipfile.ZipFile(zp, "w") as z:
        z.writestr("pano.html", PANO)
    tasima.pakete_ekle(zp, [eski / "s.xlsx"], eski)
    return zp, yeni


def adlar(k):
    return {p.name for p in k.iterdir()} - {tasima.KAYIT}


def test_paket_icerigi_tekrarsiz(hafta):
    with zipfile.ZipFile(hafta[0]) as z:
        assert sorted(n for n in z.namelist() if n.startswith("_girdiler/")) == [
            "_girdiler/ek.xlsx", "_girdiler/girdiler.json", "_girdiler/h_1.xlsx", "_girdiler/s.xlsx"]


def test_gelmeyen_dosya_tasinir_ve_isaretlenir(hafta):
    zp, k = hafta
    kitap(k / "h_2.xlsx", "H", "yeni")
    bul = tasima.tasi(k, zp, CFG)
    assert adlar(k) == {"h_2.xlsx", "s.xlsx", "ek.xlsx", "onceki_pano.html"}
    assert set(tasima.tasinanlar(k)) == {"s.xlsx", "ek.xlsx", "onceki_pano.html"}
    assert {i.location: i.severity for i in bul}["ek.xlsx"] == WARNING       # rolü tanınmayan: sorulur
    assert not [i for i in bul if i.severity == BLOCKER]
    assert tasima.haftalik_kontrol(intake.identify(k, CFG)[0], CFG) == []


def test_haftalik_dosya_gelmezse_blocker_kabulle_tasinir(hafta):
    zp, k = hafta
    tasima.tasi(k, zp, CFG)
    assert "h_1.xlsx" not in adlar(k)
    assert [i.severity for i in tasima.haftalik_kontrol(intake.identify(k, CFG)[0], CFG)] == [BLOCKER]
    bul = tasima.tasi(k, zp, CFG, kabul=["haftalik"])
    assert "h_1.xlsx" in tasima.tasinanlar(k)
    assert {i.location: i.severity for i in bul}["h_1.xlsx"] == WARNING


def test_sonradan_gelen_dosya_eski_kopyayi_cikarir(hafta):
    zp, k = hafta
    tasima.tasi(k, zp, CFG)
    kitap(k / "s_yeni.xlsx", "S", "yeni")
    tasima.tasi(k, zp, CFG)
    assert "s.xlsx" not in adlar(k) and "s_yeni.xlsx" in adlar(k)


def test_kullanicinin_dosyasi_silinmez_ve_ezilmez(hafta):
    zp, k = hafta
    tasima.tasi(k, zp, CFG)
    kitap(k / "s.xlsx", "Baska", "kullanıcı")            # aynı ad, başka içerik: artık kullanıcının dosyası
    iz = tasima._iz(k / "s.xlsx")
    assert "s.xlsx" not in tasima.tasinanlar(k)
    tasima.tasi(k, zp, CFG)
    assert tasima._iz(k / "s.xlsx") == iz and "onceki_s.xlsx" in tasima.tasinanlar(k)


def test_ayni_haftalik_dosya_ve_eksik_sayi_uyarisi(hafta, tmp_path):
    zp, k = hafta
    (k / "h.xlsx").write_bytes((tmp_path / "eski" / "h_1.xlsx").read_bytes())
    assert "haftalik_dosya_ayni" in [i.code for i in tasima.tasi(k, zp, CFG)]
    iki = tmp_path / "iki.zip"
    with zipfile.ZipFile(iki, "w"):
        pass
    tasima.pakete_ekle(iki, [kitap(tmp_path / "a.xlsx", "H", "a"), kitap(tmp_path / "b.xlsx", "H", "b")])
    assert "tasima_eksik_olabilir" in [i.code for i in tasima.tasi(k, iki, CFG)]


def test_kac_haftadir_tasindigi_birikir(hafta, tmp_path):
    zp, k = hafta
    tasima.tasi(k, zp, CFG)
    ikinci = tmp_path / "ikinci.zip"
    with zipfile.ZipFile(ikinci, "w"):
        pass
    tasima.pakete_ekle(ikinci, klasor=k)
    with zipfile.ZipFile(ikinci) as z:
        assert json.loads(z.read("_girdiler/girdiler.json"))["s.xlsx"] == {"onceki_haftadan": 1}
    k3 = tmp_path / "uc"
    k3.mkdir()
    tasima.tasi(k3, ikinci, CFG)
    assert tasima.tasinanlar(k3)["s.xlsx"]["onceki_haftadan"] == 2


def test_bozuk_ve_girdisiz_zip_blocker(tmp_path):
    k = tmp_path / "k"
    k.mkdir()
    (tmp_path / "bozuk.zip").write_text("zip değil", encoding="utf-8")
    assert tasima.tasi(k, tmp_path / "bozuk.zip", CFG)[0].severity == BLOCKER
    with zipfile.ZipFile(tmp_path / "bos.zip", "w") as z:
        z.writestr("pano.html", PANO)
    assert tasima.tasi(k, tmp_path / "bos.zip", CFG)[0].code == "onceki_zip_girdisiz"


def test_dis_klasorlu_eski_zip_ve_klasor_disina_yazmaz(tmp_path):
    k = tmp_path / "k"
    k.mkdir()
    s = kitap(tmp_path / "s.xlsx", "S")
    with zipfile.ZipFile(tmp_path / "z.zip", "w") as z:
        z.write(s, "kosu/_girdiler/s.xlsx")
        z.write(s, "../../_girdiler/kacak.xlsx")
    tasima.tasi(k, tmp_path / "z.zip", CFG)
    assert adlar(k) == {"s.xlsx", "kacak.xlsx"} and not (tmp_path.parent / "_girdiler").exists()


def test_intake_komutu_isaretler_ve_periyoda_katmaz(hafta, monkeypatch, capsys):
    zp, k = hafta
    monkeypatch.setattr(intake, "load_config", lambda: CFG)
    kitap(k / "h_7_5_3_25.xlsx", "H", "yeni")
    # taşınan dosyanın adı başka periyodu gösterse de öneri çelişmez
    with zipfile.ZipFile(zp, "a") as z:
        z.write(kitap(k.parent / "t.xlsx", "Diger"), "_girdiler/t_7_5_10_18.xlsx")
    assert intake.main([str(k), "--year", "2031", "--month", "2", "--onceki-zip", str(zp)]) == 0
    c = capsys.readouterr().out
    assert "ÖNCEKİ HAFTADAN: gecen.zip" in c and "Önceki haftadan:     ek.xlsx" in c and "3+25" in c


def test_repo_ayari():
    cfg = intake.load_config()
    assert len(cfg["haftalik_roller"]) == 5 and set(cfg["haftalik_roller"]) <= set(cfg["roles"])


def test_kalip_kosusu_girdileri_zipe_koyar_ve_panoyu_iletir(tmp_path, monkeypatch):
    from src.kalip import kos
    m, r = kitap(tmp_path / "m.xlsx", "M"), kitap(tmp_path / "r.xlsx", "R")
    pano = tmp_path / "p.html"
    pano.write_text(PANO, encoding="utf-8")
    kl = tmp_path / "kosu"

    def sahte(*a, **k):
        assert (kl / "onceki" / "1.html").read_text(encoding="utf-8") == PANO
        kos.paketle(kl)
        return {"lines": [{"row": 1}], "issues": []}
    monkeypatch.setattr(kos, "calistir", sahte)
    assert kos.main(["--aylik-model", str(m), "--forecast-raw", str(r), "--year", "2031", "--month", "2",
                     "--klasor", str(kl), "--onceki-pano", str(pano)]) == 0
    with zipfile.ZipFile(kl / "kosu.zip") as z:
        assert {"_girdiler/m.xlsx", "_girdiler/r.xlsx"} <= set(z.namelist())

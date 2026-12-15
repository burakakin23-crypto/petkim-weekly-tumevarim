from src.common import BLOCKER, INFO, WARNING, Issue
from src.outputs import ust_blok as ub

MD = """# Açık Sorular
| # | Soru | Etiket | İlgili input | Açılış tarihi |
|---|---|---|---|---|
| 7 | Sentetik soru bir | [Kullanıcı] | X | 04.03.2031 |
| 9 | Sentetik soru iki | [Petkim ekibine sorulacak] (planlama) | Y | 01.02.2031 |
| 12 | Sentetik soru üç | [Kullanıcı] + [Petkim ekibine sorulacak] | Z | 09.03.2031 |
| 15 | Sentetik soru dört | [Petkim ekibine sorulacak] (planlama) | Y | 20.02.2031 |
"""


def _durumlar(akis):
    return {a["ad"]: a["durum"] for a in akis}


def test_onay_kodu_yoksa_onayli_sayilmaz():
    assert ub.onay_durumu([Issue(INFO, "stok_eksi_yok", "x")])[0] == ub.BILINMIYOR
    assert ub.onay_durumu([Issue(INFO, "intake_onayi", "x")])[0] == ub.TAMAM
    assert ub.onay_durumu([Issue(BLOCKER, "intake_onayi_farkli", "x")])[0] == ub.HATA


def test_akis_yalniz_calisan_adimlar_ve_kurulmadi_cipleri():
    issues = [Issue(INFO, "intake_onayi", "x"), Issue(WARNING, "model_alt_karma_sablon_yok", "x"),
              Issue(WARNING, "stok_eksi", "x")]
    d = _durumlar(ub.akis(issues, pl_satiri=40))
    assert d == {"Onay": ub.TAMAM, "Model Alt üretimi": ub.UYARI, "Koşu": ub.TAMAM, "Stok kontrolü": ub.UYARI,
                 "Bağımsız not": ub.KURULMADI, "motor_b": ub.KURULMADI, "hakem": ub.KURULMADI}


def test_kosu_pl_uretmediyse_sonraki_adim_tamam_gorunmez():
    d = _durumlar(ub.akis([Issue(BLOCKER, "tarif_baska_ay", "x")], pl_satiri=0))
    assert d["Model Alt üretimi"] == ub.HATA and d["Koşu"] == ub.HATA and d["Stok kontrolü"] == ub.BILINMIYOR


def test_stok_kontrolu_bulgu_yazmadiysa_tamam_sayilmaz():
    d = _durumlar(ub.akis([Issue(INFO, "intake_onayi", "x")], pl_satiri=10))
    assert d["Stok kontrolü"] == ub.BILINMIYOR
    d = _durumlar(ub.akis([Issue(INFO, "stok_eksi_yok", "x")], pl_satiri=10))
    assert d["Stok kontrolü"] == ub.TAMAM


def test_bagimsiz_not_pakette_ise_tamam():
    assert _durumlar(ub.akis([], 5, bagimsiz_not=True))["Bağımsız not"] == ub.TAMAM


def test_acik_sorular_kutusu():
    k = ub.acik_sorular(MD)
    assert k["toplam"] == 4
    s = {x["sahip"]: x for x in k["sahipler"]}
    assert s["Kullanıcı"]["acik"] == 2 and s["Kullanıcı"]["en_eski"] == "04.03.2031"
    assert s["Petkim ekibi – planlama"]["numaralar"] == [9, 15] and s["Petkim ekibi – planlama"]["en_eski"] == "01.02.2031"
    assert s["Petkim ekibi"]["numaralar"] == [12]                       # ortak soru iki sahipte de sayılır, toplamda bir kez


def test_ust_blok_sozlugu():
    b = ub.ust_blok(2031, 3, "2+29_v1", "PETKIM_2031-03_2+29_v1_run1", "aylik.xlsb",
                    [Issue(INFO, "intake_onayi", "x"), Issue(WARNING, "stok_eksi", "x")], 30, MD, deneme=True)
    assert b["baslik"]["ay"] == "2031-03" and b["baslik"]["onay"] == ub.TAMAM and b["deneme"] is True
    assert b["bulgular"] == {"Blocker": 0, "Warning": 1, "Info": 1} and b["sorular"]["toplam"] == 4


def test_gercek_acik_sorular_dosyasi_okunur():
    from pathlib import Path
    k = ub.acik_sorular(Path("ACIK_SORULAR.md").read_text(encoding="utf-8"))
    assert k["toplam"] > 0 and all(x["acik"] == len(x["numaralar"]) for x in k["sahipler"])


def test_iki_ekipli_soru_iki_ekipte_de_sayilir():
    md = "| 3 | Sentetik | [Petkim ekibine sorulacak] (bütçe, planlama) | X | 02.02.2031 |\n| 4 | Sentetik | [Petkim ekibine sorulacak] (planlama, bütçe) | X | 03.02.2031 |\n"
    k = ub.acik_sorular(md)
    assert k["toplam"] == 2 and {x["sahip"]: x["acik"] for x in k["sahipler"]} == {"Petkim ekibi – bütçe": 2, "Petkim ekibi – planlama": 2}

"""Bağımsızlık kapısı – sentetik."""
from src import kapi


def test_hazirlik_siniflari_ve_sozlesme():
    h = {"EBITDA": [{"sinif": "girdi", "sayfa": "S", "hucre": "A1"}, {"sinif": "elle", "sayfa": "S", "hucre": "A2", "etiket": "Fiyat"}],
         "Satış": [{"sinif": "girdi", "sayfa": "S", "hucre": "A1"}, {"sinif": "bos_aralik", "sayfa": "S", "hucre": "A3"}]}
    k = kapi.hazirlik(h)
    assert not k["hazir"] and k["acik_hedef"] == 1 and k["hedefler"]["EBITDA"]["siniflar"] == {"elle": 1}
    soz = {("S", "", "Fiyat"): {"kaynak": "aylık model", "sahip": "planlama", "donem_bas": "2031-01", "donem_son": "2031-12"}}
    assert kapi.hazirlik(h, soz, 2031, 5)["hazir"]
    assert not kapi.hazirlik(h, soz, 2032, 1)["hazir"]                       # dönemi dolmuş sözleşme çözümlü değil
    eksik = {("S", "", "Fiyat"): {"kaynak": "aylık model", "donem_bas": "2031-01", "donem_son": "2031-12"}}
    assert not kapi.hazirlik(h, eksik, 2031, 5)["hazir"]                     # sahip yok
    assert not kapi.hazirlik({"X": [{"sinif": "yeni_sinif"}]})["hazir"]       # bilinmeyen sınıf açık
    assert not kapi.hazirlik({})["hazir"]


def test_girdi_kaynagi_elle_ise_acik():
    h = {"EBITDA": [{"sinif": "girdi", "sayfa": "S", "hucre": "A1", "kaynak_turu": "elle"},
                    {"sinif": "girdi", "sayfa": "S", "hucre": "A2", "kaynak_turu": "formul"}]}
    k = kapi.hazirlik(h)
    assert k["hedefler"]["EBITDA"] == {"acik": 1, "cozumlu": 1, "siniflar": {"girdi_kaynagi_elle": 1}}


def test_bos_etiket_ve_belirsiz_anahtar_eslesmez():
    soz = {("S", "", "Fiyat"): {"kaynak": "k", "sahip": "s", "donem_bas": "2031-01", "donem_son": "2031-12"}}
    bos = {"X": [{"sinif": "elle", "sayfa": "S", "hucre": "A9", "etiket": ""}]}
    assert not kapi.hazirlik(bos, soz, 2031, 5)["hazir"]
    iki = {"X": [{"sinif": "elle", "sayfa": "S", "hucre": "A2", "etiket": "Fiyat"},
                 {"sinif": "elle", "sayfa": "S", "hucre": "A7", "etiket": "Fiyat"}]}       # aynı etiket iki satırda
    assert kapi.hazirlik(iki, soz, 2031, 5)["hedefler"]["X"]["acik"] == 2


def test_temiz_kosu_tek_tanim():
    assert kapi.temiz_kosu([("model_alt", "a.xlsx")], {"girdi": 3, "hesaplandi": 5}, izinli={"model_alt"})["modelsiz"]
    assert not kapi.temiz_kosu([("model_alt", "a.xlsx")], {"girdi": 3})["modelsiz"]           # izin listesi yok (K-G10)
    assert not kapi.temiz_kosu(None, {"girdi": 3}, izinli={"model_alt"})["modelsiz"]         # erişim kaydı yok
    assert not kapi.temiz_kosu([], {"girdi": 3, "belirsiz": 1}, izinli=set())["modelsiz"]    # çift etiket açık
    assert not kapi.temiz_kosu([("?", "kopya.xlsx")], {"girdi": 3})["modelsiz"]               # bilinmeyen dosya
    assert not kapi.temiz_kosu([("rapor", "r.xlsx")], {"girdi": 3}, izinli={"model_alt"})["modelsiz"]   # izin listesi
    assert not kapi.temiz_kosu([("ana_model", "m.xlsx")], {"girdi": 3})["modelsiz"]
    t = kapi.temiz_kosu([], {"girdi": 3, "model_hucresi": 1, "varsayilan": 0})
    assert not t["modelsiz"] and t["acik_degerler"] == {"model_hucresi": 1}
    assert not kapi.temiz_kosu([], {}, izinli=set())["modelsiz"]


def test_elle_zincir_ve_kanit_kapidan_okur():
    from src.model_kod.elle_pl import kaynak_sayaci
    assert kaynak_sayaci({"elle": 2, "girdi": 1, "model_hucresi": 0, "elle_satir_model_hucresi_girdisi": 4}) == \
        {"hesaplandi": 2, "girdi": 1, "model_hucresi": 4}

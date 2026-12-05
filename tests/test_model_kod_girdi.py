from src.model_kod import girdi


def test_baglanti_esleme_ve_sabit():
    sayfalar = {"M": {"A1": ("='[2]Gir'!B3", 1.0), "A2": ("=A1*2", 2.0), "A3": ("='[5]Eski'!C1", 4.0)}}
    bag = girdi.baglantilar(sayfalar)
    assert bag == {2: [("M", "A1", "Gir", "B3")], 5: [("M", "A3", "Eski", "C1")]}
    dosyalar = {"girdi.xlsx": {"Gir", "X"}, "model.xlsx": {"Gir", "Eski"}}
    es = girdi.esle({}, dosyalar, bag, haric={"model.xlsx"})
    assert es == {2: "girdi.xlsx"}          # 5 eşlenmez: tek aday koşulan model
    sab = girdi.sabitler(bag, es, {"girdi.xlsx": {"Gir": {"B3": 7.0}}})
    assert sab == {("M", "A1"): 7.0}


def test_iki_aday_eslenmez():
    bag = {1: [("M", "A1", "Gir", "B1")]}
    assert girdi.esle({}, {"a.xlsx": {"Gir"}, "b.xlsx": {"Gir"}}, bag) == {}

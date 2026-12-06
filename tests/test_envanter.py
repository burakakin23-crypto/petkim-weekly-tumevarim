"""Girdi envanteri – sentetik model."""
from src.engine_a import envanter


def test_envanter_siniflari():
    S = {"M-X": {"H4": (None, "Period type"), "U4": (None, "Actual"), "V4": (None, "Forecast"),
                 "B10": (None, "Fiyat"), "V10": (None, 5.0), "U10": (None, 4.0),
                 "B11": (None, "Bağlı"), "V11": ("=[1]Girdi!C3", 2.0),
                 "B12": (None, "Çarpan"), "V12": ("=V10*1.07", 0.0),
                 "B13": (None, "Toplam"), "V13": ("=V10+V11", 0.0),
                 "B14": (None, "Dış"), "V14": ("=[2]Bütçe!D9", 0.0),
                 "B15": (None, "Ad"), "V15": (None, "LDPE")}}
    ma = {"sayfalar": S, "model_adi": "m.xlsx", "kaynak": {("M-X", "V11"): ("alt.xlsx", "Girdi", "C3")}}
    z = {("m.xlsx", "M-X", r) for r in ("V10", "U10", "V11", "V12", "V13", "V14", "V15")} | {("alt.xlsx", "Girdi", "C3")}
    L = {x["hucre"]: x for x in envanter.envanter(ma, z)}
    assert L["V10"]["sinif"] == "elle" and L["V10"]["etiket"] == "Fiyat" and L["V10"]["kolon_turu"] == "Forecast"
    assert L["U10"]["sinif"] == "gerceklesen"
    assert L["V11"]["sinif"] == "girdi" and L["V11"]["kaynak"] == "alt.xlsx!Girdi!C3"
    assert L["V12"]["sinif"] == "formul_sabiti"
    assert "V13" not in L                      # hesaplanan, yaprak değil
    assert L["V14"]["sinif"] == "paket_disi" and L["V15"]["sinif"] == "etiket"
    assert envanter.ozet(list(L.values()))["sinif"]["elle"] == 1

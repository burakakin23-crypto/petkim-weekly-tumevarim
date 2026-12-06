"""Girdi envanteri – sentetik model."""
from src.engine_a import envanter


def test_envanter_siniflari():
    S = {"M-X": {"H4": (None, "Period type"), "U4": (None, "Actual"), "V4": (None, "Forecast"),
                 "B10": (None, "Fiyat"), "V10": (None, 5.0), "U10": (None, 4.0),
                 "B11": (None, "Bağlı"), "V11": ("=[1]Girdi!C3", 2.0),
                 "B12": (None, "Çarpan"), "V12": ("=V10*1.07", 0.0),
                 "B13": (None, "Toplam"), "V13": ("=V10+V11", 0.0),
                 "B14": (None, "Dış"), "V14": ("=[2]Bütçe!D9", 0.0),
                 "B15": (None, "Ad"), "V15": (None, "LDPE"),
                 "B16": (None, "Karma"), "V16": ("=[1]Girdi!C4*2", 0.0),
                 "B17": (None, "Boş")}}
    ma = {"sayfalar": S, "model_adi": "m.xlsx", "kaynak": {("M-X", "V11"): ("alt.xlsx", "Girdi", "C3")}, "kitap": {1: "alt.xlsx"}}
    z = {("m.xlsx", "M-X", r) for r in ("V10", "U10", "V11", "V12", "V13", "V14", "V15", "V16", "V17")} | {("alt.xlsx", "Girdi", "C3")}
    L = {x["hucre"]: x for x in envanter.envanter(ma, z, tek={("M-X", r) for r in ("V10", "V17")})}
    assert L["V10"]["sinif"] == "elle" and L["V10"]["etiket"] == "Fiyat" and L["V10"]["kolon_turu"] == "Forecast"
    assert L["U10"]["sinif"] == "gerceklesen"
    assert L["V11"]["sinif"] == "girdi" and L["V11"]["kaynak"] == "alt.xlsx!Girdi!C3"
    assert L["V12"]["sinif"] == "formul_sabiti"
    assert "V13" not in L                      # hesaplanan, yaprak değil
    assert L["V14"]["sinif"] == "paket_disi" and L["V15"]["sinif"] == "etiket"
    assert L["V16"]["sinif"] == "karma" and L["V16"]["kaynak"] == "alt.xlsx"
    assert L["V17"]["sinif"] == "bos_tek"
    assert envanter.envanter(ma, {("m.xlsx", "M-X", "V17")}, tek=set())[0]["sinif"] == "bos_aralik"
    envanter.ikinci_kat(list(L.values()), {"alt.xlsx": {"Girdi": {"C3": ("=[3]X!A1", 2.0)}}})
    assert L["V11"]["kaynak_turu"] == "dis_baglanti"
    envanter.ikinci_kat([L["V11"]], {"alt.xlsx": {"Girdi": {"C3": ("=[3]X!A1", 2.0)}}}, {"alt.xlsx": {3}})
    assert L["V11"]["kaynak_turu"] == "paket_disi"
    L["V11"]["kaynak_turu"] = "dis_baglanti"
    o = envanter.ozet(list(L.values()))
    assert o["sinif"]["elle"] == 1 and o["kaynak_turu"] == {"dis_baglanti": 1} and o["formul_sabiti_desen"] == 1

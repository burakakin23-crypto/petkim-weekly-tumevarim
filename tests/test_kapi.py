"""Bağımsızlık kapısı – sentetik."""
from src import kapi


def test_kapi_tek_tanim():
    h = {"EBITDA": [{"sinif": "girdi", "sayfa": "S", "hucre": "A1"}, {"sinif": "elle", "sayfa": "S", "hucre": "A2"}],
         "Satış": [{"sinif": "girdi", "sayfa": "S", "hucre": "A1"}, {"sinif": "bos_aralik", "sayfa": "S", "hucre": "A3"}]}
    k = kapi.kapi([("model_alt", "alt.xlsx")], h)
    assert not k["modelsiz"] and k["acik_hedef"] == 1 and k["hedefler"]["EBITDA"]["siniflar"] == {"elle": 1}
    k = kapi.kapi([("model_alt", "alt.xlsx")], h, sozlesmeli={("S", "A2")})
    assert k["modelsiz"] and k["kapali_hedef"] == 2
    assert not kapi.kapi([("ana_model", "m.xlsx")], h, sozlesmeli={("S", "A2")})["modelsiz"]   # yasak dosya açıldı
    assert not kapi.kapi([], {"X": [{"sinif": "yeni_sinif"}]})["modelsiz"]                       # bilinmeyen sınıf açık
    assert not kapi.kapi([], {})["modelsiz"]                                                     # hedefsiz kapı açılmaz

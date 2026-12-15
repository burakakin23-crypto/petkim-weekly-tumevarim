"""Hakem çekirdeği – sentetik."""
from src.referee import hakem as h
from src.referee.hakem import Aciklama


def _kodlar(sonuc):
    return [i.code for i in sonuc["issues"]]


def test_tolerans_tanimsizsa_blocker_varsayilan_yok():
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 100.0}, [], None)
    assert not s["kapi"] and _kodlar(s) == ["hakem_toleransi_tanimsiz"]


def test_fark_aciklamayla_kapanir_sinif_bazinda():
    a, b = {"Gelir": 100.0, "Maliyet": -60.0}, {"Gelir": 108.0, "Maliyet": -60.0}
    s = h.yargila(a, b, [Aciklama("Gelir", h.F2, 5.0, "modele akmayan hacim", "ham dosya"),
                         Aciklama("Gelir", h.F1, 3.0, "yöntem")], tolerans=0.5)
    gelir = s["satirlar"][0]
    assert gelir["fark"] == 8.0 and gelir["aciklanamayan"] == 0.0 and gelir["sinif"] == {"F1": 3.0, "F2": 5.0}
    assert s["kapi"] and "hakem_kapi_acik" in _kodlar(s)


def test_aciklanamayan_fark_kapiyi_kapatir():
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 108.0}, [Aciklama("Gelir", h.F2, 5.0, "kısmi")], tolerans=0.5)
    assert not s["kapi"] and "hakem_aciklanamayan" in _kodlar(s) and s["satirlar"][0]["aciklanamayan"] == 3.0


def test_iki_hesap_ayni_yanlisi_yaparsa_hakem_goremez_bu_test_siniri_kaydeder():
    """Ortak girdi hatası: A ve B aynı yanlış değeri okursa fark sıfırdır ve kapı açık kalır.
    Hakem tek başına girdi doğruluğunun kanıtı değildir (ortak gece oturumu, STAR'ın tespiti)."""
    s = h.yargila({"Gelir": 90.0}, {"Gelir": 90.0}, [], tolerans=0.5)
    assert s["kapi"] and s["satirlar"][0]["fark"] == 0.0


def test_satir_tek_tarafta_ise_kiyaslanmaz_uyari():
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 100.0, "Katkı": 4.0}, [], tolerans=0.5)
    assert s["kapi"] and "hakem_satir_tek_tarafta" in _kodlar(s) and s["satirlar"][1]["fark"] is None


def test_f3_ekibe_sorulur_gecersiz_sinif_blocker():
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 102.0}, [Aciklama("Gelir", h.F3, 2.0, "elle sayı")], tolerans=0.5)
    assert s["kapi"] and "hakem_f3" in _kodlar(s)
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 102.0}, [Aciklama("Gelir", "F9", 2.0, "x")], tolerans=0.5)
    assert not s["kapi"] and "hakem_sinif_gecersiz" in _kodlar(s)


def test_aciklama_olmayan_satira_yazilmissa_uyari():
    s = h.yargila({"Gelir": 100.0}, {"Gelir": 100.0}, [Aciklama("Yok", h.F1, 1.0, "x")], tolerans=0.5)
    assert "hakem_aciklama_satirsiz" in _kodlar(s)


def test_tek_tarafli_kalemler_esleme_uydurulmaz():
    a, b = {"ÜRÜN A": 70.0, "ÜRÜN C": 5.0}, {"ÜRÜN A": 70.0, "MB 1": 4.0, "Ürün C (ham ad)": 5.0}
    assert h.tek_tarafli_kalemler(a, b) == {"yalniz_b": ["MB 1", "Ürün C (ham ad)"], "yalniz_a": ["ÜRÜN C"]}
    assert h.tek_tarafli_kalemler(a, b, {"Ürün C (ham ad)": "ÜRÜN C"}) == {"yalniz_b": ["MB 1"], "yalniz_a": []}

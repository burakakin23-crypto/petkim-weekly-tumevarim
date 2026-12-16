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


def test_yanlis_sinifla_ama_aritmetik_kapanan_fark_hakemde_gorunmez_sinir():
    """Sınıf dışarıdan verilir. Yanlış sınıflı ama tutarı farkı kapatan açıklama kapıyı açar; hakem sınıfın
    doğruluğunu sınayamaz. Elindeki tek koruma kaynağı istemektir (kaynaksız açıklama uyarı olur)."""
    a, b = {"Gelir": 100.0}, {"Gelir": 104.0}
    dogru = h.yargila(a, b, [Aciklama("Gelir", h.F3, 4.0, "model hatası şüphesi", "sayfa!hücre")], tolerans=0.5)
    yanlis = h.yargila(a, b, [Aciklama("Gelir", h.F1, 4.0, "yöntem denmiş", "sayfa!hücre")], tolerans=0.5)
    assert dogru["kapi"] and yanlis["kapi"]                                  # ikisi de kapanır: sınır
    assert "hakem_f3" in _kodlar(dogru) and "hakem_f3" not in _kodlar(yanlis)  # yanlış sınıf ekibe soru üretmez
    kaynaksiz = h.yargila(a, b, [Aciklama("Gelir", h.F1, 4.0, "yöntem denmiş")], tolerans=0.5)
    assert "hakem_aciklama_kaynaksiz" in _kodlar(kaynaksiz)


def test_eksik_fiyat_geliri_dusurur_hakem_farki_aciklanmadan_kapatmaz():
    """Uçtan uca (sentetik): ham dosyada hacmi olup fiyatı olmayan satır Motor B gelirine girmez; A o satışı
    taşıyorsa fark açıklanamayan kalır ve kapı kapanır. Uyarı tek başına kapıyı etkilemez; fark etkiler."""
    from src.engine_b import gelir as g
    baslik = [
        [None, None, None, "Sales-Production", None, None, None, "Sales-Trade", None, None, None],
        [None, "Code", "Description", "Sales Price Domestic", "Sales QTY Domestic", "Sales Price Export", "Sales QTY Export",
         "Sales Price Domestic", "Sales QTY Domestic", "Sales Price Export", "Sales QTY Export"],
    ]
    satirlar = baslik + [[None, "K1", "ÜRÜN A", 10.0, 3.0, None, None, None, None, None, None],
                         [None, "K2", "ÜRÜN B", None, 2.0, None, None, None, None, None, None]]      # fiyat yok
    satis, bul = g.satislar(satirlar, "S")
    b_gelir = g.gelir(satis)["toplam"]
    assert [x.code for x in bul] == ["motor_b_gelir_fiyatsiz_hacim"] and b_gelir == 30.0
    s = h.yargila({"Gelir": 50.0}, {"Gelir": b_gelir}, [], tolerans=0.5)      # A eksik fiyatlı satışı da taşıyor
    assert not s["kapi"] and "hakem_aciklanamayan" in _kodlar(s)
    s = h.yargila({"Gelir": 50.0}, {"Gelir": b_gelir},
                  [Aciklama("Gelir", h.F3, -20.0, "ham dosyada fiyat yok", "S!E4")], tolerans=0.5)
    assert s["kapi"] and "hakem_f3" in _kodlar(s)                             # açıklanınca kapanır, ekibe soru olur

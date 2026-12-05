from src.model_kod import blok4
from src.model_kod.tesis_oku import Satir, TesisOku


def test_elle_denklemler():
    # tesis A: x_B stok fiyatıyla B tüketir, buhar yan ürününü (oran × A) kredi yazar; tesis B: sabit maliyetli
    a = TesisOku("A", 10.0, 0.0, [Satir("B", "Raw", 4.0, 0.4, 0.0, "stok", 0.0), Satir("kim", "Aux", 1.0, 0.1, 3.0, "kimyasal", 3.0)],
                 sabit=7.0, yan=[("buhar", 2.0, 0.0), ("disari", 1.0, 5.0)])
    b = TesisOku("B", 5.0, 0.0, [Satir("ham", "Raw", 5.0, 1.0, 2.0, "kimyasal", 10.0)], sabit=0.0)
    g = blok4.Girdiler({"A": a, "B": b}, {"A": ("tesis", "A"), "B": ("tesis", "B"), "buhar": ("oran_tesis", "A", 0.5)},
                       {"B": (1.0, 3.0, 5.0, 0.0, 0.0)})
    pcu, x, tur, bl = blok4.coz(g)
    assert bl is None
    assert abs(pcu["B"] - 2.0) < 1e-9
    fiyat_b = (3.0 + 2.0 * 5.0) / 6.0
    # 10·xA = 4·fiyat_b + 3 + 7 − 2·0.5·xA − 1·5
    assert abs(pcu["A"] - (4 * fiyat_b + 5.0) / 11.0) < 1e-9 and abs(x["buhar"] - 0.5 * pcu["A"]) < 1e-9


def test_kapanmazsa_blocker():
    a = TesisOku("A", 1.0, 0.0, [], sabit=1.0, yan=[("A2", 1.0, 0.0)])
    g = blok4.Girdiler({"A": a}, {"A2": ("oran_tesis", "A", -2.0)}, {})
    pcu, x, tur, bl = blok4.coz(g, max_tur=50)
    assert bl and "kapanmadı" in bl

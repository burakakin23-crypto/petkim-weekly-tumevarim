from src.model_kod.stok import hesapla


def test_agirlikli_ortalama_ve_devir():
    r = hesapla((2.0, 10.0), [
        {"prod": 3, "purch": 1, "cons": 2, "sales": 1, "uc_prod": 4, "uc_purch": 6},
        {"prod": 0, "purch": 0, "cons": 1, "sales": 0, "uc_prod": 0, "uc_purch": 0},
    ])
    a = r[0]
    assert a.unit_cost == (10 + 12 + 6) / 6
    assert a.eop_qty == 3 and abs(a.eop_value - (28 - 3 * a.unit_cost)) < 1e-9
    assert r[1].bop_qty == 3 and r[1].eop_qty == 2


def test_payda_sifir():
    r = hesapla((0.0, 0.0), [{"prod": 0, "purch": 0, "cons": 0, "sales": 0, "uc_prod": 5, "uc_purch": 5}])
    assert r[0].unit_cost == 0.0


def test_utility_arti_kapanis_sifirlanir():
    r = hesapla((0.0, 0.0), [{"prod": 5, "purch": 0, "cons": 3, "sales": 0, "uc_prod": 2, "uc_purch": 0}], utility=True)
    assert r[0].eop_qty == 0 and r[0].eop_value == 0
    r = hesapla((0.0, 0.0), [{"prod": 1, "purch": 0, "cons": 3, "sales": 0, "uc_prod": 2, "uc_purch": 0}], utility=True)
    assert r[0].eop_qty == -2

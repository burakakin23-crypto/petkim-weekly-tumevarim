"""Aylık kalıp çevirisi – sentetik veriyle (uydurma değerler)."""
from src.kalip import ay_cevir
from src.model_kod import girdi


def test_forecast_baslangici():
    s = {"Controls": {"D27": (None, "Start of forecast periods"), "F27": (None, 1.0)}}
    bul = ay_cevir.forecast_baslangici(s, 2026, 12)
    assert s["Controls"]["F27"][1] == ay_cevir._seri(__import__("datetime").date(2026, 12, 1))
    assert bul[0].severity == "Info"
    assert ay_cevir.forecast_baslangici({"Controls": {}}, 2026, 12)[0].severity == "Blocker"


def test_ad_koku_ve_esle_esitlik_bozucu():
    assert girdi.ad_koku("file:///R:/a/Hammadde%20Stok%20Envanter%20Raporu%20Ekim'26%20-%20IFRS.xlsx") == \
        girdi.ad_koku("_inputs/Hammadde Stok Envanter Raporu Kasım'26 - IFRS.xlsx")
    kit = {1: {"hedef": "Hammadde Stok Envanter Raporu Ekim'26 - IFRS.xlsx"},
           3: {"hedef": "Yarımamul Stok Envanter Raporu Ekim'26 - IFRS.xlsx"}}
    dosyalar = {"H Kasım.xlsx": {"Özet"}, "Hammadde Stok Envanter Raporu Kasım'26 - IFRS.xlsx": {"Özet", "Ham"},
                "Yarımamul Stok Envanter Raporu Kasım'26 - IFRS.xlsx": {"Özet", "Ham"}}
    bag = {1: [("Inv Inputs", "F1", "Özet", "A1")], 3: [("Inv Inputs", "F2", "Özet", "A1")]}
    kayit = []
    es = girdi.esle(kit, dosyalar, bag, ad_ile=kayit)
    assert es[1].startswith("Hammadde") and es[3].startswith("Yarımamul") and len(kayit) == 2


def test_stok_kolonlari_rolle(monkeypatch):
    inv = {"D7": (None, "Toluene"), "F7": ("=[3]Özet!$P$7", 0.0), "G7": ("=[3]Özet!$R$7", 0.0),
           "D8": (None, "Benzene"), "F8": ("=[3]Özet!$P$8+[3]Özet!$P$9", 0.0),
           "G8": ("=([3]Özet!$P$8*[3]Özet!$R$8)/SUM([3]Özet!$P$8:$P$9)", 0.0)}
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {3: {"hedef": "Yarımamul Stok Envanter Raporu Ekim'26.xlsx"}})
    rapor = {"Özet": {"Q2": (None, "ÜRÜN ADI1"), "R2": (None, "ÜRÜN ADI2"), "S2": (None, " DS Stok Mk"),
                      "T2": (None, " DS Stok Tut TL"), "U2": (None, "DS Stok Birim Maliyet"),
                      "N2": (None, "DS Stok Mk"), "R7": (None, "TOLUEN"), "R8": (None, "BENZEN")}}
    s = {"Inv Inputs": inv}
    bul = ay_cevir.stok_baglantilari(s, "m.xlsx", {"Yarımamul Stok Envanter Raporu Kasım'26.xlsx": rapor})
    assert inv["F7"][0] == "=[3]Özet!$S$7" and inv["G7"][0] == "=[3]Özet!$U$7"
    assert inv["F8"][0] == "=[3]Özet!$S$8+[3]Özet!$S$9"
    assert inv["G8"][0] == "=([3]Özet!$S$8*[3]Özet!$U$8)/SUM([3]Özet!$S$8:$S$9)"
    assert not any(b.severity == "Blocker" for b in bul)
    assert any(b.code == "kalip_stok_eslesme" for b in bul)
    # rapor satırı boşsa uyarı
    del rapor["Özet"]["R7"]
    inv["F7"] = ("=[3]Özet!$P$7", 0.0)
    bul = ay_cevir.stok_baglantilari({"Inv Inputs": inv}, "m.xlsx", {"Yarımamul Stok Envanter Raporu Kasım'26.xlsx": rapor})
    assert any(b.code == "kalip_stok_ad" for b in bul)
    # rol başlığı olmayan rapor: kolonlar korunur, uyarı
    inv2 = {"D7": (None, "Naphtha"), "F7": ("=[3]Özet!$E$7", 0.0), "G7": ("=[3]Özet!$F$7", 0.0)}
    bul = ay_cevir.stok_baglantilari({"Inv Inputs": inv2}, "m.xlsx",
                                     {"Yarımamul Stok Envanter Raporu Kasım'26.xlsx": {"Özet": {"E2": (None, "Kapanış")}}})
    assert inv2["F7"][0] == "=[3]Özet!$E$7" and any(b.code == "kalip_stok_duzen" for b in bul)


def test_eski_roller_formul_yapisindan():
    inv = {"F5": ("=SUM('[2]Özet - Ürün Kırılımı'!$R$4:$R$6)", 0.0),
           "G5": ("=('[2]Özet - Ürün Kırılımı'!$R$4*'[2]Özet - Ürün Kırılımı'!$T$4)/F5", 0.0),
           "G6": ("=+[1]Özet!$E$6/[1]Özet!$C$6", 0.0)}
    r = ay_cevir.eski_rolleri(inv, {1, 2})
    assert r[(2, "Özet - Ürün Kırılımı")] == {"R": "miktar", "T": "birim"}
    assert r[(1, "Özet")] == {"C": "miktar", "E": "tutar"}


def test_karma_formul_rolle_cevrilir(monkeypatch):
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {2: {"hedef": "Mamul Stok Envanter Raporu Ekim'26.xlsx"}})
    inv = {"D5": (None, "LDPE"), "F5": ("=SUM('[2]Özet - Ürün Kırılımı'!$R$4:$R$6)", 0.0),
           "G5": ("=('[2]Özet - Ürün Kırılımı'!$R$4*'[2]Özet - Ürün Kırılımı'!$T$4)/F5", 0.0)}
    rapor = {"Özet - Ürün Kırılımı": {"S2": (None, " DS Stok Mk"), "T2": (None, "DS Stok Tut"), "U2": (None, "DS Stok Bir")}}
    ay_cevir.stok_baglantilari({"Inv Inputs": inv}, "m.xlsx", {"Mamul Stok Envanter Raporu Kasım'26.xlsx": rapor})
    assert inv["F5"][0] == "=SUM('[2]Özet - Ürün Kırılımı'!$S$4:$S$6)"
    assert inv["G5"][0] == "=('[2]Özet - Ürün Kırılımı'!$S$4*'[2]Özet - Ürün Kırılımı'!$U$4)/F5"


def test_star_pay_net_kardan(monkeypatch):
    import datetime as dt
    from src.kalip import star_pay
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {26: {"hedef": "10 2 STAR Consolidated EBITDA%26Net Income.xlsx"}})
    s = {"M-TDP": {"V50": ("=[26]2026B_2026F!$AX$32*1000000*0.12", 0.0), "U50": ("=[26]2026B_2026F!$AT$32*1000000*0.12", 0.0)}}
    star = {"PL": {"O2": (None, dt.datetime(2030, 3, 1)), "N2": (None, dt.datetime(2030, 2, 1)),
                   "B21": (None, "Net Profit"), "C21": (None, "USD mn"), "O21": (None, 2.5), "N21": (None, 9.0)}}
    bul = star_pay.uygula(s, "m.xlsx", "V", 2030, 3, star)
    assert s["M-TDP"]["V50"][0] == "=2.5*1000000*0.12" and s["M-TDP"]["U50"][0].startswith("=[26]")
    assert bul[0].code == "star_pay"
    # birim farklıysa Blocker; dosya yoksa uyarı
    star["PL"]["C21"] = (None, "USD")
    s["M-TDP"]["V50"] = ("=[26]2026B_2026F!$AX$32*1000000*0.12", 0.0)
    assert star_pay.uygula(s, "m.xlsx", "V", 2030, 3, star)[0].code == "star_pay_birim"
    assert star_pay.uygula(s, "m.xlsx", "V", 2030, 3, None)[0].code == "star_pay_girdi_yok"


def test_pl_xlsx_ve_paket(tmp_path):
    import zipfile
    from src.kalip import kos
    kos.pl_xlsx([{"row": 5, "label": "EBITDA", "value": 1.0}], tmp_path / "PL.xlsx", 2030, 3)
    (tmp_path / "pano.html").write_text("<html></html>")
    zp = kos.paketle(tmp_path)
    assert sorted(zipfile.ZipFile(zp).namelist()) == ["PL.xlsx", "pano.html"]

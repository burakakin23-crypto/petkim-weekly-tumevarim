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


def test_ithal_etilen_katsayisi_kurali():
    from src.kalip import ay_cevir
    s = {"M-Op Inputs": {
            "D10": (None, "LDPE"), "F10": (None, "Products"), "V10": ("='[5]M-Op Inputs'!V10", None),
            "D20": (None, "Ethylene"), "F20": (None, "Products"), "V20": ("='[5]M-Op Inputs'!V20", None),
            "D21": (None, "Imported Ethylene"), "F21": (None, "Raw Materials"), "V21": ("=1-V20", None),
            # başka tesis: ithal etilen satırı var ama ana ürün farklı – dokunulmaz
            "D30": (None, "LDPE-T"), "F30": (None, "Products"),
            "D40": (None, "Ethylene"), "F40": (None, "Products"), "V40": ("='[5]M-Op Inputs'!V40", None),
            "D41": (None, "Imported Ethylene"), "F41": (None, "Raw Materials"), "V41": ("=1-V40", None)},
         "M-Purchases": {"D7": (None, "Imported Ethylene"), "V7": ("='[5]M-Purchases'!V7", None),
                         "D9": ("=D7", "Imported Ethylene")}}
    b = ay_cevir.ithal_etilen_katsayisi(s, "V")
    assert [i.code for i in b] == ["kalip_ithal_etilen"] and b[0].severity == "Info"
    assert s["M-Op Inputs"]["V21"][0] == "=IFERROR('M-Purchases'!V7/V10,0)"
    assert s["M-Op Inputs"]["V20"][0] == "='[5]M-Op Inputs'!V20-V21"
    assert s["M-Op Inputs"]["V41"][0] == "=1-V40"
    ay_cevir.ithal_etilen_katsayisi(s, "V")                      # ikinci kez uygulanınca yinelenmez
    assert s["M-Op Inputs"]["V20"][0] == "='[5]M-Op Inputs'!V20-V21"


def test_ithal_etilen_yapi_tutmazsa_uygulanmaz():
    from src.kalip import ay_cevir
    s = {"M-Op Inputs": {"D21": (None, "Imported Ethylene"), "F21": (None, "Raw Materials"), "V21": ("=1-V20", None),
                         "D20": (None, "Başka")}, "M-Purchases": {"D7": (None, "Imported Ethylene")}}
    b = ay_cevir.ithal_etilen_katsayisi(s, "V")
    assert b[0].severity == "Warning" and s["M-Op Inputs"]["V21"][0] == "=1-V20"
    assert ay_cevir.ithal_etilen_katsayisi(s, None)[0].severity == "Warning"


def test_stok_ekle_formulu_korur():
    from src.kalip import ay_cevir
    s = {ay_cevir.STOK_SAYFASI: {"F5": ("=[1]Özet!$C$10", None), "F6": (None, 2.0)}}
    ay_cevir.stok_ekle(s, {"F5": 1.5, "F6": 3.0, "F7": 4.0})
    inv = s[ay_cevir.STOK_SAYFASI]
    assert inv["F5"][0] == "=([1]Özet!$C$10)+1.5" and inv["F6"] == (None, 5.0) and inv["F7"] == (None, 4.0)


def test_eksi_stok_kapat_dongusu():
    from src.common import WARNING, Issue
    from src.kalip import ay_cevir, kos
    ekler, cagri = {}, []

    def kos_bir():
        cagri.append(dict(ekler))
        acik = 7.0 - ekler.get("F5", 0.0)                         # ekleme kapanışı aynı miktarda yükseltir
        iss = [Issue(WARNING, "stok_eksi", "x", "M-Inv!V4", {"kalem": "Ürün", "kapanis": -acik, "hareket": {},
                     "acilis_sayfa": ay_cevir.STOK_SAYFASI, "acilis_hucre": "F5",
                     "acilis_birim_maliyeti_var": False})] if acik > 0 else []
        iss.append(Issue(WARNING, "stok_eksi", "y", "M-Inv!V9", {"kalem": "Bağsız", "kapanis": -1.0}))   # açılış hücresi yok
        return {"lines": [{"row": 1, "value": len(cagri)}], "issues": iss}

    s = kos.eksi_stok_kapat(kos_bir, ekler, log=lambda m: None)
    assert cagri == [{}, {"F5": 7.0}] and ekler == {"F5": 7.0}
    kod = [i.code for i in s["issues"]]
    assert kod == ["stok_eksi", "stok_eksi_kapatildi"]            # bağsız kalem bildirilmeye devam eder
    k = s["issues"][-1]
    assert k.data["kalemler"][0]["eklenen"] == 7.0 and k.data["ekleme_oncesi_pl"] == [{"row": 1, "value": 1}]
    assert "maliyetsiz" in k.message and "7" not in k.message


def test_eksi_yoksa_tek_kosu():
    from src.kalip import kos
    n = []
    s = kos.eksi_stok_kapat(lambda: n.append(1) or {"lines": [], "issues": []}, {}, log=lambda m: None)
    assert len(n) == 1 and s["issues"] == []


# --- kalıp koşusunun onay kapısı ---------------------------------------------------------------------------------
def _girdi_seti(tmp_path):
    from pathlib import Path
    d = {}
    for ad in ("aylik.xlsb", "forecast.xlsx", "uretim.xlsx", "stok1.xlsx", "ek.xlsx"):
        (tmp_path / ad).write_bytes(("sentetik " + ad).encode())
        d[ad] = tmp_path / ad
    return d


def _kos(tmp_path, d, surum="2+28_v1", kok=None):
    from src.kalip import kos
    return kos.calistir(d["aylik.xlsb"], 2031, 9, "config/model_alt_tarif.json", {"forecast": d["forecast.xlsx"], "uretim": d["uretim.xlsx"],
                        "gaz": None}, [d["stok1.xlsx"]], [d["ek.xlsx"]], tmp_path / "kosu", log=lambda m: None, surum=surum,
                        onay_kok=kok or tmp_path / "onay")


def test_girdi_dosyalari_roller(tmp_path):
    from src.kalip import kos
    d = _girdi_seti(tmp_path)
    roller = kos.girdi_dosyalari(d["aylik.xlsb"], {"forecast": d["forecast.xlsx"], "gaz": None}, [d["stok1.xlsx"]], [d["ek.xlsx"]], d["uretim.xlsx"])
    assert set(roller) == {"aylik_model", "forecast", "stok_raporu_1", "ek_girdi_1", "star_sonuc"}      # boş rol listeye girmez


def test_kalip_onaysiz_paket_yazmaz(tmp_path):
    d = _girdi_seti(tmp_path)
    s = _kos(tmp_path, d)
    assert [i.code for i in s["issues"]] == ["intake_onayi_yok"] and s["onaysiz"] and s["lines"] == []
    assert not (tmp_path / "kosu").exists()                    # klasör, pano, paket yok


def test_kalip_surum_yoksa_blocker(tmp_path):
    d = _girdi_seti(tmp_path)
    s = _kos(tmp_path, d, surum=None)
    assert s["issues"][0].code == "intake_onayi_yok" and not (tmp_path / "kosu").exists()


def test_kalip_onaydan_sonra_degisen_ya_da_eklenen_dosya(tmp_path):
    from src import intake_kontrol as ik
    from src.kalip import kos
    d = _girdi_seti(tmp_path)
    dosyalar = kos.girdi_dosyalari(d["aylik.xlsb"], {"forecast": d["forecast.xlsx"], "uretim": d["uretim.xlsx"]}, [d["stok1.xlsx"]], [d["ek.xlsx"]])
    ik.onay_yaz(list(dosyalar.values()), {p.name: r for r, p in dosyalar.items()}, 2031, 9, "2+28_v1", tmp_path / "onay")
    assert kos.onay_kapisi(dosyalar, 2031, 9, "2+28_v1", tmp_path / "onay")[0].code == "intake_onayi"     # onaylı set geçer
    assert kos.onay_kapisi(dosyalar, 2031, 9, "9+21_v1", tmp_path / "onay")[0].code == "intake_onayi_yok"  # başka periyodun onayı geçmez
    d["forecast.xlsx"].write_bytes(b"degisti")
    s = _kos(tmp_path, d)
    assert s["issues"][0].code == "intake_onayi_farkli" and not (tmp_path / "kosu").exists()


def test_kalip_dosya_yoksa_blocker(tmp_path):
    d = _girdi_seti(tmp_path)
    d["uretim.xlsx"].unlink()
    s = _kos(tmp_path, d)
    assert s["issues"][0].code == "girdi_dosyasi_yok" and not (tmp_path / "kosu").exists()


def test_kalip_onay_komutu_kosmaz(tmp_path, capsys):
    from src.kalip import kos
    d = _girdi_seti(tmp_path)
    ortak = ["--aylik-model", str(d["aylik.xlsb"]), "--year", "2031", "--month", "9", "--forecast-raw", str(d["forecast.xlsx"]),
             "--klasor", str(tmp_path / "kosu"), "--version", "2+28_v1"]
    assert kos.main(ortak + ["--onay-tablosu"]) == 0
    assert "ONAY TABLOSU" in capsys.readouterr().out and not (tmp_path / "kosu").exists()


def test_kalip_onay_komutu_yazar_ve_kapi_gecer(tmp_path, monkeypatch, capsys):
    """--approve onay kaydını yazar, koşu yapmaz; aynı girdilerle kapı geçer, başka dosya eklenince geçmez."""
    from src import intake_kontrol as ik
    from src.kalip import kos
    monkeypatch.setattr(ik, "ONAY_KLASORU", tmp_path / "onay")
    d = _girdi_seti(tmp_path)
    ortak = ["--aylik-model", str(d["aylik.xlsb"]), "--year", "2031", "--month", "9", "--forecast-raw", str(d["forecast.xlsx"]),
             "--stok-raporu", str(d["stok1.xlsx"]), "--klasor", str(tmp_path / "kosu")]
    assert kos.main(ortak + ["--approve"]) == 1                       # periyot ve versiyon yoksa onay yazılmaz
    assert not (tmp_path / "onay").exists()
    assert kos.main(ortak + ["--version", "2+28_v1", "--approve"]) == 0
    assert "onay yazıldı" in capsys.readouterr().out and not (tmp_path / "kosu").exists()
    dosyalar = kos.girdi_dosyalari(d["aylik.xlsb"], {"forecast": d["forecast.xlsx"]}, [d["stok1.xlsx"]], [])
    assert kos.onay_kapisi(dosyalar, 2031, 9, "2+28_v1")[0].code == "intake_onayi"
    fazla = kos.girdi_dosyalari(d["aylik.xlsb"], {"forecast": d["forecast.xlsx"]}, [d["stok1.xlsx"]], [d["ek.xlsx"]])
    assert kos.onay_kapisi(fazla, 2031, 9, "2+28_v1")[0].code == "intake_onayi_farkli"       # onaylanmamış ek dosya

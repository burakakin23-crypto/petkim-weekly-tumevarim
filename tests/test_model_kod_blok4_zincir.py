"""Sentetik mini model: tek tesis, stoktan fiyatlanan tek hammadde; blok 4 okuyucusu ve iki aylık zincir."""
from src.model_kod import blok4
from src.model_kod.hesapci import Hesapci


def _kolon(K, onceki):
    oc = {
        f"{K}1": (None, 5.0), f"{K}9": (None, 2.0),
        f"{K}2": (f"={K}$1 * {K}9", None),
        f"{K}3": (f"=IFERROR(INDEX('M-Inv'!{K}$30:{K}$31,MATCH($D3,'M-Inv'!$D$30:$D$31,0),),)", None),
        f"{K}4": (f"={K}3 * {K}2", None),
        f"{K}5": (f"={K}40", None), f"{K}40": (f"=SUM({K}4:{K}4)", None),
        f"{K}6": (f"={K}41", None), f"{K}41": (None, 10.0),
        f"{K}7": (f"={K}42 * -1", None), f"{K}42": (f"=SUM({K}43:{K}43)", None),
        f"{K}43": (f"={K}44 * {K}45", None), f"{K}44": (None, 0.0), f"{K}45": (None, 0.0),
        f"{K}20": (f"=SUM({K}5:{K}7)", None), f"{K}22": (f"=IFERROR({K}20 / {K}1,)", None),
    }
    inv = {
        f"{K}5": (None, 1.0 if K == "U" else 2.0),
        f"{K}109": (f"=IF({K}$5 = ForecastStartPeriod,$F105,{onceki}114)", None),
        f"{K}110": (None, 0.0), f"{K}111": (None, 6.0), f"{K}112": (None, 10.0), f"{K}113": (None, 0.0),
        f"{K}114": (f"=SUM({K}109:{K}111)-SUM({K}112:{K}113)", None),
        f"{K}118": (None, 0.0), f"{K}119": (None, 12.0),
        f"{K}120": (f"=IFERROR(SUM({K}124:{K}126)/SUM({K}109:{K}111),)", None),
        f"{K}124": (f"=IF({K}$5 = ForecastStartPeriod,$G105,{onceki}129)", None),
        f"{K}125": (f"={K}118*{K}110", None), f"{K}126": (f"={K}119*{K}111", None),
        f"{K}127": (f"={K}120*{K}112", None), f"{K}128": (f"={K}120*{K}113", None),
        f"{K}129": (f"=SUM({K}124:{K}126)-SUM({K}127:{K}128)", None),
        f"{K}30": (f"={K}120", None),
    }
    return oc, inv, {f"{K}16": (f"='M- OC'!{K}22", None)}


def _model():
    oc = {"D1": (None, "P Production"), "D2": (None, "R Consumption"), "D3": (None, "R Consumption & Sales Cost per Unit"),
          "D5": (None, "Raw Material Cost"), "D6": (None, "Fixed Costs"), "D7": (None, "By Product Cost"),
          "D43": (None, "Y"), "D20": (None, "Total Production Cost"), "D22": (None, "Production Cost per Unit")}
    inv = {"D105": (None, "R"), "D109": (None, "R BoP"), "F105": (None, 4.0), "G105": (None, 40.0), "D30": (None, "R Consumption & Sales Cost per Unit")}
    cp = {"D16": (None, "P")}
    for K, o in (("U", "T"), ("V", "U")):
        a, b, c = _kolon(K, o)
        oc.update(a), inv.update(b), cp.update(c)
    S = {"M- OC": oc, "M-Inv": inv, "M-CP": cp, "M-Op Inputs": {}, "M-Purchases": {}}
    h = Hesapci(S, list(S))
    h.adlar["ForecastStartPeriod"] = 1.0
    return h, S


def test_okuyucu_ve_iki_aylik_zincir():
    h, S = _model()
    sonuc = blok4.coz_zincir(h, S, ["U", "V"])
    (ku, pu, xu, gu, bu), (kv, pv, xv, gv, bv) = sonuc
    assert bu is None and bv is None
    assert abs(pu["P"] - (10 * (40 + 72) / 10 + 10) / 5) < 1e-9       # Kasım: açılış stok girdisinden
    assert abs(pu["P"] - h.cell("M- OC", "U22")) < 1e-9 and abs(xu["P"] - pu["P"]) < 1e-12
    assert abs(pv["P"] - h.cell("M- OC", "V22")) < 1e-9                  # Aralık: açılış Kasım'ın elle kapanışı
    assert gv.stok["R"][:2] == (0.0, 0.0)


def test_carpi_sifir_bulgusu():
    h, S = _model()
    S["M- OC"]["V44"] = ("='M-Op Inputs'!V9*0+'M-Purchases'!V9", None)
    h2 = Hesapci(S, list(S))
    h2.adlar["ForecastStartPeriod"] = 1.0
    g = blok4.okuyucu_girdileri(h2, S, "V")
    assert any("×0" in b and "V44" in b for b in g.bulgular)


def test_zincir_devri_ayirt_edici():
    """Moderatör Tur 36 (eleştirmen): Kasım kapanışı sıfırdan farklı, modelin Aralık açılışı bayat (elle kapanıştan
    farklı). Zincir Aralık'ı elle kapanıştan çözmeli; devirsiz tek ay çözümü modelin bayat açılışını vermeli."""
    h0, S = _model()
    S["M-Inv"]["U112"] = (None, 7.0)                                              # Kasım tüketimi → kapanış miktarı ≠ 0
    S["M-Inv"]["V109"] = ("=IF(V$5 = ForecastStartPeriod,$F105,1)", None)        # bayat açılış miktarı
    S["M-Inv"]["V124"] = ("=IF(V$5 = ForecastStartPeriod,$G105,100)", None)      # bayat açılış değeri
    h = Hesapci(S, list(S))
    h.adlar["ForecastStartPeriod"] = 1.0
    (_, pu, *_), (_, pv, _, gv, bv) = blok4.coz_zincir(h, S, ["U", "V"])
    assert bv is None
    uc_u = (40 + 72) / 10
    kap_q, kap_v = 10 - 7, (40 + 72) - 7 * uc_u                                   # Kasım elle kapanışı
    assert abs(gv.stok["R"][0] - kap_q) < 1e-9 and abs(gv.stok["R"][1] - kap_v) < 1e-9
    beklenen = (10 * (kap_v + 72) / (kap_q + 6) + 10) / 5
    assert abs(pv["P"] - beklenen) < 1e-9
    assert abs(pv["P"] - h.cell("M- OC", "V22")) > 1e-6                          # model bayat açılışla farklı
    tek, *_ = blok4.coz(blok4.okuyucu_girdileri(h, S, "V"))                     # devirsiz: modelin açılışı
    assert abs(tek["P"] - h.cell("M- OC", "V22")) < 1e-9


def test_ayni_adli_iki_stok_blogu_ilk_eslesme():
    h, S = _model()
    inv = S["M-Inv"]
    # aynı adla ikinci blok, özet listesinde de geçiyor (satır 31) ve fiyatı farklı; model ilk eşleşmeyi (satır 30) kullanır
    inv["D205"], inv["F205"], inv["G205"] = (None, "R"), (None, 1.0), (None, 61.0)
    inv["D209"] = (None, "R BoP")
    inv["D31"] = (None, "R Consumption & Sales Cost per Unit")
    for K, o in (("U", "T"), ("V", "U")):
        inv[f"{K}209"] = (f"=IF({K}$5 = ForecastStartPeriod,$F205,{o}214)", None)
        inv[f"{K}210"], inv[f"{K}211"], inv[f"{K}212"], inv[f"{K}213"] = (None, 0.0), (None, 1.0), (None, 0.0), (None, 0.0)
        inv[f"{K}214"] = (f"=SUM({K}209:{K}211)-SUM({K}212:{K}213)", None)
        inv[f"{K}218"], inv[f"{K}219"] = (None, 0.0), (None, 83.0)
        inv[f"{K}220"] = (f"=IFERROR(SUM({K}224:{K}226)/SUM({K}209:{K}211),)", None)
        inv[f"{K}224"] = (f"=IF({K}$5 = ForecastStartPeriod,$G205,{o}229)", None)
        inv[f"{K}225"], inv[f"{K}226"] = (f"={K}218*{K}210", None), (f"={K}219*{K}211", None)
        inv[f"{K}229"] = (f"=SUM({K}224:{K}226)", None)
        inv[f"{K}31"] = (f"={K}220", None)
    h2 = Hesapci(S, list(S))
    h2.adlar["ForecastStartPeriod"] = 1.0
    g = blok4.okuyucu_girdileri(h2, S, "U")
    assert g.blok["R"] == 100 and g.sayac["ayni_adli_stok_blogu"] == 1
    pcu, x, tur, bl = blok4.coz(g)
    assert abs(pcu["P"] - h2.cell("M- OC", "U22")) < 1e-9          # model de ilk bloğun fiyatını kullanıyor
    assert abs(pcu["P"] - (10 * (40 + 72) / 10 + 10) / 5) < 1e-9
    sonuc = blok4.coz_zincir(h2, S, ["U", "V"])
    assert all(x_[3].blok["R"] == 100 for x_ in sonuc)

"""Yıl geçişi: bütçe modelinin stok bağlantıları ve yıllık ara dosyaların haftalık RAW'lara bağlanması.
Veriler sentetiktir; testler dosya okumaz (sözlüklerle çalışır)."""
import datetime as dt

from src.common import BLOCKER, WARNING
from src.kalip import star_pay, yil_kalibi
from src.model_alt import haftalik_baglama as hb
from src.model_alt import konum, uret


def _kodlar(bul, sev=None):
    return [b.code for b in bul if sev is None or b.severity == sev]


# ---- stok bağlantılarının taşınması ----

def _stok(f42, g42, f50=None, g70=None):
    return {"D42": (None, "Ammonia"), "F42": (f42, None), "G42": (g42, None),
            "D50": (None, "Raw Salt"), "F50": (f50, None),
            "D70": (None, "Caustic Soda"), "G70": (g70, None)}


def test_stok_plani_rapor_baglantisini_tasir_butce_acilisini_almaz():
    eski = _stok("=[1]Özet!$C$6", "=+[1]Özet!$E$6/[1]Özet!$C$6", g70="='[4]Summary (TL)'!$G$9")
    yeni = _stok("='[1]M-Inv'!$V$45", "='[1]M-Inv'!$V$299", f50="='[1]M-Inv'!$V$52", g70="='[1]M-Inv'!$V$286")
    f, d, bul = yil_kalibi.plan(yeni, eski, {1})
    assert f["F42"] == "=[1]Özet!$C$6" and f["G42"].startswith("=+[1]Özet")
    assert f["F50"] == "" and d["F50"] is None             # raporda yok: bütçe açılışı alınmaz
    assert "G70" not in f                                  # stok raporu dışı bağlantı: yeni modeldeki hali kalır
    assert "yil_stok_raporda_yok" in _kodlar(bul, WARNING) and "yil_stok_korundu" in _kodlar(bul, WARNING)


def test_stok_plani_urun_adi_tutmazsa_durur():
    eski = _stok("=[1]Özet!$C$6", None)
    yeni = dict(_stok("='[1]M-Inv'!$V$45", None), D42=(None, "Başka Ürün"))
    f, _d, bul = yil_kalibi.plan(yeni, eski, {1})
    assert f == {} and _kodlar(bul, BLOCKER) == ["yil_stok_satir"]


# ---- Forecast ----

def _raw_forecast(sayfa="Satış ve Ticari Bütçe", ek_urun=None):
    h = {(3, 7): "Description"}
    for j, t in enumerate(hb.RAW_BASLIK):
        h[(3, 8 + j)] = t
    h[(6, 7)] = "ETİLEN"
    h[(7, 7)] = "BENZEN"
    if ek_urun:
        h[(8, 7)] = ek_urun
        h[(8, 11)] = 3.5                                   # yurt içi satış miktarı
    return {sayfa: konum.Sayfa(h)}


def _yillik_forecast():
    v = "=+IFERROR(VLOOKUP($F{r},'[3]Satış ve Ticari Bütçe'!$F:$EH,{c}$1,0),0)"
    c = {"G2": (None, "Ocak "), "R2": (None, "Şubat"), "EO3": (None, "Ocak")}
    for r, ad in ((7, "ETİLEN"), (8, None), (9, "BENZEN")):
        if ad:
            c[f"F{r}"] = (None, ad)
        for col in ("G", "H", "I", "R"):
            c[f"{col}{r}"] = (v.format(r=r, c=col), 0)
    return {hb.FORECAST_SAYFA: c}


def test_forecast_kosu_ayi_blogu_urun_adiyla_baglanir():
    S, dis = _yillik_forecast(), {3: ("2027 Forecast 13072026 65USD_RAW DATA.xlsx", {})}
    kur, ek, bul = hb.forecast(S, dis, _raw_forecast(), "Ocak 2027 Cost Model 52. Hafta_RAW DATA.xlsx", 2027, 1)
    a = "forecast§" + hb.FORECAST_SAYFA
    assert list(ek) == [4] and ek[4][0].startswith("Ocak 2027 Cost Model")
    assert kur[(a, "G7")] == "=+IFERROR(VLOOKUP($F7,'[4]Satış ve Ticari Bütçe'!$G:$Q,2,0),0)"
    assert kur[(a, "I7")] == "=+O7+Q7"                      # alım miktarı = ticari satış miktarları
    assert kur[(a, "Q9")].endswith(",11,0),0)")
    assert kur[(a, "G8")] == "=0"                           # ürün adı boş ara satır
    assert (a, "R7") not in kur                             # öteki ay bütçede kalır
    assert "hb_forecast_duzenlenmis_yok" in _kodlar(bul, WARNING)


def test_forecast_duzenlenmis_sayfa_varsa_o_okunur_ve_rawdaki_fazla_urun_bildirilir():
    raw = _raw_forecast("Total Ocak Düzenlenmiş", ek_urun="YENİ ÜRÜN")
    kur, _ek, bul = hb.forecast(_yillik_forecast(), {3: ("x", {})}, raw, "Cost Model 1. Hafta_RAW DATA.xlsx", 2027, 1)
    assert "'[4]Total Ocak Düzenlenmiş'!" in kur[("forecast§" + hb.FORECAST_SAYFA, "G7")]
    kodlar = _kodlar(bul, WARNING)
    assert "hb_forecast_duzenlenmis_yok" not in kodlar and "hb_forecast_urun_disarida" in kodlar


# ---- Hammadde ----

def _yillik_hammadde():
    d = lambda ay: dt.datetime(2027, ay, 1)
    c = {"B3": (None, d(1)), "C3": (None, d(2)), "B20": (None, d(1)), "C20": (None, d(2)),
         "A4": (None, "ETİLEN"), "B4": ("='[1]2027'!C3", 0),
         "A5": (None, "HAFİF NAFTA"), "B5": ("='[1]2027'!C4", 0),
         "A6": (None, "AĞIR NAFTA (FRN)"), "B6": ("='[1]2027'!C5", 0),
         "A9": (None, "AMONYAK"), "B9": (None, 6),
         "A16": (None, "STAR HAFİF NAFTA"), "B16": ("='[1]2027'!C14", 0),
         "A21": (None, "VCM"), "B21": ("=[4]Hammadde!G8", 0),
         "A24": (None, "LPG"), "B24": ("=[2]M_PCase!K97", 0),
         "A29": (None, "PSP"), "B29": ("=[4]Hammadde!G10", 0)}
    for r0, ad in ((4, "Hafif Nafta"), (14, "Ağır Nafta")):
        c[f"R{r0}"] = (None, ad)
        c[f"S{r0}"] = (None, d(1))
        c[f"T{r0}"] = (None, d(2))
        c[f"R{r0 + 1}"] = (None, "QTY - STAR Alımları")
        c[f"R{r0 + 2}"] = (None, "QTY - Dışarıdan Alımlar")
        c[f"R{r0 + 4}"] = (None, "Price - STAR Alımları")
        c[f"R{r0 + 5}"] = (None, "Price - Dışarıdan Alımlar")
    dis = {1: ("Hammadde Planı 2027 v0_RAW DATA.xlsx", {}), 2: ("STAR 2027 Budget_Financial Model.xlsb", {}),
           4: ("2027 Forecast 65USD_RAW DATA.xlsx", {})}
    return {"2027": c}, dis


def _raw_hammadde():
    h = {(1, 2): "Ocak", (2, 2): "Birim", (2, 3): "Miktar", (3, 1): "ETİLEN", (3, 3): 1.5, (4, 1): "HAFİF NAFTA", (4, 3): 2.5,
         (5, 1): "AĞIR NAFTA (FRN)", (5, 3): 4.5, (16, 2): "Miktar (ton)", (16, 3): "Fiyat ($/ton)",
         (17, 1): "Hafif Nafta Dışarıdan Alım", (18, 1): "Ağır Nafta Dışarıdan Alım"}
    return {"2026": konum.Sayfa(h)}


def _raw_fiyat():
    return {hb.RAW_FIYAT_SAYFA: konum.Sayfa({(8, 4): "Product", (8, 5): "JAN.", (11, 4): "VCM", (11, 5): 8.5, (15, 4): "PGP"})}


def test_hammadde_satir_adiyla_baglanir_nafta_kurallari_uygulanir():
    S, dis = _yillik_hammadde()
    kur, bul = hb.hammadde(S, dis, _raw_hammadde(), _raw_fiyat(), 2027, 1)
    a = "hammadde§2027"
    assert not _kodlar(bul, BLOCKER)
    assert kur[(a, "B4")] == "='RAW:hammadde:2026'!C3"
    assert kur[(a, "S6")] == "='RAW:hammadde:2026'!B17" and kur[(a, "S9")] == "='RAW:hammadde:2026'!C17"
    assert kur[(a, "S16")] == "='RAW:hammadde:2026'!B18" and kur[(a, "S19")] == "='RAW:hammadde:2026'!C18"
    assert kur[(a, "B5")] == "=S5+S6" and kur[(a, "B6")] == "=S15+S16"        # toplam = STAR + dışarıdan alım
    assert kur[(a, "B21")] == f"='RAW:forecast:{hb.RAW_FIYAT_SAYFA}'!E11"
    assert (a, "B9") not in kur and (a, "B24") not in kur and (a, "B29") not in kur
    kodlar = _kodlar(bul, WARNING)
    assert "hb_hammadde_satir_yok" in kodlar and "hb_hammadde_fiyat_yok" in kodlar


def test_hammadde_ay_basligi_tutmazsa_durur():
    S, dis = _yillik_hammadde()
    raw = _raw_hammadde()
    raw["2026"].h[(1, 2)] = "Aralık"
    _kur, bul = hb.hammadde(S, dis, raw, _raw_fiyat(), 2027, 1)
    assert _kodlar(bul, BLOCKER) == ["hb_hammadde_ay"]


# ---- gaz, üretim, başka ay, budama ----

def test_gaz_fiyati_verilen_aydan_etiketle_baglanir():
    S = {s: {} for s in ("M-Purchases", "M-Op Inputs", "M-Traded G.Inputs")}
    S["M-Purchases"]["K112"] = ("='[22]Gas Prices'!E7/1000", 0)
    dis = {22: ("PETKİM - STAR Budget Prices.xlsx", {})}
    raw = {"Çıktı": konum.Sayfa({(3, 6): dt.datetime(2026, 11, 1), (3, 7): dt.datetime(2026, 12, 1),
                                 (7, 4): "PETKİM Total Price (VAT excl.)", (7, 5): "USD/1000Sm3", (7, 6): 1.25, (7, 7): 2.25})}
    yap = [{"rol": "gaz", "sayfa": "Gas Output", "satir": ["PETKİM Total Price (VAT excl.)", "USD/1000Sm3"],
            "kolon": ["{yyyy}-{mm}"], "sira": 0, "ara": ["gaz", "Gas Prices", "Q42"]}]
    kol = {s: "K" for s in S}
    kur, bul = hb.gaz(S, dis, raw, yap, 2027, 1, (2026, 12), kol)
    assert kur == {("M-Purchases", "K112"): "='RAW:gaz:Çıktı'!G7/1000"} and not _kodlar(bul, BLOCKER)
    _kur, bul = hb.gaz(S, dis, raw, yap, 2027, 1, (2027, 1), kol)
    assert _kodlar(bul, BLOCKER) == ["hb_gaz_etiket"]


def test_uretim_onceki_haftalik_formulleri_yeni_aya_tasir():
    S = {"27-01": {"V24": ("='[10]27-01'!V24", 0), "P54": ("=IFERROR(D63/D54,0)", 0), "D8": ("='[10]27-01'!D8", 0)},
         "Duruşlar": {"H2": (None, "20-12"), "I2": (None, "27-01"), "AA2": (None, "27-01"), "I7": (None, 2)}}
    onceki = {"ogrenilen_ay": "2026-12", "ic": {"uretim§26-12!V24": "=U24/D19", "uretim§26-12!P54": "=D63/D54",
                                                "uretim§26-12!D8": "='L'!A1", "uretim§Duruşlar!T7": "=+'uretim§26-12'!G19"}}
    kur, bul = hb.uretim_onceki(S, onceki, 2027, 1)
    assert kur == {("uretim§27-01", "V24"): "=U24/D19", ("uretim§Duruşlar", "I7"): "=+'27-01'!G19"}
    assert not _kodlar(bul, BLOCKER)


def test_baska_ayi_okuyan_hucre_bildirilir_karar_varsa_cevrilir():
    S = {s: {} for s in ("M-Purchases", "M-Op Inputs", "M-Traded G.Inputs")}
    f = "=('[3]Satış ve Ticari Bütçe'!$R$10*'[3]Satış ve Ticari Bütçe'!$Z$10)+'[3]Satış ve Ticari Bütçe'!$G$10"
    S["M-Traded G.Inputs"]["K898"] = (f, 0)
    dis = {3: ("2027 Forecast.xlsx", {})}
    kol = {s: "K" for s in S}
    kur, bul = hb.baska_ay_basvurulari(S, dis, _yillik_forecast(), 2027, 1, kol)
    assert kur == {} and _kodlar(bul) == ["hb_baska_ay"]
    kur, bul = hb.baska_ay_basvurulari(S, dis, _yillik_forecast(), 2027, 1, kol, duzelt=True)
    assert kur[("M-Traded G.Inputs", "K898")] == f.replace("$R$10", "$G$10").replace("$Z$10", "$O$10")
    assert _kodlar(bul) == ["hb_baska_ay_duzeltildi"]


def test_buda_bosta_kalan_yapragi_atar():
    t = {"hedefler": [{"sayfa": "S", "hucre": "K1", "tur": "raw"}, {"sayfa": "S", "hucre": "K2", "tur": "sablon"}],
         "ic": {"S!K1": "='a§x'!B2*2", "a§x!B2": "='L'!A1", "a§x!B3": "='L'!B1"},
         "yapraklar": {"A1": {}, "B1": {}}}
    assert hb.buda(t) == 1 and list(t["yapraklar"]) == ["A1"] and "a§x!B3" not in t["ic"]


def test_ek_kurallar_tarifin_ayina_gore_doldurulur():
    t = {"ogrenilen_ay": "2027-01", "ay_kolonu": {"M-Op Inputs": "K"}, "ic": {}, "yapraklar": {},
         "hedefler": [{"sayfa": "M-Op Inputs", "hucre": "K18", "tur": "sablon", "neden": []}]}
    ek = {"ic": {"uretim§{yy}-{mm}!T24": "='L'!A2", "M-Op Inputs!{ay_kol:M-Op Inputs}18": "='L'!C2"},
          "yapraklar": {"C2": {"sayfa": "{yy}-{mm}"}},
          "hedefler": [{"sayfa": "M-Op Inputs", "hucre": "{ay_kol:M-Op Inputs}18", "tur": "raw", "etiket": ["Idle Day"]}]}
    uret.ek_uygula(t, ek)
    assert set(t["ic"]) == {"uretim§27-01!T24", "M-Op Inputs!K18"}
    assert t["yapraklar"]["C2"]["sayfa"] == "{yy}-{mm}"       # yaprak etiketi belirteçli kalır
    assert t["hedefler"] == [{"sayfa": "M-Op Inputs", "hucre": "K18", "tur": "raw", "etiket": ["Idle Day"]}]


def test_star_net_kar_iki_satir_varsa_gelir_tablosundaki_formullu_satir():
    pl = {"D2": (None, dt.datetime(2027, 1, 1)), "B21": (None, "Net Profit"), "C21": (None, "USD mn"),
          "D21": ("=SUM(D13:D19)", 1.5), "B59": (None, "Net Profit"), "C59": (None, "USD mn"), "D59": (None, 2.5)}
    assert star_pay.star_net_kar({"PL": pl}, 2027, 1) == (1.5, "USD mn", "PL!D21")
    pl["D21"] = (None, 1.5)                                  # ikisi de elle: seçilmez
    assert star_pay.star_net_kar({"PL": pl}, 2027, 1) is None


def test_bos_hedef_model_alta_baglanir_etiketsiz_satir_baglanmaz():
    s = {"M-Purchases": {"D84": (None, "Natural Gas"), "K84": ("='[4]M-Purchases'!K84", 0),
                         "D85": (None, "Imported Ethylene"), "K85": (None, None), "K90": (None, None)}}
    tarif = {"ay_kolonu": {"M-Purchases": "K"}, "hedefler": [
        {"sayfa": "M-Purchases", "hucre": "K85", "tur": "raw", "etiket": ["Imported  Ethylene", "TON"]},
        {"sayfa": "M-Purchases", "hucre": "K90", "tur": "raw", "etiket": ["IPA Purchase Quantity"]}]}
    bul = yil_kalibi.bos_hedefleri_bagla(s, tarif, {("M-Purchases", 85): 3.5, ("M-Purchases", 90): 1.5})
    assert s["M-Purchases"]["K85"] == ("='[4]M-Purchases'!K85", None) and s["M-Purchases"]["K90"] == (None, None)
    assert _kodlar(bul, WARNING) == ["yil_bos_hedef_baglandi", "yil_hedef_satirsiz"]

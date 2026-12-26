"""Model Alt tarif öğrenme ve üretme – testler kendi küçük verisini üretir (uydurma değerler)."""
import datetime as dt

import openpyxl
import pytest

from src.model_alt import konum
from src.model_alt.ogren import Baglayici, Derleyici, kitap_rolu, ref_coz
from src.model_alt.uret import uret


def _sayfa(rows):
    h = {}
    for r, row in enumerate(rows, 1):
        for c, v in enumerate(row, 1):
            if v is not None:
                h[(r, c)] = v
    return konum.Sayfa(h)


def test_belirtec_genellestir_doldur():
    s = konum.genellestir("Aralık 26 / 26-12 / Ara / 2026-12", 2026, 12)
    assert s == "{ay} 26 / {yy}-{mm} / {ay3} / {yyyy}-{mm}"
    assert konum.doldur(s, 2027, 1) == "Ocak 26 / 27-01 / Oca / 2027-01"
    # kelime içindeki 'Ara' belirteç olmaz
    assert konum.genellestir("Aralık Arası", 2026, 12) == "{ay} Arası"


def test_etiketle_bulma_ve_tasima():
    sp = _sayfa([
        [None, None, "Kasım", None, "Aralık", None],
        [None, "Ürün", "Miktar", "Fiyat", "Miktar", "Fiyat"],
        ["GRUP-A", "X1", 1.0, 2.0, 3.0, 4.0],
        [None, "X2", 5.0, 6.0, 7.0, 8.0],
    ])
    se, ke = sp.etiket(4, 5)
    assert se == ("GRUP-A", "X2")          # grup adı aşağı taşınır
    assert ke == ("Aralık", "Miktar")       # birleştirilmiş ay başlığı sağa taşınır
    assert sp.bul(se, ke) == (4, 5)
    assert sp.bul(("GRUP-A", "YOK"), ke) is None


def test_kitap_rolu():
    assert kitap_rolu("Hammadde Planı Forecast 10_2 2026.xlsx") == "hammadde"
    assert kitap_rolu("Üretim Planı 10 2 11.2026 0 31 v2.xlsx") == "uretim"
    assert kitap_rolu("2026 10 2 Forecast.xlsx") == "forecast"
    assert kitap_rolu("PETKİM&STAR Gas Power Prices_10_2.xlsx") == "gaz"
    assert kitap_rolu("Model Alt Çalışması_2025_5 7 Forecast.xlsx") is None


def test_ref_coz():
    assert ref_coz("'[2]Satış ve Ticari Bütçe'!$EB$15:$EB$17", "X") == (2, "Satış ve Ticari Bütçe", "EB15", "EB17")
    assert ref_coz("[6]Duruşlar!T5", "X") == (6, "Duruşlar", "T5", None)
    assert ref_coz("V12", "M-Op Inputs") == (None, "M-Op Inputs", "V12", None)


def test_derleyici_ic_ve_dis():
    S = {"M-Op Inputs": {
        "V10": ("=SUM('[2]Satış ve Ticari Bütçe'!$EB$3:$EB$4)", 12.0),
        "V11": ("=V10*2", 24.0),
        "V12": (None, 7.0),
        "V13": ("=V12+1", 8.0),
        "V14": ("='[9]Main'!A1", 1.0),
    }}
    dis = {2: ("2026 10 2 Forecast.xlsx", {}), 9: ("ETİLEN.xlsx", {})}
    d = Derleyici(S, dis)
    for c in ("V11", "V13", "V14"):
        d.kapanis("M-Op Inputs", c)
    assert d.ic[("M-Op Inputs", "V11")] == "=V10*2"
    assert d.ic[("M-Op Inputs", "V10")] == "=SUM('L'!A1:A2)"
    assert "sabit" in d.sorun[("M-Op Inputs", "V13")]                 # içeride elle değer → şablon
    assert any(x.startswith("diger_kitap") for x in d.sorun[("M-Op Inputs", "V14")])
    assert ("M-Op Inputs", "V11") not in d.sorun                       # yalnız ara dosya → raw
    icler, ls = d.bagimlilar("M-Op Inputs", "V11")
    assert ls == {"A1", "A2"}


def test_baglayici_kural_ve_sifir():
    raw = _sayfa([
        [None, "Aralık", None],
        ["Ürün", "Miktar", "Fiyat"],
        ["P1", 11.0, 0.0],
        ["P2", 13.0, 17.0],
        ["P3", 19.0, None],
    ])
    b = Baglayici({"forecast": {"26-11": raw}})
    yap = [("forecast", "SVT", "EB4", 11.0), ("forecast", "SVT", "EB5", 13.0), ("forecast", "SVT", "EB6", 19.0)]
    kural = b.kural_ogren(yap)
    assert kural[("forecast", "SVT", "EB")] == ("forecast", "26-11", 2, -1)
    # sıfır: RAW'da açık sıfıra bağlanır, boş hücreye bağlanmaz
    kural[("forecast", "SVT", "EC")] = ("forecast", "26-11", 3, -1)
    assert b.bagla("forecast", "SVT", "EC4", 0.0, kural)[1] == "kural"
    assert b.bagla("forecast", "SVT", "EC6", 0.0, kural)[0] is None
    # kurala uymayan değer, tek eşleşmeyle bağlanır; bulunamayan "bulunamadi"
    assert b.bagla("forecast", "SVT", "EC5", 17.0, kural) == (("forecast", "26-11", 4, 3), "kural")
    assert b.bagla("forecast", "SVT", "ZZ9", 99.0, kural) == (None, "bulunamadi")


def _xlsx(tmp_path, ad, sayfalar):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sh, rows in sayfalar.items():
        ws = wb.create_sheet(sh)
        for row in rows:
            ws.append(row)
    p = tmp_path / ad
    wb.save(p)
    return str(p)


def test_uret_baska_ayda_ve_eksik_etiket(tmp_path):
    raw = _xlsx(tmp_path, "f.xlsx", {"27-01": [
        [None, "Ocak", None],
        ["Ürün", "Miktar", "Fiyat"],
        ["P1", 2.0, 10.0],
        ["P2", 3.0, 20.0],
    ]})
    tarif = {
        "ay_kolonu": {"M-Op Inputs": "V"},
        "hedefler": [{"sayfa": "M-Op Inputs", "hucre": "V9", "etiket": ["X"], "tur": "raw"},
                     {"sayfa": "M-Op Inputs", "hucre": "V8", "tur": "sablon"}],
        "ic": {"M-Op Inputs!V9": "=SUMPRODUCT(L!A1:A2,L!B1:B2)/SUM(L!A1:A2)"},
        "yapraklar": {
            "A1": {"rol": "forecast", "sayfa": "{yy}-{mm}", "satir": ["P1"], "kolon": ["{ay}", "Miktar"], "sira": 0},
            "A2": {"rol": "forecast", "sayfa": "{yy}-{mm}", "satir": ["P2"], "kolon": ["{ay}", "Miktar"], "sira": 0},
            "B1": {"rol": "forecast", "sayfa": "{yy}-{mm}", "satir": ["P1"], "kolon": ["{ay}", "Fiyat"], "sira": 0},
            "B2": {"rol": "forecast", "sayfa": "{yy}-{mm}", "satir": ["P2"], "kolon": ["{ay}", "Fiyat"], "sira": 0},
        },
    }
    out, bul = uret(tarif, {"forecast": raw}, 2027, 1)
    assert out[("M-Op Inputs", 9)] == pytest.approx((2 * 10 + 3 * 20) / 5)
    assert ("M-Op Inputs", 8) not in out           # şablon hedefe değer verilmez
    assert not bul
    tarif["yapraklar"]["B2"]["satir"] = ["P9"]
    out, bul = uret(tarif, {"forecast": raw}, 2027, 1)
    assert any(b.code == "model_alt_etiket_yok" and b.severity == "Blocker" for b in bul)


def test_ara_dosyaya_inme_vlookup_ve_dogrudan():
    S = {"M-Purchases": {"V9": ("='[2]Satış ve Ticari Bütçe'!DX7+'[3]2026'!M4", 5.0)}}
    dis = {2: ("2026 10 2 Forecast 0 31 v2.xlsx", {}), 3: ("Hammadde Planı Forecast 10_2 2026 0 31 v2.xlsx", {})}
    ara_f = ({"Satış ve Ticari Bütçe": {
        "F7": (None, "KOSTİK"),
        "DX7": ("=+IFERROR(VLOOKUP($F7,'[9]Total Aralık Düzenlenmiş'!$G:$Q,2,0),0)", 2.0)}},
        {9: ("Aralık 2026 Cost Model 49. Hafta_RAW DATA.xlsx", {})})
    ara_h = ({"2026": {"M4": ("='[2]2026'!C3", 3.0), "M5": (None, 0.0)}},
             {2: ("Hammadde Alım Planı 01.12.2026_RAW DATA.xlsx", {("2026", "C3"): 3.0})})
    d = Derleyici(S, dis, {"forecast": ara_f, "hammadde": ara_h})
    d.kapanis("M-Purchases", "V9")
    assert d.ic[("M-Purchases", "V9")] == "='forecast§Satış ve Ticari Bütçe'!DX7+'hammadde§2026'!M4"
    turler = sorted(y[0] for y in d.yaprak.values())
    assert turler == ["raw", "vlookup"]
    vl = next(y for y in d.yaprak.values() if y[0] == "vlookup")
    assert vl[1:] == ("forecast", "Total Aralık Düzenlenmiş", "KOSTİK", "G", "H", True)
    assert ("M-Purchases", "V9") not in d.sorun
    d.kapanis("hammadde§2026", "M5")
    assert "ara_sabit" in d.sorun[("hammadde§2026", "M5")]


def test_uret_vlookup(tmp_path):
    raw = _xlsx(tmp_path, "c.xlsx", {"Total Ocak Düzenlenmiş": [
        [None] * 6 + ["Ürün", "Fiyat"],
        [None] * 6 + ["Kostik", 7.0],
    ]})
    tarif = {
        "ay_kolonu": {"M-Purchases": "V"},
        "hedefler": [{"sayfa": "M-Purchases", "hucre": "V9", "etiket": ["X"], "tur": "raw"},
                     {"sayfa": "M-Purchases", "hucre": "V10", "etiket": ["Y"], "tur": "raw"}],
        "ic": {"M-Purchases!V9": "=L!A1*2", "M-Purchases!V10": "=L!B1"},
        "yapraklar": {
            "A1": {"tur": "vlookup", "rol": "forecast", "sayfa": "Total {ay} Düzenlenmiş", "anahtar": "KOSTİK",
                   "anahtar_kolon": "G", "deger_kolon": "H", "bulunmazsa_sifir": True},
            "B1": {"tur": "vlookup", "rol": "forecast", "sayfa": "Total {ay} Düzenlenmiş", "anahtar": "YOK",
                   "anahtar_kolon": "G", "deger_kolon": "H", "bulunmazsa_sifir": True},
        },
    }
    out, bul = uret(tarif, {"forecast": raw}, 2027, 1)
    assert out[("M-Purchases", 9)] == 14.0           # büyük/küçük harf duyarsız eşleşme
    assert out[("M-Purchases", 10)] == 0.0           # IFERROR gibi sıfır, bilgi bulgusu
    assert any(b.code == "model_alt_anahtar_bulunmadi" for b in bul)


def test_kural_ara_formulun_yerine_gecer(tmp_path):
    from src.model_alt.ogren import kurallar_oku
    S = {"M-Purchases": {"V9": ("='[3]2026'!AD11", 5.0)}}
    dis = {3: ("Hammadde Planı Forecast 10_2 2026 0 31 v2.xlsx", {})}
    ara_h = ({"2026": {"AD5": (None, 4.0), "AD8": ("='[4]Daily Entry'!H9+1", 2.0),
                       "AD11": ("=AD5*AD8", 8.0)}},
             {4: ("Daily Prices and Ratios.xlsx", {})})
    y = tmp_path / "k.yaml"
    y.write_text("hammadde§2026!AD8: \"='RAW:star:M_PCase'!V90\"\n", encoding="utf-8")
    kur = kurallar_oku(y)
    d = Derleyici(S, dis, {"hammadde": ara_h}, kur)
    d.kapanis("M-Purchases", "V9")
    # Daily Prices'a giden formül kullanılmaz, kural formülü kullanılır
    assert not any("Daily" in n for n in d.sorun.get(("M-Purchases", "V9"), ()))
    assert ("star", "M_PCase", "V90") in {(y_[1], y_[2], y_[3]) for y_ in d.yaprak.values() if y_[0] == "raw"}
    assert d.kural_kullanildi == {("hammadde§2026", "AD8")}
    # kuralsız: Daily Prices diğer kitap olarak sorun olur
    d2 = Derleyici(S, dis, {"hammadde": ara_h})
    d2.kapanis("M-Purchases", "V9")
    assert any("Daily" in n for n in d2.sorun[("M-Purchases", "V9")])


def test_l_basvurusu_tirnakli_cikarma_sonrasi():
    # "=K19-<RAW>" kuralında L başvurusu önceki hücreyle birleşip sayfa adı sanılmamalı
    S = {"M-Op Inputs": {"V9": ("='[2]26-12'!U25", 1.0)}}
    dis = {2: ("Üretim Planı 10 2 11.2026 0 31 v2.xlsx", {})}
    ara = ({"26-12": {"K19": ("='[10]26-12'!K19", 9.0), "U25": (None, 3.0)}},
           {10: ("Üretim Planı 01.12.2026_RAW DATA.xlsx", {})})
    d = Derleyici(S, dis, {"uretim": ara}, {("uretim§26-12", "U25"): "=K19-'RAW:hammadde:2026'!C5"})
    d.kapanis("M-Op Inputs", "V9")
    icler, ls = d.bagimlilar("M-Op Inputs", "V9")
    assert ("uretim§26-12", "K19") in icler and len(ls) == 2


def test_sablon_duzelt_cagrilir(tmp_path, monkeypatch):
    from src.model_alt import uret
    cagri = []
    class RF: sheets = {}
    monkeypatch.setattr("src.readers.result_file.read", lambda p, s: RF())
    monkeypatch.setattr("src.model_kod.girdi.dis_kitaplar", lambda p: {})
    d, e, bul = uret.sablon_degerleri("m.xlsx", duzelt=lambda s: cagri.append(s) or [])
    assert cagri == [{}] and any(b.code == "model_alt_baglantisi" for b in bul)


def _tek_hedef_tarif(yaprak):
    return {"ay_kolonu": {"M-Op Inputs": "V"},
            "hedefler": [{"sayfa": "M-Op Inputs", "hucre": "V9", "etiket": ["X"], "tur": "raw"}],
            "ic": {"M-Op Inputs!V9": "=L!A1"}, "yapraklar": {"A1": yaprak}}


def test_adres_yedegi_baslik_degisince(tmp_path):
    # başlık metni değişti, satır ve adres aynı: kayıtlı adresten okunur + Warning
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": [
        [None, "Yeni başlık", None],
        ["GRP", "Ürün", "Miktar"],
        ["G1", "P1", 7.0],
    ]})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "P1"], "kolon": ["Eski başlık", "Miktar"], "sira": 0,
         "yol": "adres", "kaynak": ["uretim", "26-12", "C3"]}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert out[("M-Op Inputs", 9)] == pytest.approx(7.0)
    assert [b.code for b in bul] == ["model_alt_adres_yedegi"] and bul[0].severity == "Warning"


def test_adres_yedegi_satir_kaymissa_blocker(tmp_path):
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": [
        [None, "Yeni başlık", None],
        ["GRP", "Ürün", "Miktar"],
        ["G2", "P5", 7.0],
    ]})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "P1"], "kolon": ["Eski başlık", "Miktar"], "sira": 0,
         "yol": "adres", "kaynak": ["uretim", "26-12", "C3"]}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert any(b.code == "model_alt_etiket_yok" and b.severity == "Blocker" for b in bul)


def test_ayni_adres_farkli_ad_artik_blocker(tmp_path):
    # kullanıcı kararı 17.12.2026: aynı grup, aynı adres, ürün adı farklı → okunmaz, Blocker (satır kaymış olabilir)
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": [
        [None, "Yeni başlık", None],
        ["GRP", "Ürün", "Miktar"],
        ["G1", "P1-yeni", 7.0],
    ]})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "P1"], "kolon": ["Eski başlık", "Miktar"], "sira": 0,
         "yol": "adres", "kaynak": ["uretim", "26-12", "C3"]}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert any(b.code == "model_alt_etiket_yok" and b.severity == "Blocker" for b in bul)   # koşu Blocker'da durur


def _uretim_sayfasi(baslik, satirlar):
    return [[None, baslik, None, None], [None, "Plan", None, None], ["GRP", "Ürün", "ÜRETİM", "Duruş"],
            [None, None, "Aylık", "gün"]] + satirlar


def test_urun_duzeyi_baslik_ve_satir_kaymasi(tmp_path):
    # üst başlık değişti ve araya satır girdi: satır etiketi + ürün düzeyi başlıkla bulunur, Warning
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": _uretim_sayfasi("Yıllık", [
        ["G1", "YENI", 1.0, 0.0], ["G1", "P1", 7.0, 3.0]])})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "P1"], "kolon": ["Aylık Plan", "Plan", "Duruş", "gün"],
         "sira": 0, "yol": "adres", "kaynak": ["uretim", "26-12", "D5"]}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert out[("M-Op Inputs", 9)] == pytest.approx(3.0)
    assert [b.code for b in bul] == ["model_alt_urun_duzeyi"] and bul[0].severity == "Warning"


def test_urun_duzeyi_onayli_ad_eslemesi(tmp_path, monkeypatch):
    from src.model_alt import uret as ma
    monkeypatch.setattr(ma, "esleme_oku", lambda: {"uretim": {"ESKİ AD": "YENİ AD"}})
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": _uretim_sayfasi("Yıllık", [["G1", "YENİ AD", 5.0, 2.0]])})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "ESKİ AD"], "kolon": ["Aylık", "Plan", "ÜRETİM", "Aylık"],
         "sira": 0, "yol": "adres", "kaynak": ["uretim", "26-12", "C5"]}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert out[("M-Op Inputs", 9)] == pytest.approx(5.0)
    assert "onaylı ad eşlemesi" in bul[0].location


def test_urun_duzeyi_baska_grubun_ayni_adini_almaz(tmp_path):
    # G1/P1 yok; G2/P1 var → grupsuz geçiş yalnız grup etiketi hiç olmayan satırı alır: Blocker
    raw = _xlsx(tmp_path, "u.xlsx", {"26-12": _uretim_sayfasi("Yıllık", [["G2", "P1", 5.0, 2.0]])})
    y = {"rol": "uretim", "sayfa": "{yy}-{mm}", "satir": ["G1", "P1"], "kolon": ["Aylık", "Plan", "ÜRETİM", "Aylık"],
         "sira": 0, "yol": "adres"}
    out, bul = uret(_tek_hedef_tarif(y), {"uretim": raw}, 2026, 12)
    assert any(b.code == "model_alt_etiket_yok" and b.severity == "Blocker" for b in bul)


def test_tarif_ek_hedef_turunu_degistirir(tmp_path):
    import json
    from src.model_alt.uret import tarif_oku
    (tmp_path / "t.json").write_text(json.dumps({"ay_kolonu": {}, "ic": {}, "yapraklar": {},
                                                 "hedefler": [{"sayfa": "S", "hucre": "V1", "tur": "sablon"}]}))
    (tmp_path / "t_ek.json").write_text(json.dumps({"ic": {"S!V1": "=L!A1"}, "yapraklar": {},
                                                    "hedefler": [{"sayfa": "S", "hucre": "V1", "tur": "raw"}]}))
    t = tarif_oku(tmp_path / "t.json")
    assert t["hedefler"] == [{"sayfa": "S", "hucre": "V1", "tur": "raw"}] and t["ic"]["S!V1"] == "=L!A1"


def test_sayfa_yoksa_ay_kolonunda_tek_etiket(tmp_path):
    raw = _xlsx(tmp_path, "g.xlsx", {"Fiyatlar": [
        [None, None, dt.datetime(2026, 11, 1), dt.datetime(2026, 12, 1)],
        ["Fiyat A", "USD", 1.0, 2.0],
        ["Fiyat B", "USD", 3.0, 4.0],
    ]})
    y = {"rol": "gaz", "sayfa": "Output", "satir": ["Fiyat B", "USD"], "kolon": ["{yyyy}-{mm}"], "sira": 0,
         "yol": "kural", "ara": ["gaz", "Fiyatlar", "Z99"]}
    out, bul = uret(_tek_hedef_tarif(y), {"gaz": raw}, 2026, 12)
    assert out[("M-Op Inputs", 9)] == pytest.approx(4.0)
    assert [b.code for b in bul] == ["model_alt_adres_yedegi"]


def test_sablon_karma_formul_dis_onbellekten(monkeypatch):
    # bağlantı + sabit biçimindeki hücrede Model Alt değeri hücre önbelleğinden değil dış bağlantı önbelleğinden gelir
    from src.model_alt import uret as u
    from src.model_alt.ogren import SAYFALAR
    a, b, c = SAYFALAR

    class RF:
        sheets = {a: {"V5": (f"='[5]{a}'!V5", 2.0)},
                  b: {"V7": (f"='[5]{b}'!V7+100", 107.0), "V8": (f"='[5]{b}'!V8*2", 0.0), "B7": (None, "Kalem")},
                  c: {}}
        ext_values = {(5, b, "V7"): 7.0}
    monkeypatch.setattr("src.readers.result_file.read", lambda p, s: RF())
    monkeypatch.setattr("src.model_kod.girdi.dis_kitaplar", lambda p: {5: {"sayfalar": list(SAYFALAR)}})
    deger, _e, bul = u.sablon_degerleri("m.xlsx")
    assert deger[(a, "V5")] == 2.0
    assert deger[(b, "V7")] == 7.0                       # 107 değil: sabit eklenmiş hücre değeri alınmaz
    assert (b, "V8") not in deger
    kod = {x.code: x.severity for x in bul}
    assert kod == {"model_alt_karma_sablon": "Info", "model_alt_karma_sablon_yok": "Warning"}


def test_formul_terimleri_ve_oran_kurali(tmp_path):
    from src.model_alt.uret import formul_terimleri, tarif_oku
    raw = _xlsx(tmp_path, "u.xlsx", {
        "30-03": [["GRP", "Toplam", 60.0], [None, None, None]],                  # ay sayfasında formül yok
        "Plan": [["=3+4", "başka etiket"], ["=20+10", " t/g FRN/REFORMAT"], [30, " t/g FRN/REFORMAT"]]})
    t, yer = formul_terimleri(raw, ["30-03", "Plan"], ["t/g", "REFORMAT", "HSRN"])
    assert t == (20.0, 10.0) and yer == "Plan!A2"
    assert formul_terimleri(raw, ["30-03"], ["t/g", "REFORMAT"])[0] is None
    y = {"rol": "uretim", "yol": "formul_terimi", "sayfalar": ["{yy}-{mm}", "Plan"], "komsu_etiket": ["t/g", "REFORMAT"]}
    tarif = {"ay_kolonu": {"M-Op Inputs": "V"},
             "hedefler": [{"sayfa": "M-Op Inputs", "hucre": "V9", "etiket": ["X"], "tur": "raw"},
                          {"sayfa": "M-Op Inputs", "hucre": "V10", "etiket": ["Y"], "tur": "raw"}],
             "ic": {"M-Op Inputs!V9": "=60*L!A2/(L!A2+L!B2)", "M-Op Inputs!V10": "=60*L!B2/(L!A2+L!B2)"},
             "yapraklar": {"A2": dict(y, terim=0), "B2": dict(y, terim=1)}}
    out, bul = uret(tarif, {"uretim": raw}, 2030, 3)
    assert out[("M-Op Inputs", 9)] == pytest.approx(40.0) and out[("M-Op Inputs", 10)] == pytest.approx(20.0)
    assert [b.code for b in bul] == ["model_alt_formul_terimi"]
    # formül yoksa sessiz geçilmez
    bos = _xlsx(tmp_path, "b.xlsx", {"Plan": [[5, " t/g FRN/REFORMAT"]]})
    _o, bul = uret(tarif, {"uretim": bos}, 2030, 3)
    assert any(b.code == "model_alt_formul_terimi_yok" and b.severity == "Blocker" for b in bul)
    # ek tarif asıl tarifin üstüne yazılır
    import json
    (tmp_path / "t.json").write_text(json.dumps({"ic": {"a": "=1"}, "yapraklar": {"A1": {"x": 1}}}), encoding="utf-8")
    (tmp_path / "t_ek.json").write_text(json.dumps({"ic": {"a": "=2"}, "yapraklar": {"B2": {"y": 2}}}), encoding="utf-8")
    t2 = tarif_oku(tmp_path / "t.json")
    assert t2["ic"]["a"] == "=2" and set(t2["yapraklar"]) == {"A1", "B2"}

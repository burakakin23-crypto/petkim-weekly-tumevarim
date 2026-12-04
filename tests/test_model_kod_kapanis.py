"""Bağımlılık kapanışı – sentetik kitap (gerçek veri yok)."""
from src.model_kod.kapanis import kapanis


def _kitap():
    return {
        "PL": {
            "A1": ("=B1+B2", None),            # hedef (EBITDA benzeri)
            "B1": ("=OC!A1*2.5", None),        # gömülü sayı
            "B2": ("=SUM(OC!A2:A3)", None),
            "B5": ("=FIN!A1+B1", None),        # EBITDA altı: finans döngüsüne bağlı, hedefte değil
        },
        "OC": {
            "A1": ("='[2]Alt'!C3", 4.0),       # dış bağlantı (girdi bağlanmamış)
            "A2": (None, 3.0),                 # elle sabit
            "A3": ("=CP!A1+ANNUAL!A1+ad1", None),
            "A4": ("=OFFSET(A2,1,0)", None),
        },
        "CP": {"A1": ("=CP!A2*1", None), "A2": (None, 5.0)},   # A2 yapıştırma alanı
        "ANNUAL": {"A1": ("=1+1", 2.0)},
        "FIN": {"A1": (None, 1.0)},
        "GIR": {"Z1": (None, 9.0)},
    }


def test_kapanis_sayfa_ve_etiketler():
    k = kapanis(_kitap(), [("PL", "A1")], ["PL", "OC", "CP"],
                yapistirma={("CP", "A2"), ("FIN", "A1")}, ad_ref={"ad1": "GIR!$Z$1"})
    assert ("PL", "B5") not in k.hucreler                       # EBITDA altı satır kapanışta değil
    assert k.icerir({("FIN", "A1")}) == set()                   # finans yapıştırma alanı hedefe dokunmuyor
    assert k.icerir({("CP", "A2")}) == {("CP", "A2")}           # üretim maliyeti alanı dokunuyor
    e = k.etiket_sayim()
    assert e == {"dis_baglanti": 1, "elle_sabit": 2, "yapistirma": 1, "model_onbellek": 1}
    assert set(k.sayfa_sayim()) == {"PL", "OC", "CP", "ANNUAL", "GIR", "[2]Alt"}
    assert k.gomulu_sayi == {("PL", "B1")}
    assert k.tam                                                # OFFSET'li hücre hedefin kapanışında değil


def test_girdi_etiketi_ve_dinamik():
    s = _kitap()
    s["PL"]["A1"] = ("=B1+OC!A4", None)
    k = kapanis(s, [("PL", "A1")], ["PL", "OC", "CP"], girdi={("OC", "A1")})
    assert k.yapraklar[("OC", "A1")] == "girdi"
    assert k.dinamik == {("OC", "A4")} and not k.tam


def test_dongu_ve_bilinmeyen_ad():
    s = {"X": {"A1": ("=A2+1", None), "A2": ("=A1+yok", None)}}
    k = kapanis(s, [("X", "A1")], ["X"])
    assert k.hucreler == {("X", "A1"), ("X", "A2")}             # döngü sonsuz yinelenmez
    assert k.cozulemeyen == {("X", "A2")} and not k.tam


def test_tam_sutun_yalniz_var_olan_hucreler():
    s = {"X": {"A1": ("=SUM(Y!B:B)", None)}, "Y": {"B1": (None, 1.0), "B7": (None, 2.0), "C1": (None, 3.0)}}
    k = kapanis(s, [("X", "A1")], ["X", "Y"])
    assert set(k.yapraklar) == {("Y", "B1"), ("Y", "B7")}

from src.model_kod import blok4, durus
from src.model_kod.hesapci import Hesapci

SH = "M-Idle T & Maintanance S"


def test_durus_ve_bakim():
    d = {
        "C1": (None, "1.1"), "C2": (None, "A Factory"),
        "D5": (None, "buhar"), "F5": (None, "Utilities & Fuels"),
        "D6": (None, "kim"), "F6": (None, "Auxiliaries & Chemcials"),
        "V7": (None, 2.0), "V8": (None, 3.0),                           # duruş tüketimleri
        "D9": (None, "buhar fiyat"), "F9": (None, "Utilities & Fuels"),
        "V9": ("=IF($F9=\"Raw Materials\",INDEX('M-Purchases'!V$1:V$2,MATCH($D5,'M-Purchases'!$D$1:$D$2,0),),"
               "IF($F9=\"Auxiliaries & Chemcials\",INDEX('M-Purchases'!V$3:V$4,MATCH($D5,'M-Purchases'!$D$3:$D$4,0),),0))", None),
        "D10": (None, "kim fiyat"), "F10": (None, "Auxiliaries & Chemcials"),
        "V10": ("=IF($F10=\"Raw Materials\",INDEX('M-Purchases'!V$1:V$2,MATCH($D6,'M-Purchases'!$D$1:$D$2,0),),"
                "IF($F10=\"Auxiliaries & Chemcials\",INDEX('M-Purchases'!V$3:V$4,MATCH($D6,'M-Purchases'!$D$3:$D$4,0),),0))", None),
        "V11": ("=V9*V7", None), "V12": ("=V10*V8", None),
        "D13": (None, "Total Cost"), "V13": (None, 0.0),
        "D20": (None, "Maintanance Shutdown Costs"),
        "C21": (None, "A Factory"), "V22": (None, 30.0), "V23": (None, 6.0),
        "V24": ("='M-Fix C Inputs'!V1*V23/V22", None),
        "D25": (None, "Total Cost"), "V25": ("=SUM(V24:V24)", None),
    }
    d["V13"] = ("=SUM(V11:V12)", None)
    d["F5"] = (None, "Raw Materials")
    d["F9"] = (None, "Raw Materials")
    s = {SH: d, "M-Purchases": {"D3": (None, "kim"), "V3": (None, 5.0), "D1": (None, "buhar"), "V1": (None, 7.0)},
         "M-Fix C Inputs": {"V1": (None, 90.0)}}
    h = Hesapci(s, list(s))
    g = blok4.Girdiler({}, {"buhar": ("sabit", 4.0)}, {"buhar": (0.0, 0.0, 1.0, 0.0, 0.0)})
    L = {b: (e, m) for b, t, e, m in durus.duruslar(h, s, "V", g, {})}
    assert L["durus_tuketimi"][0] == 2.0 * 7.0 + 3.0 * 5.0          # hammadde dalı: alım fiyatı
    assert L["bakim"] == (18.0, 18.0)

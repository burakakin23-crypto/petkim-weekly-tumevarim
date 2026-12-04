import yaml

from src.model_kod.hesapci import Hesapci
from src.outputs import pano_motor
from src.outputs.pano import CONFIG


def _sayfalar():
    pl = {
        "D2": (None, "A Factory"), "D3": (None, "x - Sales Revenue"), "V3": (None, 50.0),
        "D4": (None, "Trade Goods"), "D5": (None, "t - Sales Revenue"), "V5": (None, 20.0),
        "D6": (None, "Total Sales"), "V6": (None, 70.0),
        "D7": (None, "A Factory"), "D8": (None, "x - Cost of Sales"), "V8": (None, -30.0),
        "D9": (None, "Trade Goods"), "D10": (None, "t - Cost of Sales"), "V10": (None, -15.0),
        "D11": (None, "Total Cost of Sales"), "V11": (None, -45.0),
        "D12": (None, "Gross Profit/Loss"), "V12": ("=V6+V11", None),
        "D13": (None, "EBITDA"), "V13": ("=V12", None),
    }
    oc = {"D1": (None, "x Domestic - Sales Quantity"), "V1": (None, 2.0), "D2": (None, "x Export - Sales Quantity"), "V2": (None, 3.0)}
    tg = {"D1": (None, "t Domestic - Sales Quantity"), "V1": (None, 4.0)}
    return {"M-PL": pl, "M- OC": oc, "M-Traded G.Calc": tg}


def test_pano_motor_verisi():
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    s = _sayfalar()
    h = Hesapci(s, list(s))
    d = pano_motor.build_data(h, s, "V", 2030, 3, [], cfg)
    pl = {r["ad"]: r["lf"] for r in d["pl"]}
    assert pl["Gross Profit/Loss"] == 25.0 / 1e6 and pl["EBITDA"] == 25.0 / 1e6
    u = d["uretim"]["A Factory"][0]
    assert u["hacim"] == 5.0 and u["ciro"] == 50.0 and u["smm"] == 30.0 and u["brut"] == 20.0 and u["fiyat"] == 10.0
    t = d["ticari"][0]
    assert t["ad"] == "t" and t["hacim"] == 4.0 and t["brut"] == 5.0

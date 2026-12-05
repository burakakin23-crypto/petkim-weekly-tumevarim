"""Pano testleri; değerler uydurmadır."""
import json
import re

from src.outputs import pano


def test_render_embeds_data_and_escapes_run_name():
    data = {"baslik": "Başlık", "pl": [], "kartlar": [], "uretim": {}, "gruplanmamis": [], "ticari": [],
            "kopru": None, "bulgular": [], "olusturma": "x"}
    html = pano.render(data, "<koşu>")
    assert "/*VERI*/null" not in html and "&lt;koşu&gt;" in html
    got = json.loads(re.search(r"const D = (\{.*?\});\nconst nf", html, re.S).group(1))
    assert got["baslik"] == "Başlık"


def test_build_data_reads_pl_and_groups(tmp_path):
    from types import SimpleNamespace
    import datetime as dt
    from src.readers import result_file
    serial = float((dt.date(2030, 3, 1) - result_file._EPOCH).days)
    pl = {"B2": (None, "x"), "C2": (None, serial), "B4": (None, "Revenue"), "C4": ("=1", 5.0),
          "B8": (None, "EBITDA"), "C8": ("=C4", 2.0)}
    ps = {"B4": (None, "AYPE"), "C4": (None, 3.0), "D4": (None, 9.0), "H4": (None, 1.0),
          "B5": (None, "MEG"), "C5": (None, 1.0), "B6": (None, "TOTAL")}
    fr = SimpleNamespace(sheets={"PL": pl, "12": ps})
    cfg = {"pl_rows": ["Revenue", "Yok", "EBITDA"], "product_sheet": "12", "groups": {"Polymers": ["AYPE"]}}
    out = pano.build_data(fr, 2030, 3, None, {"T": {"hacim": 2.0, "ciro": 4.0, "smm": 3.0, "brut": 1.0}}, cfg)
    assert [r["lf"] for r in out["pl"]] == [5.0, None, 2.0]
    assert [p["ad"] for p in out["uretim"]["Polymers"]] == ["AYPE"] and [p["ad"] for p in out["gruplanmamis"]] == ["MEG"]
    assert out["kartlar"][0]["deger"] == 2.0 and out["kartlar"][4]["deger"] == 2.0

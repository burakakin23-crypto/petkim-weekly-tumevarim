"""Pano: yönetim sunumunun Petkim sayfalarının verisini gösteren tek dosyalık HTML (gece denemesi).

Rakamlı çıktı yalnız _runs/ altına yazılır. Bu dosya ve şablon rakam içermez.
Kaynaklar: Financial Results (P&L ve ürün sayfası), bağımsız Motor A ticari ürün bloğu (src/model_kod/ticari.py),
köprü (src/bridge.py). Bütçe kolonları bütçe girdisi gelene kadar boştur.

Kullanım: python -m src.outputs.pano --result FR.xlsx --model-alt MA.xlsx --model MODEL.xlsx --year Y --month M --version "…" --out _runs/<koşu>/pano.html
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG = ROOT / "config" / "pano.yaml"
AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _rows_by_label(cells: dict, col: str = "B") -> dict[str, int]:
    out = {}
    for ref, (_, v) in cells.items():
        m = re.fullmatch(rf"{col}(\d+)", ref)
        if m and isinstance(v, str):
            out.setdefault(" ".join(v.split()), int(m.group(1)))
    return out


def build_data(fr, year: int, month: int, bridge_out: dict | None, traded: dict | None, cfg: dict) -> dict:
    """fr: readers.result_file.ResultFile ('PL' ve ürün sayfası okunmuş). traded: {ürün: {hacim, ciro, smm, brut}}."""
    from ..readers.result_file import month_columns
    pl = fr.sheets["PL"]
    lab = _rows_by_label(pl)
    ebitda_row = lab.get("EBITDA")
    cols = [c for c in month_columns(pl, year, month) if ebitda_row and pl.get(f"{c}{ebitda_row}", (None, None))[0]]
    col = cols[0] if len(cols) == 1 else None
    pl_rows = [{"ad": name, "lf": _num(pl.get(f"{col}{lab[name]}", (None, None))[1]) if col and name in lab else None}
               for name in cfg["pl_rows"]]
    ps = fr.sheets.get(cfg["product_sheet"], {})
    plab = _rows_by_label(ps)
    def prod(name):
        r = plab.get(name)
        if r is None:
            return None
        g = lambda c: _num(ps.get(f"{c}{r}", (None, None))[1])
        return {"ad": name, "hacim": g("C"), "ciro": g("D"), "smm": g("E"), "fiyat": g("F"), "maliyet": g("G"), "brut": g("H")}
    grouped = {grp: [p for p in (prod(n) for n in names) if p] for grp, names in cfg["groups"].items()}
    in_groups = {n for names in cfg["groups"].values() for n in names}
    stop = {"Diğer", "Duruş Giderleri", "Ticari Ürünler", "TOTAL"}
    names_in_order = [n for n, _ in sorted(plab.items(), key=lambda x: x[1])]
    cut = names_in_order.index("TOTAL") if "TOTAL" in names_in_order else len(names_in_order)
    ungrouped = [prod(n) for n in names_in_order[:cut] if n not in in_groups and n not in stop]
    get = lambda n: next((r["lf"] for r in pl_rows if r["ad"] == n), None)
    trade_gp = sum(v["brut"] for v in traded.values()) if traded else None
    trade_vol = sum(v["hacim"] for v in traded.values()) if traded else None
    return {
        "baslik": f"Petkim EBITDA Performance – {AYLAR[month - 1]} {year} Forecast",
        "pl": pl_rows,
        "kartlar": [
            {"ad": "Toplam EBITDA", "deger": get("EBITDA"), "birim": "mUSD"},
            {"ad": "Brüt kâr", "deger": get("Gross Profit"), "birim": "mUSD"},
            {"ad": "STAR katkısı", "deger": get("STAR Equity Pick-up"), "birim": "mUSD"},
            {"ad": "Ticari brüt kâr", "deger": None if trade_gp is None else trade_gp / 1e3, "birim": "kUSD"},
            {"ad": "Ticari hacim", "deger": trade_vol, "birim": "ton"},
        ],
        "uretim": grouped,
        "gruplanmamis": [p for p in ungrouped if p],
        "ticari": [{"ad": k, **v} for k, v in sorted((traded or {}).items(), key=lambda x: -abs(x[1]["brut"]))],
        "kopru": (bridge_out or {}).get("steps"),
        "bulgular": [{"sinif": i.severity, "kod": i.code, "metin": i.message, "yer": i.location or ""} for i in (bridge_out or {}).get("issues", [])],
        "olusturma": dt.datetime.now().strftime("%d.%m.%Y %H:%M"),
    }


TEMPLATE = Path(__file__).with_name("pano_sablon.html")


def render(data: dict, run_name: str) -> str:
    t = TEMPLATE.read_text(encoding="utf-8")
    return t.replace("/*VERI*/null", json.dumps(data, ensure_ascii=False, default=lambda o: None)).replace("{{KOSU}}", html.escape(run_name))


def traded_from(model_alt, model, year: int, month: int) -> dict:
    """Ticari ürünler: Model Alt girdileri + modelin ticari stok girdisi (açılış) → bağımsız blokla hesap."""
    from ..model_kod import ticari
    from ..readers.result_file import read
    ma = read(model_alt, ["M-Traded G.Inputs"]).sheets["M-Traded G.Inputs"]
    gi = read(model, ["Traded G.Inv Inputs", "Controls"]).sheets
    start = _num(gi["Controls"].get("F27", (None, None))[1])          # ForecastStartPeriod (modelin adlandırılmış hücresi)
    period_row = next(int(k[1:]) for k, (_, v) in ma.items() if re.fullmatch(r"H\d+", k) and v == "Start of period")
    serial = lambda y, m: float((dt.date(y, m, 1) - (dt.date(1900, 1, 1) - dt.timedelta(days=2))).days)
    cols = sorted([re.match(r"[A-Z]+", k).group(0) for k, (_, v) in ma.items()
                   if re.fullmatch(rf"[A-Z]+{period_row}", k) and isinstance(v, float) and start <= v <= serial(year, month)],
                  key=lambda c: (len(c), c))
    opening = {}
    inv = gi["Traded G.Inv Inputs"]
    for ref, (_, v) in inv.items():
        m = re.fullmatch(r"D(\d+)", ref)
        if m and isinstance(v, str):
            opening[ticari.norm(v)] = (_num(inv.get(f"G{m.group(1)}", (None, None))[1]) or 0.0,
                                       _num(inv.get(f"I{m.group(1)}", (None, None))[1]) or 0.0)
    out = {}
    for p, months in ticari.read_inputs(ma, cols).items():
        r = ticari.compute(months, cols, opening.get(p, (0.0, 0.0)))[cols[-1]]
        if r.sales_qty or r.revenue or r.cogs:
            out[p] = {"hacim": r.sales_qty, "ciro": r.revenue, "smm": r.cogs, "brut": r.gross_profit}
    return out


def main(argv=None) -> int:
    from .. import bridge
    from ..readers import result_file
    ap = argparse.ArgumentParser(prog="python -m src.outputs.pano")
    for a in ("--result", "--model-alt", "--model", "--version", "--out"):
        ap.add_argument(a, required=a != "--model")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    bcfg = bridge.load_config()
    fr = result_file.read(a.result, sorted({"PL", cfg["product_sheet"], *bcfg.get("extra_sheets", [])}))
    bout = bridge.build(fr, a.year, a.month, config=bcfg)
    traded = traded_from(a.model_alt, a.model, a.year, a.month) if a.model else None
    data = build_data(fr, a.year, a.month, bout, traded, cfg)
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(data, f"{out.parent.name} · {a.version}"), encoding="utf-8")
    print(f"yazıldı: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

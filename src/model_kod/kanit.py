"""Gece kanıtlarının repodan tekrar üretimi (rakamsız çıktı): Python yolu + elle bloklar + EBITDA köprüsü.

Kullanım (gerçek paket repo dışında): python -m src.model_kod.kanit --model M.xlsx --source GIRDI.xlsx … --year Y --month M
Çıktı yalnız sayım ve evet/hayırdır; rakam basılmaz.
"""
from __future__ import annotations

import argparse
import sys
import threading

from ..engine_a import py_motor
from ..model_kod.hesapci import col2n, n2col
from . import elle_kontrol


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m src.model_kod.kanit")
    ap.add_argument("--model", required=True)
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    a = ap.parse_args(argv)
    sys.setrecursionlimit(200000)
    threading.stack_size(1 << 29)
    sonuc = {"kod": 1}

    def is_():
        r = py_motor.run(a.model, a.year, a.month, sources=a.source)
        bl = [i for i in r["issues"] if i.severity == "Blocker"]
        print(f"Python yolu: {len(r['lines'])} P&L satırı, {r.get('rounds')} tur, Blocker {len(bl)}")
        if bl or r.get("hesapci") is None:
            for i in bl:
                print(f"  {i.code}: {i.message}")
            return
        h, S, K = r["hesapci"], r["sayfalar"], r["kolon"]
        ok = True
        for d in elle_kontrol.kontrol(h, S, K):
            print(f"Elle blok – {d['blok']}: {d['esit']}/{d['toplam']} eşit")
            ok &= d["esit"] == d["toplam"]
        onceki = [n2col(c) for c in range(1, col2n(K) + 1) if h.cell("M-PL", f"{n2col(c)}4") == "Forecast"]
        k = elle_kontrol.ebitda_koprusu(h, S, K, onceki)
        z, bulgu = elle_kontrol.pl_zinciri(k)
        print(f"EBITDA köprüsü: elle = model {sum(k['elle_model_ile_esit'].values())}/{len(k['elle'])}, kalan sıfır: {k['kalan_sifir']}")
        print(f"Kaynak sayacı: {z.sayac}; kıyas Blocker {sum(1 for b in bulgu if b.severity == 'Blocker')}")
        ok &= k["kalan_sifir"] and all(k["elle_model_ile_esit"].values())
        sonuc["kod"] = 0 if ok else 1

    th = threading.Thread(target=is_)
    th.start()
    th.join()
    return sonuc["kod"]


if __name__ == "__main__":
    raise SystemExit(main())

"""Gece kanıtlarının repodan tekrar üretimi (rakamsız çıktı): Python yolu + elle bloklar + EBITDA köprüsü.

Kullanım (gerçek paket repo dışında): python -m src.model_kod.kanit --model M.xlsx --source GIRDI.xlsx … --year Y --month M
Çıktı yalnız sayım ve evet/hayırdır; rakam basılmaz.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import threading

from ..engine_a import py_motor
from ..model_kod.hesapci import col2n, n2col
from . import elle_kontrol


def tahmin_kolonlari(h, S: dict, K: str, sheet: str = "M-PL") -> list[str]:
    """Koşu ayına kadar forecast ay kolonları: dönem türü satırı ("Period type") içerikten bulunur."""
    cells = S.get(sheet, {})
    satir = next((int(k[1:]) for k, (_, v) in cells.items() if k[0] in "BCDEFGH" and k[1:].isdigit()
                  and isinstance(v, str) and v.strip() == "Period type"), None)
    if satir is None:
        return []
    return [n2col(c) for c in range(1, col2n(K) + 1) if h.cell(sheet, f"{n2col(c)}{satir}") == "Forecast"]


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
            ok &= d["toplam"] > 0 and d["esit"] == d["toplam"]          # hiç kalem tanınmadıysa başarı sayılmaz
        onceki = tahmin_kolonlari(h, S, K)
        k = elle_kontrol.ebitda_koprusu(h, S, K, onceki)
        z, bulgu = elle_kontrol.pl_zinciri(k)
        print(f"EBITDA köprüsü: elle = model {sum(k['elle_model_ile_esit'].values())}/{len(k['elle'])}, kalan sıfır: {k['kalan_sifir']}")
        kb = sum(1 for b in bulgu if b.severity == "Blocker")
        print(f"Kaynak sayacı: {z.sayac}; kıyas Blocker {kb}")
        mh = sum(k["model_hucresi_girdi"].values())
        print(f"Elle satırların model hücresi girdileri: {mh} ({len(k['model_hucresi_girdi'])} kategori); "
              f"zincir sayacıyla aynı: {z.sayac.get('elle_satir_model_hucresi_girdisi') == mh}")
        from ..kapi import temiz_kosu
        from .elle_pl import kaynak_sayaci
        tk = temiz_kosu([("ana_model", Path(a.model).name)], kaynak_sayaci(z.sayac))   # kanıt komutu modeli açar
        print(f"Kapı (temiz koşu): modelsiz {tk['modelsiz']}; açık değerler {tk['acik_degerler']}; yasak dosya {len(tk['yasak_dosyalar'])}")
        if k["fiyatsiz_urun"]:
            print(f"Stok fiyatı olmayan satışlı ürün: {len(k['fiyatsiz_urun'])} – {', '.join(k['fiyatsiz_urun'][:10])}")
        ok &= k["kalan_sifir"] and all(k["elle_model_ile_esit"].values()) and kb == 0 and not k["fiyatsiz_urun"]
        sonuc["kod"] = 0 if ok else 1

    th = threading.Thread(target=is_)
    th.start()
    th.join()
    return sonuc["kod"]


if __name__ == "__main__":
    raise SystemExit(main())

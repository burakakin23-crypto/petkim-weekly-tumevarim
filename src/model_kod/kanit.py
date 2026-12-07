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
    ap.add_argument("--ticari-okuyucu", action="store_true",
                    help="ticari girdileri Model Alt'tan etiketle oku (dikey dilim 1); Model Alt --source içinde olmalı")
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
        ticari_girdi = None
        if a.ticari_okuyucu:
            from . import okuyucu_ticari
            from ..readers import result_file
            alt = next((p for p in a.source if "M-Traded G.Inputs" in result_file.sheet_names(p)), None) \
                if hasattr(result_file, "sheet_names") else None
            if alt is None:
                import openpyxl
                for p in a.source:
                    wb = openpyxl.load_workbook(p, read_only=True)
                    if "M-Traded G.Inputs" in wb.sheetnames:
                        alt = p
                    wb.close()
                    if alt:
                        break
            if alt is None:
                print("Ticari okuyucu: Model Alt (M-Traded G.Inputs) kaynaklarda yok")
                return
            d = okuyucu_ticari.dilim(r, alt, onceki, K, a.year, (a.month - len(onceki) + 1, a.month))
            if "blocker" in d:
                print(f"Ticari okuyucu Blocker: {d['blocker']}")
                return
            ticari_girdi = okuyucu_ticari.ticari_girdisi(r, alt, onceki, a.year, (a.month - len(onceki) + 1, a.month))
            mt = d["mutabakat"]
            print(f"Ticari dilim: mutabakat {mt['esit']}/{mt['toplam']}; modelle kıyas {d['model_kiyasi']}; "
                  f"varsayılan {len(d['okuma_bulgu']['varsayilan'])}; çift etiket {len(d['okuma_bulgu']['belirsiz'])}")
        k = elle_kontrol.ebitda_koprusu(h, S, K, onceki, ticari_girdi=ticari_girdi)
        z, bulgu = elle_kontrol.pl_zinciri(k)
        print(f"EBITDA köprüsü: elle = model {sum(k['elle_model_ile_esit'].values())}/{len(k['elle'])}, kalan sıfır: {k['kalan_sifir']}")
        kb = sum(1 for b in bulgu if b.severity == "Blocker")
        print(f"Kaynak sayacı: {z.sayac}; kıyas Blocker {kb}")
        mh = sum(k["model_hucresi_girdi"].values())
        print(f"Elle satırların model hücresi girdileri: {mh} ({len(k['model_hucresi_girdi'])} kategori); "
              f"zincir sayacıyla aynı: {z.sayac.get('elle_satir_model_hucresi_girdisi') == mh}")
        from ..kapi import temiz_kosu
        from .elle_pl import kaynak_sayaci
        degerler = kaynak_sayaci(z.sayac)
        if ticari_girdi is not None:
            degerler["belirsiz"] = len(d["okuma_bulgu"]["belirsiz"])          # çift etiket temiz koşuyu açık bırakır (K-G11)
            degerler["varsayilan"] = len(d["okuma_bulgu"]["varsayilan"])
        tk = temiz_kosu([("ana_model", Path(a.model).name)], degerler, izinli=set())   # kanıt komutu modeli açar
        print(f"Kapı (temiz koşu): modelsiz {tk['modelsiz']}; açık değerler {tk['acik_degerler']}; "
              f"izinsiz dosya {len(tk['yasak_dosyalar'])}; erişim kaydı {tk['erisim_kaydi']} (kanıt komutu beyanı)")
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

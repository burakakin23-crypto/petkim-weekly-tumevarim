"""Motor A regresyon sınavı: LibreOffice yolu ↔ Python yolu, aynı (bilerek bozulmuş) girdiyle.

Sınav, girdinin modelin kayıtlı durumundan farklı olduğu bir haftayı taklit eder: model girdi dosyasının
(Motor A'nın girdi sayfalarındaki) bütün sayı hücreleri aynı oranla çarpılmış bir kopyası üretilir; iki motor bu
kopyayla koşar ve koşu ayının P&L satırları satır satır karşılaştırılır. Çıktı yalnız sayım ve evet/hayırdır.
Bozuk kopya gerçek veriden üretildiği için yalnız `_staging/` altına yazılır (repo dışı).

Çıkış kodu teşhis kipine bağlıdır: karma girdi formülleri (#96 açık) LibreOffice yolundaki gibi önbellekte
bırakıldığında iki yol satır satır aynı olmalıdır. Normal kipteki fark (karma formüllerin girdiden hesaplanması)
bilgi olarak yazılır, sınavı düşürmez. Python yolu koşu yolu olduğu için (#90) her motor değişikliğinden sonra
gerçek pakette çalıştırılır (skill `petkim-motor-degisikligi`).

Kullanım (gerçek pakette elle): python -m src.engine_a.sinav --model M.xlsx --source GIRDI.xlsx … --year Y --month M [--oran 1.05]
"""
from __future__ import annotations

import argparse
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
STAGING = ROOT / "_staging" / "sinav"


def bozuk_kopya(kaynak, cikti, oran: float, sayfalar) -> int:
    """Kaynağın verilen sayfalarındaki sayı hücrelerini `oran` ile çarpar (değer olarak); değişen hücre sayısı."""
    import openpyxl
    wb = openpyxl.load_workbook(kaynak, data_only=True)
    import datetime as dt
    n = 0
    for ad in sayfalar:
        if ad not in wb.sheetnames:
            continue
        ws = wb[ad]
        # ay kolonları: başlık satırlarında tarih taşıyan kolonlar (içerikten); kod, ay, yıl kolonları bozulmaz
        ay_kolonlari = {c.column for row in ws.iter_rows(max_row=12) for c in row if isinstance(c.value, dt.datetime)}
        for row in ws.iter_rows(min_row=13 if ay_kolonlari else 1):
            for c in row:
                if ay_kolonlari and c.column not in ay_kolonlari:
                    continue
                v = c.value
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if float(v).is_integer() and 1900 <= v <= 2100:
                        continue                     # yıl gibi kimlik sayıları bozulmaz
                    c.value = float(v) * oran
                    n += 1
    Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    wb.save(cikti)
    return n


def karsilastir(a: list[dict], b: list[dict], goreli: float = 1e-6) -> dict:
    """İki P&L satır listesini (row, label, value) satır numarasıyla eşler; sayım döner."""
    bb = {x["row"]: x for x in b}
    esit, farkli, eksik = 0, [], 0
    for x in a:
        y = bb.get(x["row"])
        if y is None:
            eksik += 1
        elif abs(x["value"] - y["value"]) <= goreli * max(1.0, abs(x["value"])):
            esit += 1
        else:
            farkli.append(x["label"])
    eb = [(x, bb.get(x["row"])) for x in a if x["label"] == "EBITDA"]
    ebitda = bool(eb) and eb[0][1] is not None and abs(eb[0][0]["value"] - eb[0][1]["value"]) <= goreli * max(1.0, abs(eb[0][0]["value"]))
    return {"esit": esit, "farkli": len(farkli), "farkli_satirlar": farkli, "eksik": eksik + len(set(bb) - {x["row"] for x in a}),
            "ebitda_esit": ebitda}


def main(argv=None) -> int:
    from . import load_config, py_motor, run as lo_run
    ap = argparse.ArgumentParser(prog="python -m src.engine_a.sinav")
    ap.add_argument("--model", required=True)
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--oran", type=float, default=1.05)
    a = ap.parse_args(argv)
    cfg = load_config()
    # bozulacak girdi: Motor A'nın girdi sayfalarını taşıyan dosya (içerikten)
    hedef = [s for s in a.source if set(cfg["input_sheets"]) <= set(py_motor._sayfa_adlari(s))
             and cfg["pl_sheet"] not in set(py_motor._sayfa_adlari(s))]
    if len(hedef) != 1:
        print(f"Blocker  sinav_girdi: girdi sayfalarını taşıyan {len(hedef)} dosya bulundu (1 olmalı)")
        return 1
    kopya = STAGING / f"bozuk_{Path(hedef[0]).name}"
    n = bozuk_kopya(hedef[0], kopya, a.oran, cfg["input_sheets"])
    kaynaklar = [str(kopya) if s == hedef[0] else s for s in a.source]
    print(f"bozuk kopya: {n} hücre çarpıldı")
    t = time.time()
    py = {}
    sys.setrecursionlimit(200000)
    threading.stack_size(1 << 29)
    th = threading.Thread(target=lambda: py.update(py_motor.run(a.model, a.year, a.month, cfg, kaynaklar)))
    th.start()
    th.join()
    print(f"Python yolu: {time.time() - t:.0f} sn, {len(py.get('lines', []))} satır")
    py2 = {}
    th = threading.Thread(target=lambda: py2.update(py_motor.run(a.model, a.year, a.month, cfg, kaynaklar,
                                                                  karma_girdiden=False)))
    th.start()
    th.join()
    t = time.time()
    lo = lo_run(a.model, a.year, a.month, cfg, kaynaklar)
    print(f"LibreOffice yolu: {time.time() - t:.0f} sn, {len(lo.get('lines', []))} satır")
    import json
    (STAGING / "sonuc.json").write_text(json.dumps({"lo": lo.get("lines", []), "py": py.get("lines", []),
                                                     "py_lo_uyumlu": py2.get("lines", [])}), encoding="utf-8")
    k2 = karsilastir(lo.get("lines", []), py2.get("lines", []))
    print(f"(teşhis) karma formüller önbellekte bırakılınca: eşit {k2['esit']} | farklı {k2['farkli']} | "
          f"eksik {k2['eksik']} | EBITDA eşit: {k2['ebitda_esit']}")
    k = karsilastir(lo.get("lines", []), py.get("lines", []))
    print(f"eşit {k['esit']} | farklı {k['farkli']} | eksik {k['eksik']} | EBITDA eşit: {k['ebitda_esit']}")
    if k["farkli_satirlar"]:
        print("farklı satırlar:", "; ".join(k["farkli_satirlar"][:20]))
    gecti = k2["farkli"] == 0 and k2["eksik"] == 0 and k2["ebitda_esit"] and bool(lo.get("lines"))
    print(f"sınav (teşhis kipi): {'GEÇTİ' if gecti else 'GEÇMEDİ'}")
    return 0 if gecti else 1


if __name__ == "__main__":
    raise SystemExit(main())

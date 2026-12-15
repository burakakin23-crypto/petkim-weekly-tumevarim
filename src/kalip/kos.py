"""Aylık kalıpla haftalık koşu: Model Alt RAW'dan üretilir, aylık model koşu ayına çevrilir, Motor A çalışır.

Haftalık model ve Model Alt girdi değildir. Çıktı: P&L satırları ve bulgular (JSON), koşu klasörüne.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from ..common import BLOCKER
from ..engine_a import load_config, py_motor
from ..model_alt import uret as ma
from ..readers import result_file
from . import ay_cevir, model_hazirla, star_pay


def calistir(aylik_model_xlsb, yil, ay, tarif_yolu, raw: dict, stok_raporlari: list, ek_girdiler: list, klasor,
             log=print, hazir_xlsx=None, star_sonuc=None):
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    hbul = []
    if hazir_xlsx:
        aylik_model = Path(hazir_xlsx)
    else:
        aylik_model, hbul = model_hazirla.hazirla(aylik_model_xlsb, klasor / "model")
        log(f"model hazırlandı: {time.time() - t0:.0f} sn")
    tarif = json.load(open(tarif_yolu, encoding="utf-8"))
    out, bul = ma.uret(tarif, raw, yil, ay)
    ma_yol = klasor / "Model Alt (uretilen).xlsx"
    bul = hbul + bul + ma.yaz(out, tarif, aylik_model, ma_yol,
                                 duzelt=lambda s: model_hazirla.onbellek_yaz(s, aylik_model_xlsb))
    log(f"Model Alt üretildi: {len(out)} hedef, {time.time() - t0:.0f} sn")
    if any(b.severity == BLOCKER for b in bul):
        return {"lines": [], "issues": bul}
    raporlar = {}
    for p in stok_raporlari:
        raporlar[str(p)] = result_file.read(p, py_motor._sayfa_adlari(p)).sheets
    star_s = result_file.read(star_sonuc, ["PL"]).sheets if star_sonuc else None
    ay_kol = star_pay.ay_kolonu_xlsb(aylik_model_xlsb, yil, ay)
    cfg = load_config()
    cfg = dict(cfg)
    cfg["input_sheets"] = list(cfg.get("input_sheets", [])) + [ay_cevir.STOK_SAYFASI]
    sonuc = py_motor.calistir(aylik_model, yil, ay, cfg, sources=[str(ma_yol)] + [str(p) for p in stok_raporlari]
                              + [str(p) for p in ek_girdiler], log=log,
                              degistir=lambda s: model_hazirla.onbellek_yaz(s, aylik_model_xlsb)
                              + ay_cevir.uygula(s, aylik_model, yil, ay, raporlar)
                              + (star_pay.uygula(s, aylik_model, ay_kol, yil, ay, star_s) if ay_kol else []))
    sonuc["issues"] = bul + sonuc.get("issues", [])
    (klasor / "pl.json").write_text(json.dumps(sonuc.get("lines", []), ensure_ascii=False, default=str), encoding="utf-8")
    (klasor / "bulgular.json").write_text(json.dumps([vars(i) for i in sonuc["issues"]], ensure_ascii=False,
                                                     default=str, indent=1), encoding="utf-8")
    log(f"bitti: {time.time() - t0:.0f} sn")
    return sonuc


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aylık kalıpla haftalık koşu")
    ap.add_argument("--aylik-model", required=True, help="aylık n+m model (.xlsb)")
    ap.add_argument("--hazir-xlsx", help="daha önce hazırlanmış .xlsx kopyası (çeviriyi atlamak için)")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--tarif", default="config/model_alt_tarif.json")
    for k in ("forecast-raw", "hammadde-raw", "uretim-raw", "gaz", "forecast-aylik-raw", "star-model"):
        ap.add_argument("--" + k)
    ap.add_argument("--star-sonuc", help="koşu periyodunun STAR Financial Results dosyası (özkaynak payı)")
    ap.add_argument("--stok-raporu", action="append", default=[])
    ap.add_argument("--girdi", action="append", default=[], help="motora verilecek ek girdi dosyası")
    ap.add_argument("--klasor", required=True)
    a = ap.parse_args(argv)
    raw = {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw, "gaz": a.gaz,
           "forecast_aylik": a.forecast_aylik_raw, "star": a.star_model}
    s = calistir(a.aylik_model, a.year, a.month, a.tarif, raw, a.stok_raporu, a.girdi, a.klasor,
                 log=lambda m: print(m, flush=True), hazir_xlsx=a.hazir_xlsx, star_sonuc=a.star_sonuc)
    for i in s["issues"]:
        print(f"{i.severity:8} {i.code}: {i.message}" + (f" [{i.location[:300]}]" if getattr(i, 'location', None) else ""))
    print("P&L satırı:", len(s.get("lines", [])))
    return 1 if any(i.severity == BLOCKER for i in s["issues"]) else 0


if __name__ == "__main__":
    sys.exit(main())

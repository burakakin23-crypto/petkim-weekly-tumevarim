"""Aylık kalıpla haftalık koşu: Model Alt RAW'dan üretilir, aylık model koşu ayına çevrilir, Motor A çalışır.

Haftalık model ve Model Alt girdi değildir. Çıktı: P&L satırları ve bulgular (JSON), koşu klasörüne.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from .. import intake_kontrol as ik
from ..common import BLOCKER, Issue
from ..engine_a import load_config, py_motor
from ..model_alt import uret as ma
from ..readers import result_file
from . import ay_cevir, model_hazirla, star_pay


EKSI_STOK_TUR = 3            # ekleme + yeniden koşu en çok bu kadar yinelenir (iş eşiği değil, döngü sınırı)


def eksi_stok_kapat(kos_bir, ekler: dict, log=print) -> dict:
    """Koşar; eksiye dönen kalem varsa açılış stoğuna kapanışı sıfıra getiren miktarı ekleyip yeniden koşar.

    Kullanıcı kararı (15.12.2026): eksi stok bildirilir ve açılış stoğuna, stok eksiye dönmeyecek kadar miktar
    eklenir; ekip ayrı karar vermedikçe böyle ilerlenir. `kos_bir()` motoru `ekler` sözlüğündeki eklemelerle
    çalıştırır ({açılış hücresi: miktar}); bu işlev `ekler`i doldurur. Açılış hücresi stok giriş sayfasında
    olmayan kalem kapatılmaz, bulgusu (stok_eksi) kalır. Ekleme öncesi P&L bulgunun verisinde saklanır."""
    from ..common import WARNING, Issue
    kapatilan, ilk_pl = [], None
    sonuc = kos_bir()
    for _tur in range(EKSI_STOK_TUR):
        yeni = [i for i in sonuc.get("issues", []) if i.code == "stok_eksi"
                and (i.data or {}).get("acilis_sayfa") == ay_cevir.STOK_SAYFASI]
        if not yeni:
            break
        if ilk_pl is None:
            ilk_pl = sonuc.get("lines", [])
        for i in yeni:
            d = i.data
            ekler[d["acilis_hucre"]] = ekler.get(d["acilis_hucre"], 0.0) + (-d["kapanis"])
            kapatilan.append({"kalem": d["kalem"], "eklenen": -d["kapanis"], "hucre": d["acilis_hucre"],
                              "birim_maliyet_var": d.get("acilis_birim_maliyeti_var"), "hareket": d.get("hareket")})
        log(f"eksi stok: {len(yeni)} kalemin açılış stoğuna ekleme yapıldı, yeniden koşuluyor")
        sonuc = kos_bir()
    if kapatilan:
        maliyetsiz = sorted({k["kalem"] for k in kapatilan if not k["birim_maliyet_var"]})
        sonuc.setdefault("issues", []).append(Issue(
            WARNING, "stok_eksi_kapatildi",
            "eksiye dönen kalemlerin açılış stoğuna, kapanışı sıfıra getiren miktar eklendi: "
            + ", ".join(sorted({k["kalem"] for k in kapatilan}))
            + (f". Açılışta birim maliyeti olmayan kalem (eklenen miktar maliyetsiz girer): {', '.join(maliyetsiz)}"
               if maliyetsiz else ""),
            ay_cevir.STOK_SAYFASI, {"kalemler": kapatilan, "ekleme_oncesi_pl": ilk_pl}))
    return sonuc


def girdi_dosyalari(aylik_model_xlsb, raw: dict, stok_raporlari: list, ek_girdiler: list, star_sonuc=None) -> dict:
    """Koşunun okuduğu her dosya, rolüyle (rol → yol). Onay bu listeye verilir; roller çağrının kendisinden gelir."""
    d = {"aylik_model": aylik_model_xlsb}
    d.update({k: v for k, v in (raw or {}).items() if v})
    d.update({f"stok_raporu_{i}": p for i, p in enumerate(stok_raporlari or [], 1)})
    d.update({f"ek_girdi_{i}": p for i, p in enumerate(ek_girdiler or [], 1)})
    if star_sonuc:
        d["star_sonuc"] = star_sonuc
    return {k: Path(v) for k, v in d.items()}


def onay_kapisi(dosyalar: dict, yil: int, ay: int, surum, kok=None) -> list:
    """Kalıp koşusu da kullanıcının onayladığı girdilerle çalışır (eski yoldaki `src/run.py` kuralı).
    Periyot ve versiyon verilmediyse ya da onay kaydı yoksa / girdiler değiştiyse Blocker."""
    if not surum:
        return [Issue(BLOCKER, "intake_onayi_yok", "periyot ve versiyon verilmedi; onay periyot ve versiyona verilir")]
    eksik = sorted(str(p) for p in dosyalar.values() if not Path(p).exists())
    if eksik:
        return [Issue(BLOCKER, "girdi_dosyasi_yok", "koşuya verilen dosya bulunamadı", "; ".join(eksik))]
    return ik.onay_kontrol(list(dosyalar.values()), yil, ay, surum, Path(kok) if kok else ik.ONAY_KLASORU)


def calistir(aylik_model_xlsb, yil, ay, tarif_yolu, raw: dict, stok_raporlari: list, ek_girdiler: list, klasor,
             log=print, hazir_xlsx=None, star_sonuc=None, surum=None, onay_kok=None):
    onay = onay_kapisi(girdi_dosyalari(aylik_model_xlsb, raw, stok_raporlari, ek_girdiler, star_sonuc), yil, ay, surum, onay_kok)
    if any(i.severity == BLOCKER for i in onay):
        return {"issues": onay, "lines": [], "onaysiz": True}     # klasör, pano ve paket yazılmaz
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    hbul = []
    if hazir_xlsx:
        aylik_model = Path(hazir_xlsx)
    else:
        aylik_model, hbul = model_hazirla.hazirla(aylik_model_xlsb, klasor / "model")
        log(f"model hazırlandı: {time.time() - t0:.0f} sn")
    tarif = ma.tarif_oku(tarif_yolu)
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
    ekler = {}

    def kos_bir():
        return py_motor.calistir(aylik_model, yil, ay, cfg, sources=[str(ma_yol)] + [str(p) for p in stok_raporlari]
                                 + [str(p) for p in ek_girdiler], log=log,
                                 degistir=lambda s: model_hazirla.onbellek_yaz(s, aylik_model_xlsb)
                                 + ay_cevir.uygula(s, aylik_model, yil, ay, raporlar, ay_kol)
                                 + (star_pay.uygula(s, aylik_model, ay_kol, yil, ay, star_s) if ay_kol else [])
                                 + ay_cevir.stok_ekle(s, ekler))

    sonuc = eksi_stok_kapat(kos_bir, ekler, log)
    sonuc["issues"] = onay + bul + sonuc.get("issues", [])
    if sonuc.get("hesapci") is not None:                 # pano: STAR iskeleti, modelin kendi başlıklarıyla
        from ..outputs import pano_motor
        girdiler = [{"ad": Path(p).name} for p in [*filter(None, raw.values()), *stok_raporlari, *ek_girdiler,
                                                   *([star_sonuc] if star_sonuc else [])]]
        yol, hata = pano_motor.uret(sonuc, yil, ay, surum or klasor.name, klasor, issues=sonuc["issues"],
                                    girdiler=girdiler)
        if yol is None:
            from ..common import WARNING, Issue
            sonuc["issues"].append(Issue(WARNING, "pano_uretilmedi", f"Pano üretilmedi: {hata}"))
        else:
            log(f"yazıldı: {yol}")
    pl_xlsx(sonuc.get("lines", []), klasor / "PL.xlsx", yil, ay)
    (klasor / "pl.json").write_text(json.dumps(sonuc.get("lines", []), ensure_ascii=False, default=str), encoding="utf-8")
    (klasor / "bulgular.json").write_text(json.dumps([vars(i) for i in sonuc["issues"]], ensure_ascii=False,
                                                     default=str, indent=1), encoding="utf-8")
    paket = paketle(klasor)
    log(f"yazıldı: {paket}")
    log(f"bitti: {time.time() - t0:.0f} sn")
    return sonuc


def pl_xlsx(lines: list, yol, yil, ay):
    """Koşu ayının P&L satırları (modelin kendi etiketleriyle, USD)."""
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "P&L"
    ws.append(["Satır", "Kalem", f"{yil}-{ay:02d} (USD)"])
    for l in lines:
        ws.append([l.get("row"), l.get("label"), l.get("value")])
    ws.column_dimensions["B"].width = 48
    ws.column_dimensions["C"].width = 18
    for c in ws["C"][1:]:
        c.number_format = "#,##0;(#,##0)"
    wb.save(yol)


PAKET_DOSYALARI = ("pano.html", "PL.xlsx", "Model Alt (uretilen).xlsx", "bulgular.json", "ozet.json")


def paketle(klasor) -> Path:
    """Koşu çıktılarını tek zip'e koyar (_runs/ altında kalır, repoya girmez)."""
    import zipfile
    klasor = Path(klasor)
    zp = klasor / f"{klasor.name}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for ad in PAKET_DOSYALARI:
            if (klasor / ad).exists():
                z.write(klasor / ad, ad)
    return zp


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
    ap.add_argument("--version", help="periyot ve versiyon (onay bu ada verilir; pano etiketi)")
    ap.add_argument("--onay-tablosu", action="store_true", help="koşmadan, onaylanacak girdi tablosunu yaz")
    ap.add_argument("--approve", action="store_true",
                    help="onayı kaydet – yalnız kullanıcı bu koşu için açıkça 'onaylıyorum' dedikten sonra; koşu yapmaz")
    a = ap.parse_args(argv)
    raw = {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw, "gaz": a.gaz,
           "forecast_aylik": a.forecast_aylik_raw, "star": a.star_model}
    if a.onay_tablosu or a.approve:
        dosyalar = girdi_dosyalari(a.aylik_model, raw, a.stok_raporu, a.girdi, a.star_sonuc)
        print(f"ONAY TABLOSU – {a.year}-{a.month:02d} · {a.version or '(periyot ve versiyon verilmedi)'}")
        for rol, yol in dosyalar.items():
            print(f"  {rol:18} {yol.name}" + ("" if yol.exists() else "   [DOSYA YOK]"))
        if not a.approve:
            print("Onay için kullanıcıya gösterin; kullanıcı açıkça 'onaylıyorum' derse aynı komutu --approve ile çalıştırın.")
            return 0
        if not a.version or any(not p.exists() for p in dosyalar.values()):
            print("onay yazılmadı: periyot ve versiyon gerekli, bütün dosyalar bulunmalı")
            return 1
        yol = ik.onay_yaz(list(dosyalar.values()), {p.name: rol for rol, p in dosyalar.items()}, a.year, a.month, a.version,
                          kok=ik.ONAY_KLASORU, ek={"yol": "kalip"})
        print(f"onay yazıldı: {yol}")
        return 0
    s = calistir(a.aylik_model, a.year, a.month, a.tarif, raw, a.stok_raporu, a.girdi, a.klasor,
                 log=lambda m: print(m, flush=True), hazir_xlsx=a.hazir_xlsx, star_sonuc=a.star_sonuc, surum=a.version)
    for i in s["issues"]:
        print(f"{i.severity:8} {i.code}: {i.message}" + (f" [{i.location[:300]}]" if getattr(i, 'location', None) else ""))
    print("P&L satırı:", len(s.get("lines", [])))
    return 1 if any(i.severity == BLOCKER for i in s["issues"]) else 0


if __name__ == "__main__":
    sys.exit(main())

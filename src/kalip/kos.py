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
from . import ay_cevir, model_hazirla, star_pay, stok_grup, yil_kalibi


EKSI_STOK_TUR = 3            # ekleme + yeniden koşu en çok bu kadar yinelenir (iş eşiği değil, döngü sınırı)


def eksi_stok_kapat(kos_bir, ekler: dict, log=print) -> dict:
    """Koşar; eksiye dönen kalem varsa kapanışı sıfıra getiren miktarı ekleyip yeniden koşar.

    Kullanıcı kararları (15.12.2026): eksi stok bildirilir ve açılış stoğuna, stok eksiye dönmeyecek kadar miktar
    eklenir; ekip ayrı karar vermedikçe böyle ilerlenir. Açılışta birim maliyeti olmayan kalemde ekleme açılışa
    değil alım miktarına yapılır (alım fiyatıyla değerlenir; açılışa eklenirse maliyetsiz girerdi).
    `kos_bir()` motoru `ekler` sözlüğündeki eklemelerle çalıştırır ({(sayfa, hücre): miktar}); bu işlev `ekler`i
    doldurur. Eklenecek hücresi bulunamayan kalem kapatılmaz, bulgusu (stok_eksi) kalır. Ekleme öncesi P&L
    bulgunun verisinde saklanır."""
    from ..common import WARNING, Issue
    kapatilan, ilk_pl = [], None
    sonuc = kos_bir()
    for _tur in range(EKSI_STOK_TUR):
        yeni = []
        for i in sonuc.get("issues", []):
            d = i.data or {}
            if i.code != "stok_eksi":
                continue
            if d.get("acilis_sayfa") == ay_cevir.STOK_SAYFASI and d.get("acilis_birim_maliyeti_var"):
                yeni.append((d, "açılış", (d["acilis_sayfa"], d["acilis_hucre"])))
            elif d.get("alim_hucre"):
                yeni.append((d, "alım", (d["alim_sayfa"], d["alim_hucre"])))
        if not yeni:
            break
        if ilk_pl is None:
            ilk_pl = sonuc.get("lines", [])
        for d, yer, hucre in yeni:
            ekler[hucre] = ekler.get(hucre, 0.0) + (-d["kapanis"])
            kapatilan.append({"kalem": d["kalem"], "eklenen": -d["kapanis"], "yer": yer, "sayfa": hucre[0], "hucre": hucre[1],
                              "alim_fiyati_var": d.get("alim_fiyati_var") if yer == "alım" else None,
                              "hareket": d.get("hareket")})
        log(f"eksi stok: {len(yeni)} kalemde ekleme yapıldı, yeniden koşuluyor")
        sonuc = kos_bir()
    if kapatilan:
        ad = lambda yer: ", ".join(sorted({k["kalem"] for k in kapatilan if k["yer"] == yer}))
        fiyatsiz = sorted({k["kalem"] for k in kapatilan if k["yer"] == "alım" and not k["alim_fiyati_var"]})
        mesaj = "eksiye dönen kalemlerde kapanışı sıfıra getiren miktar eklendi"
        mesaj += (f"; açılış stoğuna: {ad('açılış')}" if ad("açılış") else "")
        mesaj += (f"; alıma (açılışta birim maliyeti yok): {ad('alım')}" if ad("alım") else "")
        mesaj += (f". Alım fiyatı da olmayan kalem (eklenen miktar maliyetsiz girer): {', '.join(fiyatsiz)}" if fiyatsiz else "")
        sonuc.setdefault("issues", []).append(Issue(WARNING, "stok_eksi_kapatildi", mesaj, ay_cevir.STOK_SAYFASI,
                                                    {"kalemler": kapatilan, "ekleme_oncesi_pl": ilk_pl}))
    return sonuc


def calistir(aylik_model_xlsb, yil, ay, tarif_yolu, raw: dict, stok_raporlari: list, ek_girdiler: list, klasor,
             log=print, hazir_xlsx=None, star_sonuc=None, surum=None, ara_kaliplar=None, model_alt_adi=None,
             on_bulgular=None):
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    hbul = list(on_bulgular or [])                       # koşudan önceki adımların bulguları (ör. yıllık tarif öğrenme)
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
    if ara_kaliplar and any(ara_kaliplar.values()):      # ara dosyalar: ekibin son dosyası kalıp, yeni girdilerle (çıktı)
        bul += ara_dosyalari(ara_kaliplar, raw, klasor, yil, ay, tarif, out, tarif_yolu, model_alt_adi, log)
        log(f"ara dosyalar: {time.time() - t0:.0f} sn")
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
                                 + yil_kalibi.bos_hedefleri_bagla(s, tarif, out)
                                 + ay_cevir.uygula(s, aylik_model, yil, ay, raporlar, ay_kol)
                                 + stok_grup.uygula(s, aylik_model, raporlar)
                                 + (star_pay.uygula(s, aylik_model, ay_kol, yil, ay, star_s) if ay_kol else [])
                                 + ay_cevir.miktar_ekle(s, ekler))

    sonuc = eksi_stok_kapat(kos_bir, ekler, log)
    sonuc["issues"] = bul + sonuc.get("issues", [])
    if sonuc.get("hesapci") is not None:                 # pano: STAR iskeleti, modelin kendi başlıklarıyla
        from ..outputs import pano_motor
        girdiler = [{"ad": Path(p).name} for p in [*filter(None, raw.values()), *stok_raporlari, *ek_girdiler,
                                                   *([star_sonuc] if star_sonuc else [])]]
        yol, hata = pano_motor.uret(sonuc, yil, ay, surum or klasor.name, klasor, issues=sonuc["issues"],
                                    girdiler=girdiler,
                                    onceki_panolar=sorted((klasor / "onceki").glob("*.html")))
        if yol is None:
            from ..common import WARNING, Issue
            sonuc["issues"].append(Issue(WARNING, "pano_uretilmedi", f"Pano üretilmedi: {hata}"))
        else:
            log(f"yazıldı: {yol}")
    pl_xlsx(sonuc.get("lines", []), klasor / "PL.xlsx", yil, ay)
    (klasor / "pl.json").write_text(json.dumps(sonuc.get("lines", []), ensure_ascii=False, default=str), encoding="utf-8")
    (klasor / "bulgular.json").write_text(json.dumps([vars(i) for i in sonuc["issues"]], ensure_ascii=False,
                                                     default=str, indent=1), encoding="utf-8")
    sorulari_yaz(klasor)
    paket = paketle(klasor)
    log(f"yazıldı: {paket}")
    log(f"bitti: {time.time() - t0:.0f} sn")
    return sonuc


def ara_dosyalari(kaliplar: dict, raw: dict, klasor, yil, ay, tarif: dict, tarif_out: dict, tarif_yolu, model_alt_adi=None,
                  log=print) -> list:
    """Dört ara dosyayı koşu klasörünün `ara/` altına üretir; Model Alt'ın iki yolunu karşılaştırır. Bulgular döner.
    Üretim hatası koşuyu durdurmaz (ara dosyalar çıktıdır; koşu tarif yolunu kullanır): Blocker'lar Warning'e iner."""
    from ..ara import uret as ara
    from ..common import INFO, WARNING, Issue
    kur = [Path(tarif_yolu).with_name("model_alt_kurallar.yaml"), Path(tarif_yolu).with_name("ara_kurallar.yaml")]
    try:
        yollar, ozetler, bul, bellek = ara.uret(kaliplar, raw, Path(klasor) / "ara", yil, ay, kur,
                                                {"model_alt": model_alt_adi} if model_alt_adi else None)
    except Exception as e:                           # çıktı üretimi koşuyu düşürmez; sessiz de geçmez
        return [Issue(WARNING, "ara_uretilemedi", f"ara dosyalar üretilemedi: {type(e).__name__}")]
    for i in bul:
        if i.severity == BLOCKER:
            i.severity = WARNING
    for rol, o in ozetler.items():
        bul.append(Issue(INFO, "ara_uretildi", f"{rol}: {o['formul']} formül yeniden hesaplandı; kalıptaki değerle aynı {o['ayni']}, "
                         f"değişen {len(o['degisen'])}, hesaplanamayan {o['hesaplanamayan']}, kural {o['kural']}",
                         yollar[rol].name, {"degisen": [f"{s}!{c}" for s, c in o["degisen"]][:200]}))
    if "model_alt" in bellek:
        bul += ara.capraz(tarif, tarif_out, bellek["model_alt"].d)
    return bul


def sorulari_yaz(klasor) -> Path | None:
    """Reponun açık sorularını koşu klasörüne Excel olarak yazar (paket için)."""
    md = Path(__file__).resolve().parents[2] / "ACIK_SORULAR.md"
    if not md.exists():
        return None
    from ..outputs import sorular
    hedef = Path(klasor) / "Sorular.xlsx"
    sorular.yaz(md, hedef)
    return hedef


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


PAKET_DOSYALARI = ("pano.html", "PL.xlsx", "Sorular.xlsx", "Model Alt (uretilen).xlsx", "bulgular.json", "ozet.json")
PAKET_KLASORLERI = ("ara",)                 # üretilen ara dosyalar (Forecast, Hammadde Planı, Üretim Planı, Model Alt)


def paketle(klasor) -> Path:
    """Koşu çıktılarını tek zip'e koyar (_runs/ altında kalır, repoya girmez)."""
    import zipfile
    klasor = Path(klasor)
    zp = klasor / f"{klasor.name}.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for ad in PAKET_DOSYALARI:
            if (klasor / ad).exists():
                z.write(klasor / ad, ad)
        for alt in PAKET_KLASORLERI:
            for f in sorted((klasor / alt).glob("*.xlsx")) if (klasor / alt).is_dir() else []:
                z.write(f, f"{alt}/{f.name}")
    return zp


def main(argv=None):
    ap = argparse.ArgumentParser(description="Aylık kalıpla haftalık koşu")
    ap.add_argument("--aylik-model", required=True, help="aylık n+m model (.xlsb)")
    ap.add_argument("--hazir-xlsx", help="daha önce hazırlanmış .xlsx kopyası (çeviriyi atlamak için)")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--tarif", default="config/model_alt_tarif.json")
    ap.add_argument("--onceki-pano", action="append", default=[], help="önceki haftanın pano.html'i (yalnız kıyas)")
    ap.add_argument("--girdi-klasoru", help="haftanın girdi klasörü; içindeki bütün Excel'ler teslim zip'ine girer")
    for k in ("forecast-raw", "hammadde-raw", "uretim-raw", "gaz", "forecast-aylik-raw", "star-model"):
        ap.add_argument("--" + k)
    ap.add_argument("--star-sonuc", help="koşu periyodunun STAR Financial Results dosyası (özkaynak payı)")
    ap.add_argument("--stok-raporu", action="append", default=[])
    ap.add_argument("--girdi", action="append", default=[], help="motora verilecek ek girdi dosyası")
    ap.add_argument("--klasor", required=True)
    ap.add_argument("--version", help="periyot ve versiyon (pano etiketi)")
    for k in ("kalip-forecast", "kalip-hammadde", "kalip-uretim", "kalip-model-alt"):
        ap.add_argument("--" + k, help="ara dosya kalıbı (ekibin son ara dosyası); verilirse ara dosyalar üretilir")
    ap.add_argument("--model-alt-adi", help="üretilen Model Alt dosyasının adı (verilmezse kalıbın adı)")
    for k in ("yillik-model-alt", "yillik-forecast", "yillik-hammadde", "yillik-uretim"):
        ap.add_argument("--" + k, help="yıllık (bütçe) dosya; dördü de verilirse koşu ayının tarifi bunlardan öğrenilir")
    ap.add_argument("--gaz-ayi", help="gaz / elektrik fiyatının okunacağı ay (YYYY-AA); verilmezse koşu ayı")
    ap.add_argument("--baska-ay-duzelt", action="store_true",
                    help="yıllık Model Alt'ta başka ayın kolonunu okuyan koşu ayı hücrelerini koşu ayına çevir (kullanıcı kararıyla)")
    ap.add_argument("--paket-ek", action="append", default=[], help="teslim zip'inin _girdiler/ klasörüne eklenecek dosya")
    a = ap.parse_args(argv)
    for n, p in enumerate(a.onceki_pano, 1):             # calistir() kıyas panolarını <koşu>/onceki/ altından okur
        hedef = Path(a.klasor) / "onceki" / f"{n}.html"
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_bytes(Path(p).read_bytes())
    raw = {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw, "gaz": a.gaz,
           "forecast_aylik": a.forecast_aylik_raw, "star": a.star_model}
    on_bulgular, yillik = [], [a.yillik_model_alt, a.yillik_forecast, a.yillik_hammadde, a.yillik_uretim]
    if all(yillik):                                      # yıllık dosyalardan koşu ayının tarifi (24.12.2026)
        from ..model_alt import haftalik_baglama
        fiyat_ayi = tuple(int(x) for x in a.gaz_ayi.split("-")) if a.gaz_ayi else None
        tarif, on_bulgular = haftalik_baglama.yillik_tarif(
            a.yillik_model_alt, {"forecast": a.yillik_forecast, "hammadde": a.yillik_hammadde, "uretim": a.yillik_uretim},
            raw, a.year, a.month, fiyat_ayi, a.tarif, a.baska_ay_duzelt)
        Path(a.klasor).mkdir(parents=True, exist_ok=True)
        a.tarif = str(Path(a.klasor) / f"tarif_{a.year}-{a.month:02d}.json")
        Path(a.tarif).write_text(json.dumps(tarif, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"tarif öğrenildi: {a.tarif}", flush=True)
    elif any(yillik):
        ap.error("yıllık dosyaların dördü birlikte verilmelidir")
    s = calistir(a.aylik_model, a.year, a.month, a.tarif, raw, a.stok_raporu, a.girdi, a.klasor,
                 log=lambda m: print(m, flush=True), hazir_xlsx=a.hazir_xlsx, star_sonuc=a.star_sonuc, surum=a.version,
                 ara_kaliplar={"forecast": a.kalip_forecast, "hammadde": a.kalip_hammadde, "uretim": a.kalip_uretim,
                               "model_alt": a.kalip_model_alt}, model_alt_adi=a.model_alt_adi, on_bulgular=on_bulgular)
    for i in s["issues"]:
        print(f"{i.severity:8} {i.code}: {i.message}" + (f" [{i.location[:300]}]" if getattr(i, 'location', None) else ""))
    print("P&L satırı:", len(s.get("lines", [])))
    zp = Path(a.klasor) / f"{Path(a.klasor).name}.zip"
    if s.get("lines") and zp.exists():                   # taşıma paketi: haftanın girdileri zip'te (17.12.2026)
        from ..tasima import pakete_ekle
        n = pakete_ekle(zp, [a.aylik_model, *raw.values(), *a.stok_raporu, *a.girdi, a.star_sonuc, *yillik, *a.paket_ek],
                        a.girdi_klasoru)
        print(f"teslim zip'ine {len(n)} girdi dosyası kondu")
    return 1 if any(i.severity == BLOCKER for i in s["issues"]) else 0


if __name__ == "__main__":
    sys.exit(main())

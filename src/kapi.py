"""Bağımsızlık kapısı – "modelsiz" sonucun TEK tanımı (K-G7, gece otomasyonu 06–07.12.2026, üç katılımcı uzlaşısı, geçici).

İki bölüm (STAR Tur 3):
- **Hazırlık (yalnız model varken ölçülebilir):** modelin hedef satırlarının her yaprağı izinli bir kaynağa eşlendi mi.
  Model gidince son ölçüm donar; ölçüm tarihi ve model dosyasıyla raporlanır. `hazirlik(...)`.
- **Temiz koşu (model yokken de geçerli olan tek bölüm):** kendi kodumuzun ürettiği her değer kaynağını taşır (girdi rolü,
  sözleşme, hesaplandı); kaynağı olmayan, model hücresinden okunan ya da varsayılana düşen değer sayısı sıfır; açılan dosyalarda
  yasak rol yok. `temiz_kosu(...)`.
"Modelsiz" = temiz koşu kapalı (açık değer 0, yasak dosya yok). Hazırlık ilerleme ölçüsüdür. Pano ve kanıt komutu bu
modülün sonucunu okur; başka "modelsiz" tanımı yazılmaz.
"""
from __future__ import annotations

import datetime as dt
from collections import Counter

YASAK_ROLLER = {"ana_model", "financial_results"}
# hazırlıkta çözümlü sayılan yaprak sınıfları (envanter.py)
COZUMLU = {"girdi", "etiket", "bos_aralik"}
# "girdi" yaprağı ancak kaynağının türü izinliyse çözümlü (STAR Tur 3): Model Alt içinde elle / boş kaynak açık kalır
# (Model Alt'ı "onaylı teslim değeri" saymak ayrı karardır; verilene kadar açık ve sayılı).
GIRDI_ACIK_KAYNAK = {"elle": "girdi_kaynagi_elle", "bos": "girdi_kaynagi_bos", "paket_disi": "girdi_kaynagi_paket_disi"}
ACIK = {"elle", "gerceklesen", "formul_sabiti", "karma", "paket_disi", "bos_tek", "model_hucresi"} | set(GIRDI_ACIK_KAYNAK.values())
# temiz koşuda kendi kodumuzun değer kaynak sınıfları
TEMIZ_COZUMLU = {"girdi", "sozlesme", "hesaplandi"}


def anahtar(y: dict) -> tuple:
    """Sözleşme anahtarı: sayfa rolü + satır etiketi (model gidince hücre adresi anlamsız; adres yalnız kanıt notu)."""
    return (y.get("sayfa", ""), y.get("etiket", ""))


def sozlesme_gecerli(s: dict, year: int, month: int) -> bool:
    """Sözleşme kaydı koşu ayını kapsıyor ve zorunlu alanları (kaynak, sahip, dönem) dolu mu (K-G2)."""
    if not all(s.get(k) for k in ("kaynak", "sahip", "donem_bas", "donem_son")):
        return False
    ay = f"{year}-{month:02d}"
    return str(s["donem_bas"]) <= ay <= str(s["donem_son"])


def hazirlik(hedefler: dict[str, list[dict]], sozlesmeler: dict | None = None, year: int | None = None,
             month: int | None = None, model: str = "") -> dict:
    """hedefler: hedef satır → yaprak listesi (envanter kayıtları). sozlesmeler: anahtar → sözleşme kaydı (geçerlisi çözümlü).
    Döner: hedef satır başına açık / çözümlü sayımı ve sınıflar; ölçüm zamanı ve model."""
    sozlesmeler = sozlesmeler or {}
    out = {}
    for ad, yapraklar in hedefler.items():
        sinif, acik, cozumlu = Counter(), 0, 0
        for y in yapraklar:
            s = y["sinif"]
            if s == "girdi" and y.get("kaynak_turu") in GIRDI_ACIK_KAYNAK:
                s = GIRDI_ACIK_KAYNAK[y["kaynak_turu"]]
            soz = sozlesmeler.get(anahtar(y))
            if s in COZUMLU or (soz is not None and year and sozlesme_gecerli(soz, year, month)):
                cozumlu += 1
            else:
                acik += 1
                sinif[s if s in ACIK else f"bilinmeyen:{s}"] += 1     # yeni sınıf sessizce çözümlü sayılmaz
        out[ad] = {"acik": acik, "cozumlu": cozumlu, "siniflar": dict(sinif)}
    acik_hedef = sum(1 for v in out.values() if v["acik"])
    return {"tur": "hazirlik", "olcum": dt.datetime.now().isoformat(timespec="seconds"), "model": model,
            "hedefler": out, "acik_hedef": acik_hedef, "kapali_hedef": len(out) - acik_hedef,
            "hazir": acik_hedef == 0 and bool(out)}


def temiz_kosu(acilan: list[tuple[str, str]], degerler: Counter | dict) -> dict:
    """acilan: dosya açan katmanın kaydı (rol, dosya adı). degerler: kendi kodumuzun ürettiği değerlerin kaynak sınıfı sayımı
    (ör. {"girdi": n, "sozlesme": n, "hesaplandi": n, "model_hucresi": n, "varsayilan": n}).
    modelsiz = yasak dosya yok ve izinli olmayan kaynaktan değer yok (ve en az bir değer var)."""
    yasak = sorted(f"{r}: {d}" for r, d in acilan if r in YASAK_ROLLER)
    acik = {k: v for k, v in dict(degerler).items() if k not in TEMIZ_COZUMLU and v}
    toplam = sum(dict(degerler).values())
    return {"tur": "temiz_kosu", "yasak_dosyalar": yasak, "acik_degerler": acik,
            "modelsiz": not yasak and not acik and toplam > 0}


def satir_zincirleri(ma: dict, satirlar: list[str] | None = None, pl_sheet: str = "M-PL") -> dict[str, tuple[set, set]]:
    """Her P&L satırı için (zincir, tek hücre okunanlar). satirlar verilmezse Motor A'nın bütün P&L satırları."""
    from .engine_a import etki
    out = {}
    for l in ma.get("lines", []):
        if satirlar is not None and l["label"] not in satirlar:
            continue
        tek: set = set()
        z = etki.ebitda_zinciri(ma, etiket=l["label"], pl_sheet=pl_sheet, tek=tek)
        if z is not None:
            out[l["label"]] = (z, tek)
    return out

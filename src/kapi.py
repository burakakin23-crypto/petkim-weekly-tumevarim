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
import re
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
    """Sözleşme anahtarı: sayfa rolü + blok başlığı + satır etiketi (model gidince hücre adresi anlamsız; adres yalnız kanıt notu).
    Etiketi boş yaprak hiçbir sözleşmeyle eşleşmez (None)."""
    if not (y.get("etiket") or "").strip():
        return None
    return (y.get("sayfa", ""), y.get("blok", ""), y.get("etiket", ""))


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
    # aynı anahtar birden çok farklı satıra düşüyorsa belirsiz: hiçbirini kapatmaz (STAR Tur 4)
    satirlar: dict = {}
    for yapraklar in hedefler.values():
        for y in yapraklar:
            k = anahtar(y)
            if k is not None:
                satirlar.setdefault(k, set()).add((y.get("sayfa"), re.sub(r"^[A-Z]+", "", y.get("hucre", ""))))
    belirsiz = {k for k, v in satirlar.items() if len(v) > 1}
    out = {}
    for ad, yapraklar in hedefler.items():
        sinif, acik, cozumlu = Counter(), 0, 0
        for y in yapraklar:
            s = y["sinif"]
            if s == "girdi" and y.get("kaynak_turu") in GIRDI_ACIK_KAYNAK:
                s = GIRDI_ACIK_KAYNAK[y["kaynak_turu"]]
            k = anahtar(y)
            soz = sozlesmeler.get(k) if k is not None and k not in belirsiz else None
            if s in COZUMLU or (soz is not None and year and sozlesme_gecerli(soz, year, month)):
                cozumlu += 1
            else:
                acik += 1
                sinif[s if s in ACIK else f"bilinmeyen:{s}"] += 1     # yeni sınıf sessizce çözümlü sayılmaz
        out[ad] = {"acik": acik, "cozumlu": cozumlu, "siniflar": dict(sinif)}
    acik_hedef = sum(1 for v in out.values() if v["acik"])
    return {"tur": "hazirlik", "olcum": dt.datetime.now().isoformat(timespec="seconds"), "model": model,
            "hedefler": out, "acik_hedef": acik_hedef, "kapali_hedef": len(out) - acik_hedef,
            # alan adı ölçtüğü şeyi söyler: "modelin izlenen yaprakları bir kaynağa eşlendi" – modelsiz / go-live hazırlığı değil
            "yapraklar_eslendi": acik_hedef == 0 and bool(out)}


def deger_tarafi(degerler: Counter | dict) -> dict:
    """Temiz koşunun DEĞER tarafı: izinli olmayan kaynaktan (model hücresi, varsayılan, belirsiz ...) gelen değer sayımı.
    `temiz_kosu` bunu kullanır; elle zincirin değer ölçüsü de bunu çağırır (tek tanım)."""
    acik = {k: v for k, v in dict(degerler).items() if k not in TEMIZ_COZUMLU and v}
    return {"acik_degerler": acik, "temiz": not acik and sum(dict(degerler).values()) > 0}


def temiz_kosu(acilan: list[tuple[str, str]] | None, degerler: Counter | dict, izinli: set | None = None,
               kapsam: list[str] | None = None, tam_hedef: list[str] | None = None) -> dict:
    """acilan: dosya erişim kaydından (src/erisim.py) (rol, dosya adı) listesi; None = erişim kaydı yok.
    degerler: kendi kodumuzun ürettiği değerlerin kaynak sınıfı sayımı
    (ör. {"girdi": n, "sozlesme": n, "hesaplandi": n, "model_hucresi": n, "varsayilan": n}).
    izinli: izinli girdi rolleri – ZORUNLU (K-G10): rolü bu kümede olmayan her açılan dosya (bilinmeyen '?' dahil) kapıyı
    kapatır; liste verilmezse modelsiz "hayır" döner (izin_listesi: yok).
    kapsam: değer sayımının ait olduğu hedef satırlar; tam_hedef: koşunun bütün hedef satırları. "modelsiz" yalnız kapsam tam hedef
    listesini kapsıyorsa döner; kısmi kapsamda sonuç "blok_temiz" alanındadır (STAR Tur 8: bir bloğun sonucu koşunun sonucu sanılmasın).
    Boş erişim kaydı ("var" ama hiç dosya yok) kaydın çalışmadığı demektir ve kapıyı kapatır.
    modelsiz = erişim kaydı var ve boş değil, izin listesi var, izinsiz / yasak dosya açılmadı, değer tarafı temiz, kapsam tam."""
    if acilan is None:
        izinsiz = []
    elif izinli is not None:
        izinsiz = sorted(f"{r}: {d}" for r, d in acilan if r not in izinli or r in YASAK_ROLLER)
    else:
        izinsiz = sorted(f"{r}: {d}" for r, d in acilan if r in YASAK_ROLLER or r == "?")
    dt_ = deger_tarafi(degerler)
    kayit = "yok" if acilan is None else ("bos" if not acilan else "var")
    temiz = kayit == "var" and izinli is not None and not izinsiz and dt_["temiz"]
    tam = bool(kapsam) and bool(tam_hedef) and set(tam_hedef) <= set(kapsam)
    return {"tur": "temiz_kosu", "erisim_kaydi": kayit, "izin_listesi": "var" if izinli is not None else "yok",
            "yasak_dosyalar": izinsiz, "acik_degerler": dt_["acik_degerler"], "kapsam": list(kapsam or []),
            "kapsam_tam": tam, "blok_temiz": temiz, "modelsiz": temiz and tam}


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

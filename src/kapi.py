"""Bağımsızlık kapısı – "modelsiz" sonucun TEK tanımı (K-G7, gece otomasyonu 06–07.12.2026, üç katılımcı uzlaşısı, geçici).

Bir koşu "modelsiz" sayılır ancak ve ancak:
1. koşunun açtığı dosyalar arasında yasak referans rolü yoktur (haftalık ana model, Financial Results), ve
2. her hedef satırın (P&L satırları, EBITDA, result satırları) bütün yaprakları çözümlenmiştir: her yaprak izinli bir girdi
   rolünden, etiketle ya da kaynak sözleşmesiyle gelir. Çözümlenmemiş sınıflar aşağıda.
Kapı ikilidir; ilerleme için hedef satır başına açık yaprak sayımı da raporlanır. Pano ve kanıt komutu bu fonksiyonun
sonucunu okur; başka "modelsiz" tanımı yazılmaz.
"""
from __future__ import annotations

from collections import Counter

YASAK_ROLLER = {"ana_model", "financial_results"}
# çözümlenmiş sayılan yaprak sınıfları (envanter.py): izinli girdiden, metin anahtarı, yapısal boşluk
COZUMLU = {"girdi", "etiket", "bos_aralik"}
# kaynak sözleşmesi gelene kadar açık: elle, gerçekleşen, formül sabiti (iş sabiti adayı), karma, paket dışı, tek boş
ACIK = {"elle", "gerceklesen", "formul_sabiti", "karma", "paket_disi", "bos_tek", "model_hucresi"}


def kapi(acilan: list[tuple[str, str]], hedefler: dict[str, list[dict]], sozlesmeli: set | None = None) -> dict:
    """acilan: koşunun açtığı (rol, dosya adı) listesi. hedefler: hedef satır → yaprak listesi (envanter kayıtları;
    'sinif', 'sayfa', 'hucre'). sozlesmeli: kaynak sözleşmesiyle çözümlenmiş (sayfa, hücre) kümesi (parametre şablonu,
    aylık model eşlemesi). Döner: {"modelsiz": bool, "yasak_dosyalar": [...], "hedefler": {satır: {"acik": n, "cozumlu": n,
    "siniflar": {...}}}, "acik_hedef": n, "kapali_hedef": n}."""
    sozlesmeli = sozlesmeli or set()
    yasak = sorted(f"{r}: {d}" for r, d in acilan if r in YASAK_ROLLER)
    out = {}
    for ad, yapraklar in hedefler.items():
        sinif = Counter()
        acik = cozumlu = 0
        for y in yapraklar:
            s = y["sinif"]
            if s in COZUMLU or (y.get("sayfa"), y.get("hucre")) in sozlesmeli:
                cozumlu += 1
            elif s in ACIK:
                acik += 1
                sinif[s] += 1
            else:
                acik += 1
                sinif[f"bilinmeyen:{s}"] += 1     # yeni sınıf sessizce çözümlü sayılmaz
        out[ad] = {"acik": acik, "cozumlu": cozumlu, "siniflar": dict(sinif)}
    acik_hedef = sum(1 for v in out.values() if v["acik"])
    return {"modelsiz": not yasak and acik_hedef == 0 and bool(hedefler), "yasak_dosyalar": yasak, "hedefler": out,
            "acik_hedef": acik_hedef, "kapali_hedef": len(out) - acik_hedef}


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

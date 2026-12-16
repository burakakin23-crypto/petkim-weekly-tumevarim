"""Panonun üst bloğunun verisi: başlık, akış şeridi, açık sorular kutusu, bulgu sayaçları.

Yalnız veri üretir (saf sözlük); HTML bu modülde yazılmaz. Rakam içermez: girdisi bulgu kodları, koşu kimliği ve
`ACIK_SORULAR.md` metnidir. Akış şeridi yalnız koşuda gerçekten çalışan adımları gösterir; kurulmamış parça gri kutu
olarak değil, açık "kurulmadı" çipi olarak yazılır (ortak gece oturumu, STAR ve iş arkadaşının Petkim çözümünden ders).
Henüz panoya bağlı değildir.
"""
from __future__ import annotations

import re
from collections import Counter

from ..common import BLOCKER, WARNING

TAMAM, UYARI, HATA, KURULMADI, BILINMIYOR = "tamam", "uyari", "hata", "kurulmadi", "bilinmiyor"

# Kurulmamış parçalar: kod → pano çipi. Parça kurulunca listeden çıkar ve akışa adım olarak eklenir.
KURULMAYANLAR = {"motor_b": "Motor B kurulmadı", "hakem": "Hakem kurulmadı"}

_ONAY = {"intake_onayi": (TAMAM, "girdiler onaylı"),
         "intake_onayi_yok": (HATA, "onay kaydı yok"),
         "intake_onayi_farkli": (HATA, "girdiler onaylanandan farklı")}
_SATIR = re.compile(r"^\|\s*(\d+)\s*\|(.*)\|\s*$")
_TARIH = re.compile(r"(\d{2})\.(\d{2})\.(\d{4})")


def _kod(i):
    return i.code if hasattr(i, "code") else i.get("code")


def _siddet(i):
    return i.severity if hasattr(i, "severity") else i.get("severity")


def onay_durumu(issues) -> tuple[str, str]:
    """Bulgulardan onay durumu. Onay kodu hiç yoksa 'bilinmiyor': koşu yolu onay kontrolü yapmamış demektir;
    'onaylı' sayılmaz."""
    for i in issues:
        if _kod(i) in _ONAY:
            return _ONAY[_kod(i)]
    return BILINMIYOR, "bu koşu yolunda onay kontrolü yapılmadı"


def _adim(ad, issues, onekler, tamam_notu):
    ilgili = [i for i in issues if any(str(_kod(i)).startswith(o) for o in onekler)]
    if any(_siddet(i) == BLOCKER for i in ilgili):
        return {"ad": ad, "durum": HATA, "not": ", ".join(sorted({_kod(i) for i in ilgili if _siddet(i) == BLOCKER}))}
    if any(_siddet(i) == WARNING for i in ilgili):
        return {"ad": ad, "durum": UYARI, "not": ", ".join(sorted({_kod(i) for i in ilgili if _siddet(i) == WARNING}))}
    return {"ad": ad, "durum": TAMAM, "not": tamam_notu}


def akis(issues, pl_satiri: int, bagimsiz_not: bool = False) -> list[dict]:
    """Akış şeridi. Koşu P&L üretmediyse sonraki adımlar 'tamam' gösterilmez."""
    durum, notu = onay_durumu(issues)
    adimlar = [{"ad": "Onay", "durum": durum, "not": notu},
               _adim("Model Alt üretimi", issues, ("model_alt_", "tarif_"), "ham dosyalardan üretildi")]
    if pl_satiri <= 0:
        adimlar.append({"ad": "Koşu", "durum": HATA, "not": "P&L üretilmedi"})
        adimlar.append({"ad": "Stok kontrolü", "durum": BILINMIYOR, "not": "koşu tamamlanmadı"})
    else:
        adimlar.append(_adim("Koşu", issues, ("py_", "hata_hucresi"), "P&L üretildi"))
        stok = _adim("Stok kontrolü", issues, ("stok_",), "eksiye dönen kalem yok")
        if not any(str(_kod(i)).startswith("stok_") for i in issues):
            stok = {"ad": "Stok kontrolü", "durum": BILINMIYOR, "not": "kontrol bulgu yazmadı"}
        adimlar.append(stok)
    adimlar.append({"ad": "Bağımsız not", "durum": TAMAM if bagimsiz_not else KURULMADI,
                    "not": "not pakette" if bagimsiz_not else "bu koşuda çağrılmadı"})
    adimlar += [{"ad": k, "durum": KURULMADI, "not": v} for k, v in KURULMAYANLAR.items()]
    return adimlar


def acik_sorular(md_metni: str) -> dict:
    """`ACIK_SORULAR.md` tablosundan: etiket bazında açık soru sayısı, en eski açılış tarihi, numaralar."""
    kutu: dict[str, dict] = {}
    for satir in md_metni.splitlines():
        m = _SATIR.match(satir)
        if not m:
            continue
        hucreler = [h.strip() for h in m.group(2).split("|")]
        if len(hucreler) < 2:
            continue
        etiket_h = hucreler[1]
        sahipler = []
        if "[Kullanıcı]" in etiket_h:
            sahipler.append("Kullanıcı")
        if "Petkim ekibine" in etiket_h:
            ekip = re.search(r"\(([^)]+)\)", etiket_h)
            adlar = [a.strip() for a in ekip.group(1).split(",") if a.strip()] if ekip else []
            sahipler += [f"Petkim ekibi – {a}" for a in adlar] or ["Petkim ekibi"]     # iki ekipli soru ikisinde de sayılır
        tarih = _TARIH.search(hucreler[-1])
        anahtar = tarih and (tarih.group(3), tarih.group(2), tarih.group(1))
        for s in sahipler or ["Etiketsiz"]:
            k = kutu.setdefault(s, {"sahip": s, "acik": 0, "en_eski": None, "numaralar": []})
            k["acik"] += 1
            k["numaralar"].append(int(m.group(1)))
            if anahtar and (k["en_eski"] is None or anahtar < k["en_eski"]):
                k["en_eski"] = anahtar
    satirlar = sorted(kutu.values(), key=lambda k: (-k["acik"], k["sahip"]))
    for k in satirlar:
        k["en_eski"] = ".".join(reversed(k["en_eski"])) if k["en_eski"] else None
    return {"toplam": len({n for k in satirlar for n in k["numaralar"]}), "sahipler": satirlar}


def ust_blok(yil: int, ay: int, surum: str, kosu: str, aylik_model: str, issues, pl_satiri: int,
             acik_sorular_md: str = "", bagimsiz_not: bool = False, deneme: bool = False, zaman: str = "") -> dict:
    sayac = Counter(_siddet(i) for i in issues)
    durum, notu = onay_durumu(issues)
    return {
        "baslik": {"ay": f"{yil}-{ay:02d}", "surum": surum, "kosu": kosu, "aylik_model": aylik_model, "zaman": zaman,
                   "onay": durum, "onay_notu": notu},
        "deneme": bool(deneme),
        "akis": akis(issues, pl_satiri, bagimsiz_not),
        "sorular": acik_sorular(acik_sorular_md),
        "bulgular": {"Blocker": sayac.get("Blocker", 0), "Warning": sayac.get("Warning", 0), "Info": sayac.get("Info", 0)},
    }

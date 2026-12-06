"""Result satır sözleşmesi (K-G8, gece otomasyonu 06–07.12.2026, üç katılımcı uzlaşısı, geçici).

Financial Results gelmediğinde result satırlarının nasıl kurulacağını bugünkü FR formüllerinden kodla çıkarır:
satır → terimler (işaret, kaynak rolü, başvuru metni). Değer taşımaz (rakam repoya ve sözleşme özetine girmez); tam metin
yalnız koşu klasöründe / _staging'de durur, çünkü elle terimler sayı içerebilir.

Kaynak rolleri:
- model:            haftalık ana modelin P&L hücresi → kendi P&L hesabımızın aynı satırıyla değiştirilecek (P&L kapısına bağlı)
- kaynak_pakette:   bağlı dosyanın sayfaları paketteki bir dosyanın sayfalarıyla eşleşiyor (içerikten)
- kaynak_paket_disi: bağlı dosya pakette yok → modelsiz dönemde girdi olarak gelmeli (Blocker adayı)
- kaynak_belirsiz:  bağlı dosya içerikten tek bir paket dosyasına eşlenemiyor (genel sayfa adları ya da birden çok aday)
- elle_terim:       FR'nin kendi içinde yazılmış sayı ya da kendi hücresi → kaynağı ekipten istenir
"""
from __future__ import annotations

import re

from .bridge import MODEL


def _kaynak_rolu(src: str, ext_no: list[int], ext_sheets: dict, paket_sayfalari: dict[str, set]) -> tuple[str, str]:
    if src == MODEL:
        return "model", ""
    if src == "sabit" or src.startswith("Result dosyası"):
        return "elle_terim", ""
    for n in ext_no:
        hedef = set(ext_sheets.get(n, []))
        if hedef and all(re.fullmatch(r"(?i)(sheet|sayfa)\d*", x.strip()) for x in hedef):
            return "kaynak_belirsiz", src          # yalnız genel sayfa adları: içerikten eşlenemez (sessiz eşleşme yok)
        aday = [ad for ad, sayfalar in paket_sayfalari.items() if hedef and hedef <= sayfalar]
        if len(aday) == 1:
            return "kaynak_pakette", aday[0]
        if len(aday) > 1:
            return "kaynak_belirsiz", src
    return "kaynak_paket_disi", src


def sozlesme(kopru: dict, ext_sheets: dict, paket_sayfalari: dict[str, set]) -> list[dict]:
    """kopru: bridge.build çıktısı; ext_sheets: result dosyasının bağlı kitap → sayfalar; paket_sayfalari: paket dosyası → sayfalar."""
    out = []
    for l in kopru.get("lines", []):
        terimler = []
        for t in l["terms"]:
            nos = [int(n) for n in re.findall(r"\[(\d+)\]", t["text"])]
            rol, eslesen = _kaynak_rolu(t["source"], nos, ext_sheets, paket_sayfalari)
            terimler.append({"isaret": t.get("sign", 1),
                             "kaynak": t["source"], "rol": rol, "paket_dosyasi": eslesen, "metin": t["text"]})
        out.append({"satir": l["label"], "hucre": l["ref"], "terimler": terimler})
    return out


def kapi_yapraklari(soz: list[dict]) -> dict[str, list[dict]]:
    """Kapı için result hedefleri: model terimi P&L kapısına bağlıdır ('model_hucresi' sınıfı – kendi P&L'imiz bağlanınca
    çözülür); paketteki kaynak 'girdi'; paket dışı kaynak 'paket_disi'; elle terim 'elle'."""
    sinif = {"model": "model_hucresi", "kaynak_pakette": "girdi", "kaynak_paket_disi": "paket_disi",
             "kaynak_belirsiz": "paket_disi", "elle_terim": "elle"}
    return {f"Result: {s['satir']}": [{"sinif": sinif[t["rol"]], "sayfa": "result", "hucre": f"{s['hucre']}#{i}"}
                                      for i, t in enumerate(s["terimler"])] for s in soz}


def ozet(soz: list[dict]) -> dict:
    """Rakamsız özet: rol başına terim sayısı ve paket dışı kaynak adları."""
    from collections import Counter
    return {"satir": len(soz), "rol": dict(Counter(t["rol"] for s in soz for t in s["terimler"])),
            "paket_disi_kaynaklar": sorted({t["kaynak"] for s in soz for t in s["terimler"]
                                            if t["rol"] in ("kaynak_paket_disi", "kaynak_belirsiz")})}


def imza(sayfalar) -> str:
    """Kaynak kitabın içerik imzası: sayfa adlarının sıralı listesinin özeti, yalnız harflerle (sayfa adları tarih / sayı
    taşıyabildiği için ad listesinin kendisi ayar dosyasına yazılmaz)."""
    import hashlib
    h = hashlib.sha256("\n".join(sorted(sayfalar)).encode("utf-8")).hexdigest()[:12]
    return "".join("abcdefghijklmnop"[int(c, 16)] for c in h)


KALICI_ROL = {"model": "model", "kaynak_pakette": "duzeltme_kaynagi", "kaynak_paket_disi": "duzeltme_kaynagi",
              "kaynak_belirsiz": "duzeltme_kaynagi", "elle_terim": "elle_terim"}


def kayit_yapisi(soz: list[dict], pl_etiketi=None, ext_sheets: dict | None = None) -> list[dict]:
    """Sürümlü ayar dosyasına yazılacak rakamsız yapı (STAR Tur 4): satır etiketi → terimler (işaret, kalıcı rol, kaynak
    kitabın içerik imzası = sayfa adları, kaynak sayfa, model teriminin P&L satır etiketi). Dönemli dosya adı ve "pakette
    var mı" bilgisi yazılmaz (bunlar koşunun bulgusudur). Elle terimlerin metni (sayı taşıyabilir) yazılmaz.
    pl_etiketi(sayfa, satır) → etiket; ext_sheets: result dosyasının bağlı kitap no → sayfa adları."""
    out = []
    for s in soz:
        terimler = []
        for t in s["terimler"]:
            m = re.search(r"\[(\d+)\](?:'?)([^'!]+)'?!\$?([A-Z]{1,3})\$?(\d+)", t["metin"])
            rol = KALICI_ROL[t["rol"]]
            kayit = {"isaret": t["isaret"], "rol": rol, "sayfa": m.group(2) if m and rol != "elle_terim" else ""}
            if rol == "duzeltme_kaynagi" and m and ext_sheets is not None:
                kayit["kaynak_imzasi"] = imza(ext_sheets.get(int(m.group(1)), []))
            if rol == "model" and m and pl_etiketi is not None:
                kayit["pl_satiri"] = pl_etiketi(m.group(2), int(m.group(4))) or ""
            terimler.append(kayit)
        out.append({"satir": s["satir"], "terimler": terimler})
    return out


def yapi_farki(kayitli: list[dict], simdi: list[dict]) -> list[str]:
    """Kayıtlı sözleşme ile bu hafta FR'den çıkan yapı arasındaki farklar (yapı değişikliği bulgusu için; rakamsız)."""
    fark = []
    a = {s["satir"]: s["terimler"] for s in kayitli}
    b = {s["satir"]: s["terimler"] for s in simdi}
    for ad in sorted(set(a) | set(b)):
        if ad not in b:
            fark.append(f"satır kalktı: {ad}")
        elif ad not in a:
            fark.append(f"yeni satır: {ad}")
        elif a[ad] != b[ad]:
            ta = [repr(sorted(t.items())) for t in a[ad]]
            tb = [repr(sorted(t.items())) for t in b[ad]]
            for t in ta:
                if t not in tb:
                    fark.append(f"terim kalktı: {ad}: {t}")
            for t in tb:
                if t not in ta:
                    fark.append(f"terim eklendi: {ad}: {t}")
            if sorted(ta) == sorted(tb):
                fark.append(f"terim sırası değişti: {ad}")
    return fark

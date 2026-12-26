"""Ara dosyaları (Forecast, Hammadde Planı, Üretim Planı ara çalışmaları ve Model Alt) kalıptan üretir.

Yöntem (kullanıcı kararı 15.12.2026): ekibin son ara dosyası kalıp alınır; dış bağlantıları yeni girdilere
(RAW dosyaları, STAR modeli, Gas Power; Model Alt için üretilen üç ara dosya) çevrilir; bütün formüller kendi
hesap motorumuzla yeniden hesaplanır ve değerler kalıbın kopyasına yazılır. Kullanıcı kararıyla konan kurallar
(config/model_alt_kurallar.yaml, config/ara_kurallar.yaml) kalıptaki hücrenin yerine geçer.

Yeni girdide karşılığı olmayan (eski, tarihsel) bağlantılar kalıbın önbelleğinden okunur ve sayılır. Hesaplanamayan
hücre kalıptaki değeriyle kalır ve bildirilir; sessiz geçilmez. Bu modül rakam yazdırmaz (yalnız sayım).
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_alt import konum
from ..model_alt import ogren
from ..model_alt import uret as ma_uret
from ..model_kod.hesapci import _YOK, XErr, _seri, col2n, n2col
from . import xlsx_yaz

ARA_ROLLERI = ("forecast", "hammadde", "uretim")
_DIS_SAYFA = re.compile(r"'?\[(\d+)\]((?:[^'!\[\]]|'')+)'?!")
_RAW_BASVURU = re.compile(r"'RAW:(\w+):((?:[^']|'')+)'!")


def _sayi(v):
    """Tarih → Excel seri numarası; öteki değerler olduğu gibi."""
    if isinstance(v, (dt.datetime, dt.date)):
        return _seri(v if isinstance(v, dt.datetime) else dt.datetime(v.year, v.month, v.day))
    if isinstance(v, dt.time):
        return (v.hour * 3600 + v.minute * 60 + v.second) / 86400.0
    return v


class DosyaKaynagi:
    """Girdi dosyası (xlsx / xlsb): deger(sayfa, hücre). Yalnız istenen sayfalar okunur."""
    def __init__(self, yol, sayfalar):
        self.yol, self.ad = str(yol), Path(yol).name
        self.kitap = konum.oku(yol, sayfalar=set(sayfalar))

    def sayfa_var(self, sayfa):
        return sayfa in self.kitap

    def deger(self, sayfa, ref):
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        return _sayi(self.kitap[sayfa].h.get((int(m.group(2)), col2n(m.group(1)))))


class BellekKaynagi:
    """Bu koşuda üretilen ara dosya: deger(sayfa, hücre) hesaplanan değerlerden."""
    def __init__(self, ad, degerler: dict):
        self.ad, self.d = ad, degerler

    def sayfa_var(self, sayfa):
        return sayfa in self.d

    def deger(self, sayfa, ref):
        return self.d[sayfa].get(ref)            # hata değeri (XErr) olduğu gibi taşınır; okuyan formül de hata verir


def kalip_oku(yol):
    """(S, dis, adlar): S = {sayfa: {hücre: (formül|None, değer)}} (tarihler seri numarası)."""
    import openpyxl
    S, dis = ogren.model_alt_oku(yol)
    S = {sh: {ref: (f, _sayi(v)) for ref, (f, v) in cells.items()} for sh, cells in S.items()}
    wb = openpyxl.load_workbook(yol, read_only=True)
    adlar = {}
    try:
        for ad, dn in wb.defined_names.items():
            if isinstance(getattr(dn, "attr_text", None), str):
                adlar[ad] = dn.attr_text
    except Exception:
        pass
    return S, dis, adlar


def kurallar_oku(yollar: list, rol: str, yil: int, ay: int) -> dict:
    """Bu role ait kurallar: {(sayfa, hücre): formül metni | {'formul_terimi': n, ...}}."""
    import yaml
    out = {}
    for y in yollar:
        if not y or not Path(y).exists():
            continue
        for k, v in (yaml.safe_load(open(y, encoding="utf-8")) or {}).items():
            r, kalan = str(k).split("§", 1)
            if r != rol:
                continue
            sh, cell = kalan.rsplit("!", 1)
            out[(konum.doldur(sh, yil, ay), cell)] = konum.doldur(v, yil, ay) if isinstance(v, str) else v
    return out


def uret_bir(rol: str, kalip, kaynaklar: dict, kurallar: dict, raw_yollari: dict, yil: int, ay: int, rol_bul):
    """Tek kalıbı yeniden hesaplar.

    kaynaklar: {rol: yol | BellekKaynagi}; rol_bul(dosya adı) → bağlantının rolü ya da None.
    Döner: (degerler {sayfa: {hücre: değer}}, formuller {sayfa: {hücre: formül}}, baglanti {no: kaynak}, ozet, bulgular)
    """
    from ..engine_a import py_motor
    bul = []
    S, dis, adlar = kalip_oku(kalip)
    # --- bağlantıları role eşle
    rol_no = {}
    for n, (ad, _c) in dis.items():
        r = rol_bul(ad)
        if r and kaynaklar.get(r) is not None:
            rol_no.setdefault(r, []).append(n)
    # --- kurallar kalıbın hücrelerinin yerine geçer
    formuller = {}
    for (sh, cell), kural in kurallar.items():
        if sh not in S:
            bul.append(Issue(BLOCKER, "ara_kural_sayfa_yok", f"{rol}: kuralın sayfası kalıpta yok", f"{sh}!{cell}"))
            continue
        if isinstance(kural, dict):                   # RAW'daki iki terimli formülün terimi
            yol = raw_yollari.get(kural.get("rol", rol))
            terimler, yer = ma_uret.formul_terimleri(yol, [konum.doldur(x, yil, ay) for x in kural["sayfalar"]],
                                                     kural["komsu_etiket"]) if yol else (None, "girdi verilmedi")
            if terimler is None:
                bul.append(Issue(BLOCKER, "ara_formul_terimi_yok", f"{rol}: iki terimli formül bulunamadı ({yer})", f"{sh}!{cell}"))
                continue
            S[sh][cell] = (None, terimler[kural["formul_terimi"]])
            formuller.setdefault(sh, {})[cell] = ""
            continue
        f, eksik = str(kural), []

        def cevir(m):
            nolar = rol_no.get(m.group(1))
            if not nolar:
                eksik.append(m.group(1))
                return m.group(0)
            ad = m.group(2)
            return f"'[{nolar[0]}]{ad}'!"
        f = _RAW_BASVURU.sub(cevir, f)
        if eksik:
            bul.append(Issue(BLOCKER, "ara_kural_baglanti_yok", f"{rol}: kuralın istediği girdi kalıpta bağlı değil ({', '.join(sorted(set(eksik)))})",
                             f"{sh}!{cell}"))
            continue
        S[sh][cell] = (f, S[sh].get(cell, (None, None))[1])
        formuller.setdefault(sh, {})[cell] = f
    if any(b.severity == BLOCKER for b in bul):
        return {}, {}, {}, {}, bul
    # --- kaynakları aç (yalnız formüllerin istediği sayfalar)
    istenen = {}
    for cells in S.values():
        for f, _v in cells.values():
            if isinstance(f, str) and "[" in f:
                for m in _DIS_SAYFA.finditer(f):
                    istenen.setdefault(int(m.group(1)), set()).add(m.group(2).replace("''", "'"))
    baglanti = {}
    for r, nolar in rol_no.items():
        k = kaynaklar[r]
        for n in nolar:
            src = k if isinstance(k, BellekKaynagi) else DosyaKaynagi(k, istenen.get(n, set()))
            yok = sorted(s for s in istenen.get(n, set()) if not src.sayfa_var(s))
            if yok:
                bul.append(Issue(BLOCKER, "ara_kaynak_sayfa_yok", f"{rol}: yeni girdide kalıbın okuduğu sayfa yok ({r})",
                                 f"{dis[n][0]} → {src.ad}: {', '.join(yok)}"))
                continue
            baglanti[n] = src
    if any(b.severity == BLOCKER for b in bul):
        return {}, {}, {}, {}, bul
    onbellek_kitap = set()

    def dis_deger(n, sayfa, ref):
        ref = ref.replace("$", "")
        if n in baglanti:
            return baglanti[n].deger(sayfa, ref)
        onbellek_kitap.add(n)
        return _sayi(dis[n][1].get((sayfa, ref))) if n in dis else None
    h = py_motor.hesapci_kur(S, set(), adlar, dis=dis_deger)

    # --- hesapla
    def hepsi():
        deger, ayni, degisen, hata = {}, 0, [], {}
        for sh, cells in S.items():
            for ref, (f, v) in cells.items():
                if not (isinstance(f, str) and f.startswith("=")):
                    continue
                try:
                    w = h.cell(sh, ref)
                except Exception as e:                 # bilinmeyen işlev / ad vb.: kalıptaki değer kalır
                    ad = re.sub(r"[:(].*", "", str(e))[:40] or type(e).__name__
                    hata.setdefault(ad, []).append(f"{sh}!{ref}")
                    continue
                deger.setdefault(sh, {})[ref] = w
                if _esit(v, w):
                    ayni += 1
                else:
                    degisen.append((sh, ref))
        return deger, ayni, degisen, hata
    (deger, ayni, degisen, hata), err = py_motor.buyuk_yiginda(hepsi)
    if err is not None:
        return {}, {}, {}, {}, bul + [Issue(BLOCKER, "ara_hesap", f"{rol}: hesap tamamlanamadı: {type(err).__name__}")]
    for (sh, cell) in [(s, c) for s, d in formuller.items() for c, f in d.items() if f == ""]:
        deger.setdefault(sh, {})[cell] = S[sh][cell][1]            # kuralla yazılan sabitler
    if hata:
        bul.append(Issue(WARNING, "ara_hesaplanamayan", f"{rol}: {sum(len(x) for x in hata.values())} formül hesaplanamadı; kalıptaki "
                         "değeriyle kaldı (" + "; ".join(f"{k}: {len(v)}" for k, v in sorted(hata.items())) + ")",
                         "; ".join(x for v in hata.values() for x in v[:3])))
    eski = sorted(n for n in onbellek_kitap if n in dis)
    if eski:
        bul.append(Issue(INFO, "ara_onbellek_baglanti", f"{rol}: {len(eski)} bağlantı yeni girdilerde yok; kalıbın önbelleğinden okundu",
                         "; ".join(dis[n][0] for n in eski)))
    ozet = {"formul": sum(1 for c in S.values() for f, _ in c.values() if isinstance(f, str) and f.startswith("=")),
            "ayni": ayni, "degisen": degisen, "hesaplanamayan": sum(len(x) for x in hata.values()),
            "kural": sum(len(d) for d in formuller.values()), "baglanan": {n: baglanti[n].ad for n in baglanti},
            "kalip_adlari": {n: dis[n][0] for n in dis},
            "formul_metni": {sh: {ref: f for ref, (f, _v) in cells.items() if isinstance(f, str)} for sh, cells in S.items()}}
    tum = {sh: {ref: v for ref, (_f, v) in cells.items()} for sh, cells in S.items()}      # sabitler + hesaplananlar
    for sh, d in deger.items():
        tum[sh].update(d)
    return deger, formuller, baglanti, dict(ozet, tum=tum), bul


def _esit(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    if isinstance(b, XErr):
        return isinstance(a, str) and a.startswith("#")
    if a in (None, "") and b in (None, "", 0, 0.0):
        return True
    return a == b


def uret(kaliplar: dict, girdiler: dict, klasor, yil: int, ay: int, kural_yollari: list, adlar: dict | None = None):
    """Dört dosyayı üretir.

    kaliplar: {'forecast' | 'hammadde' | 'uretim' | 'model_alt': kalıp yolu}
    girdiler: {'forecast' | 'hammadde' | 'uretim' | 'gaz' | 'star' | 'forecast_aylik': yeni girdi yolu}
    adlar: {rol: çıktı dosya adı}; verilmezse ara dosyalar Model Alt kalıbının bağlantı adlarıyla, Model Alt
    kalıbın adıyla yazılır (Model Alt'ın bağlantıları üretilen dosyaları bulsun diye).
    Döner: (yollar {rol: Path}, ozetler {rol: ozet}, bulgular)
    """
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    bul, ozetler, yollar, bellek = [], {}, {}, {}
    adlar = dict(adlar or {})
    if kaliplar.get("model_alt"):                     # ara dosyaların adı: Model Alt kalıbının bağlantı adları
        for _n, (ad, _c) in ogren.dis_kitaplar(kaliplar["model_alt"]).items():
            r = ogren.kitap_rolu(ad)
            if r in ARA_ROLLERI:
                adlar.setdefault(r, ad)
    for rol in ARA_ROLLERI:
        if not kaliplar.get(rol):
            bul.append(Issue(WARNING, "ara_kalip_yok", f"{rol}: kalıp verilmedi; dosya üretilmedi"))
            continue
        kurallar = kurallar_oku(kural_yollari, rol, yil, ay)
        deger, formuller, baglanti, ozet, b = uret_bir(rol, kaliplar[rol], girdiler, kurallar, girdiler, yil, ay, ogren.raw_rolu)
        bul += b
        if not ozet:
            continue
        hedef = klasor / adlar.get(rol, Path(kaliplar[rol]).name)
        yz = xlsx_yaz.yaz(kaliplar[rol], hedef, deger, formuller,
                          _baglanti_adlari(baglanti, ozet["kalip_adlari"]),
                          {n: _onbellek_okuyucu(src) for n, src in baglanti.items()},
                          lambda sh, r, _f=ozet.pop("formul_metni"): _f.get(sh, {}).get(r))
        if yz:
            bul.append(Issue(WARNING, "ara_yazilamayan", f"{rol}: {len(yz)} hücre kalıpta bulunamadı, yazılamadı",
                             "; ".join(f"{s}!{r}" for s, r in yz[:10])))
        bellek[rol] = BellekKaynagi(hedef.name, ozet.pop("tum"))
        ozetler[rol], yollar[rol] = ozet, hedef
    if kaliplar.get("model_alt"):
        kaynak = dict(bellek)
        if girdiler.get("gaz"):
            kaynak["gaz"] = girdiler["gaz"]
        eksik = [r for r in ARA_ROLLERI if r not in bellek]
        if eksik:
            bul.append(Issue(BLOCKER, "ara_model_alt", f"Model Alt üretilemedi: ara dosya eksik ({', '.join(eksik)})"))
        else:
            deger, formuller, baglanti, ozet, b = uret_bir("model_alt", kaliplar["model_alt"], kaynak, {}, girdiler, yil, ay,
                                                           ogren.kitap_rolu)
            bul += b
            if ozet:
                hedef = klasor / adlar.get("model_alt", Path(kaliplar["model_alt"]).name)
                yz = xlsx_yaz.yaz(kaliplar["model_alt"], hedef, deger, formuller,
                                  _baglanti_adlari(baglanti, ozet["kalip_adlari"]),
                                  {n: _onbellek_okuyucu(src) for n, src in baglanti.items()},
                                  lambda sh, r, _f=ozet.pop("formul_metni"): _f.get(sh, {}).get(r))
                if yz:
                    bul.append(Issue(WARNING, "ara_yazilamayan", f"model_alt: {len(yz)} hücre yazılamadı"))
                bellek["model_alt"] = BellekKaynagi(hedef.name, ozet.pop("tum"))
                ozetler["model_alt"], yollar["model_alt"] = ozet, hedef
    return yollar, ozetler, bul, bellek


def _ad_koku(ad: str) -> str:
    """Dosya adının karşılaştırma kökü: yalnız ASCII harf ve rakam (boşluk, alt çizgi, Türkçe harf farkı sayılmaz)."""
    return re.sub(r"[^A-Za-z0-9]", "", Path(ad).stem).lower()      # ASCII dışı harf küçültülmeden atılır


def _baglanti_adlari(baglanti: dict, kalip_adlari: dict) -> dict:
    """Bağlantının yeni dosya adı. Yeni girdi kalıptaki bağlantıyla aynı dosyaysa (ad kökü aynı; yüklemede
    boşluk ve Türkçe harfler değişmiş olabilir) kalıptaki ad korunur; değilse yeni girdinin adı yazılır."""
    out = {}
    for n, src in baglanti.items():
        yeni = src.ad
        if _ad_koku(yeni) != _ad_koku(kalip_adlari.get(n, "")):
            out[n] = yeni
    return out


def capraz(tarif: dict, tarif_out: dict, model_alt_degerleri: dict) -> list:
    """Tarif yoluyla üretilen Model Alt değerleri (koşunun kullandığı) ile ara dosya yolunun Model Alt'ı aynı mı?"""
    fark, n = [], 0
    for (sayfa, satir), a in tarif_out.items():
        ref = f"{tarif['ay_kolonu'][sayfa]}{satir}"
        b = model_alt_degerleri.get(sayfa, {}).get(ref)
        b = None if isinstance(b, XErr) else b
        n += 1
        a0, b0 = (a or 0.0), (b or 0.0)
        if isinstance(a0, (int, float)) and isinstance(b0, (int, float)):
            if abs(a0 - b0) > 1e-7 * max(1.0, abs(a0), abs(b0)):
                fark.append(f"{sayfa}!{ref}")
        elif a0 != b0:
            fark.append(f"{sayfa}!{ref}")
    if fark:
        return [Issue(WARNING, "ara_capraz_fark", f"Model Alt'ın iki yolu {len(fark)} hücrede farklı (koşu tarif yolunu kullandı)",
                      "; ".join(fark[:40]))]
    return [Issue(INFO, "ara_capraz", f"Model Alt'ın iki yolu (tarif ve ara dosyalar) {n} koşu ayı hücresinde aynı")]


def _onbellek_okuyucu(src):
    def oku(sayfa, ref):
        if sayfa is None or not src.sayfa_var(sayfa):
            raise KeyError(sayfa)
        return src.deger(sayfa, ref)
    return oku


def main(argv=None):
    ap = argparse.ArgumentParser(description="Ara dosyaları kalıptan üret")
    for k in ("kalip-forecast", "kalip-hammadde", "kalip-uretim", "kalip-model-alt",
              "forecast-raw", "hammadde-raw", "uretim-raw", "gaz", "star-model", "forecast-aylik-raw", "model-alt-adi"):
        ap.add_argument("--" + k)
    ap.add_argument("--kurallar", action="append", default=None)
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--klasor", required=True)
    a = ap.parse_args(argv)
    kaliplar = {"forecast": a.kalip_forecast, "hammadde": a.kalip_hammadde, "uretim": a.kalip_uretim, "model_alt": a.kalip_model_alt}
    girdiler = {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw, "gaz": a.gaz,
                "star": a.star_model, "forecast_aylik": a.forecast_aylik_raw}
    kur = a.kurallar or ["config/model_alt_kurallar.yaml", "config/ara_kurallar.yaml"]
    yollar, ozetler, bul, _b = uret(kaliplar, girdiler, a.klasor, a.year, a.month, kur,
                                    {"model_alt": a.model_alt_adi} if a.model_alt_adi else None)
    for rol, o in ozetler.items():
        print(f"{rol}: formül {o['formul']}, kalıpla aynı {o['ayni']}, değişen {len(o['degisen'])}, "
              f"hesaplanamayan {o['hesaplanamayan']}, kural {o['kural']} → {yollar[rol].name}")
    for i in bul:
        print(f"{i.severity:8} {i.code}: {i.message}" + (f" [{i.location[:200]}]" if i.location else ""))
    return 1 if any(i.severity == BLOCKER for i in bul) else 0


if __name__ == "__main__":
    sys.exit(main())

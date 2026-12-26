"""STAR özkaynak payı: modelin STAR konsolide dosyasından okuduğu koşu ayı değeri yerine koşu periyodunun
STAR Financial Results dosyasındaki net kâr kullanılır (manuel ekibin Financial Results'ta yaptığı gibi;
kullanıcı talimatı 15.12.2026: "manuel ekip hangisini kullandıysa onu kullan").

Modelin formülündeki çarpanlar (birim çevirisi, Petkim payı) korunur; yalnız dış başvuru, STAR sonuç
dosyasının koşu ayı net kâr değeriyle değiştirilir. Rakam yazılmaz: değer girdiden okunur.
"""
from __future__ import annotations

import datetime as dt
import re
import urllib.parse

from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_kod import girdi

SAYFA = "M-TDP"
KONSOLIDE = re.compile(r"STAR\s+Consolidated", re.I)
NET_KAR = re.compile(r"^\s*Net\s+Profit\s*$", re.I)
_REF = r"'?\[{n}\][^!\[\]]+'?!\$?[A-Z]+\$?\d+"


def _tarih(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    if isinstance(v, (int, float)) and not isinstance(v, bool) and 20000 < v < 80000:
        from openpyxl.utils.datetime import from_excel
        return from_excel(v).date()
    return None


def star_net_kar(star_sonuc: dict, yil: int, ay: int):
    """STAR Financial Results 'PL' sayfasından koşu ayının net kârı ve birimi; (değer, birim, hücre) ya da None."""
    pl = star_sonuc.get("PL") or {}
    kolon = None
    for ref, (_f, v) in pl.items():
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        if m and int(m.group(2)) <= 10 and _tarih(v) == dt.date(yil, ay, 1):
            kolon = m.group(1)
            break
    satirlar = [re.sub(r"\D", "", ref) for ref, (_f, v) in pl.items()
                if re.fullmatch(r"B\d+", ref) and isinstance(v, str) and NET_KAR.match(v)]
    if kolon is not None and len(satirlar) > 1:
        # aynı adlı birden çok satır: gelir tablosundaki satır formüllü toplamdır; elle yazılmış kıyas satırı değildir
        # (kullanıcı kararı 24.12.2026)
        satirlar = [r for r in satirlar if isinstance(pl.get(f"{kolon}{r}", (None, None))[0], str)]
    if kolon is None or len(satirlar) != 1:
        return None
    r = satirlar[0]
    v = pl.get(f"{kolon}{r}", (None, None))[1]
    birim = pl.get(f"C{r}", (None, None))[1]
    return (v, birim, f"PL!{kolon}{r}") if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def uygula(sayfalar: dict, model_xlsx, ay_kolonu: str, yil: int, ay: int, star_sonuc: dict | None) -> list[Issue]:
    kit = girdi.dis_kitaplar(model_xlsx)
    kons = {n for n, k in kit.items() if KONSOLIDE.search(urllib.parse.unquote(k.get("hedef", "") or ""))}
    tdp = sayfalar.get(SAYFA, {})
    hedefler = [ref for ref, (f, _v) in tdp.items()
                if re.fullmatch(rf"{ay_kolonu}\d+", ref) and isinstance(f, str)
                and any(re.search(r"\[%d\]" % n, f) for n in kons)]
    if not hedefler:
        return []
    if star_sonuc is None:
        return [Issue(WARNING, "star_pay_girdi_yok", "STAR özkaynak payı: koşu periyodunun STAR Financial Results "
                      "dosyası verilmedi; modelin önbellek değeri kaldı", ", ".join(f"{SAYFA}!{r}" for r in hedefler))]
    nk = star_net_kar(star_sonuc, yil, ay)
    if nk is None:
        return [Issue(BLOCKER, "star_pay_net_kar", "STAR Financial Results'ta koşu ayının 'Net Profit' değeri bulunamadı")]
    deger, birim, yer = nk
    if not (isinstance(birim, str) and re.search(r"USD\s*mn", birim, re.I)):
        return [Issue(BLOCKER, "star_pay_birim", f"STAR net kâr birimi beklenen 'USD mn' değil ({birim})", yer)]
    for ref in hedefler:
        f = tdp[ref][0]
        for n in kons:
            f = re.sub(_REF.format(n=n), repr(float(deger)), f)
        tdp[ref] = (f, tdp[ref][1])
    return [Issue(INFO, "star_pay", "STAR özkaynak payı koşu periyodunun STAR Financial Results net kârından "
                  f"({yer}); modelin çarpanları korundu", ", ".join(f"{SAYFA}!{r}" for r in hedefler))]


def ay_kolonu_xlsb(xlsb, yil: int, ay: int, sayfa: str = SAYFA, en_cok_satir: int = 10):
    """Özgün .xlsb'nin önbelleğinden: sayfanın başlık satırlarında koşu ayının ilk günü olan kolon (harf) ya da None.
    (.xlsx çevirisinde başlık önbellekleri bozulabildiği için .xlsb okunur.)"""
    from openpyxl.utils import get_column_letter
    from pyxlsb import open_workbook
    hedef = dt.date(yil, ay, 1)
    with open_workbook(str(xlsb)) as wb:
        with wb.get_sheet(sayfa) as ws:
            for row in ws.rows(sparse=True):
                if not row or row[0].r >= en_cok_satir:
                    break
                for c in row:
                    if _tarih(c.v) == hedef:
                        return get_column_letter(c.c + 1)
    return None

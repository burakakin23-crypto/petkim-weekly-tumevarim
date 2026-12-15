"""Stok kontrolü: modelin stok sayfasında (M-Inv) koşu ayının kapanış stoğu eksiye dönen kalemler.

Kullanıcı isteği (15.12.2026): açılış stoğu, üretim planı ve satış planı birlikte düşünüldüğünde forecast
döneminde stok eksiye dönmemeli; dönerse bilgi verilir. Kontrol modelin kendi stok hesabını okur
(açılış + üretim + alım − tüketim − satış = kapanış); hesap yapmaz, düzeltmez (İlke 4).

Okunan yer: stok sayfasının özetindeki miktar bölümü (başlık `stok_ozet_baslik`), etiketi kapanış ekiyle
biten satırlar. Her eksi kalem için kapanışın geldiği bloktaki hareket satırları (açılış … satış) da verilir.
Rakam bulgu metnine yazılmaz; `data` alanında durur (yalnız _runs/ altına yazılır).
"""
from __future__ import annotations

import re

from ..common import INFO, WARNING, Issue

VARSAYILAN = {"stok_sheet": "M-Inv", "stok_ozet_baslik": "Inventory EoP - Volume",
              "stok_ozet_son": "Inventory EoP - Monetary Value", "stok_kapanis_eki": "EoP", "stok_acilis_eki": "BoP"}
ETIKET_KOLONLARI = "ABCDE"
EPS = 1e-6                  # kayan nokta artığı; iş eşiği değildir
BLOK_GERI = 12              # kapanış satırından yukarı, açılış satırını ararken bakılan en çok satır


def _sayi(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _acilis_hucresi(cells: dict, kolon: str, kapanis_satiri: int, c: dict):
    """Bloktaki açılış satırının okuduğu açılış miktarı hücresi: (sayfa, hücre) ya da None.
    Açılış satırı blok başlığındaki miktar hücresini ($F<n>), o da stok giriş sayfasındaki hücreyi okur."""
    for rr in range(kapanis_satiri, max(kapanis_satiri - BLOK_GERI, 0), -1):
        f = cells.get(f"{kolon}{rr}", (None, None))[0]
        m = re.search(r"(?<!!)\$F\$?(\d+)", f) if isinstance(f, str) else None
        if m:
            f2 = cells.get(f"F{m.group(1)}", (None, None))[0]
            m2 = re.fullmatch(r"=\+?'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", f2.strip()) if isinstance(f2, str) else None
            return (m2.group(1), m2.group(2) + m2.group(3)) if m2 else None
    return None


def negatif_stoklar(h, sayfalar: dict, kolon: str, cfg: dict | None = None) -> list[Issue]:
    """h: hesapçı (`h.cell(sayfa, hücre)`), sayfalar: {sayfa: {hücre: (formül, önbellek)}}, kolon: koşu ayı kolonu."""
    c = dict(VARSAYILAN, **{k: v for k, v in (cfg or {}).items() if k in VARSAYILAN})
    sh = c["stok_sheet"]
    cells = sayfalar.get(sh)
    if not cells:
        return [Issue(WARNING, "stok_kontrol_yapilamadi", "stok sayfası bulunamadı; eksi stok kontrolü yapılamadı", sh)]

    def deger(ref):
        try:
            return h.cell(sh, ref)
        except Exception:
            return None

    def etiket(r):
        for col in reversed(ETIKET_KOLONLARI):
            f, v = cells.get(f"{col}{r}", (None, None))
            if isinstance(f, str) and f.startswith("="):
                v = deger(f"{col}{r}")
            if isinstance(v, str) and v.strip() and not v.startswith("#"):
                return v.strip()
        return None

    satirlar = sorted({int(m.group(1)) for k in cells for m in [re.fullmatch(r"[A-Z]+(\d+)", k)] if m})
    bas = next((r for r in satirlar if etiket(r) == c["stok_ozet_baslik"]), None)
    if bas is None:
        return [Issue(WARNING, "stok_kontrol_yapilamadi", "stok özetinde miktar bölümü bulunamadı; eksi stok kontrolü yapılamadı", sh)]
    son = next((r for r in satirlar if r > bas and etiket(r) == c["stok_ozet_son"]), satirlar[-1] + 1)
    ek = " " + c["stok_kapanis_eki"]
    bakilan, eksi = 0, []
    for r in satirlar:
        if not (bas < r < son):
            continue
        e = etiket(r)
        if not e or not e.endswith(ek) or e[:-len(ek)].strip() in ("", "0"):
            continue
        v = _sayi(deger(f"{kolon}{r}"))
        if v is None:
            continue
        bakilan += 1
        if v < -EPS:
            eksi.append((r, e[:-len(ek)].strip(), v))
    if not bakilan:
        return [Issue(WARNING, "stok_kontrol_yapilamadi", "stok özetinde kapanış satırı okunamadı; eksi stok kontrolü yapılamadı", sh)]
    if not eksi:
        return [Issue(INFO, "stok_eksi_yok", f"stok kontrolü: {bakilan} kalemin koşu ayı kapanış stoğu eksi değil", sh)]
    out = []
    for r, ad, v in eksi:
        hareket = {}
        m = re.fullmatch(rf"=\+?\$?{kolon}\$?(\d+)", (cells.get(f"{kolon}{r}", (None, None))[0] or "").replace(" ", ""))
        if m:                                   # özet satırı bloktaki kapanış satırını gösteriyor: hareketleri topla
            kr = int(m.group(1))
            for rr in range(kr, max(kr - BLOK_GERI, 0), -1):
                e2 = etiket(rr)
                if e2:
                    hareket[e2] = _sayi(deger(f"{kolon}{rr}"))
                    if e2.endswith(" " + c["stok_acilis_eki"]):
                        break
        acilis = _acilis_hucresi(cells, kolon, kr, c) if m else None
        veri = {"kalem": ad, "kapanis": v, "hareket": dict(reversed(list(hareket.items())))}
        if acilis:
            g = None
            try:
                g = _sayi(h.cell(acilis[0], "G" + acilis[1][1:]))
            except Exception:
                pass
            veri.update({"acilis_sayfa": acilis[0], "acilis_hucre": acilis[1], "acilis_birim_maliyeti_var": bool(g)})
        out.append(Issue(WARNING, "stok_eksi", f"koşu ayı kapanış stoğu eksiye dönüyor: {ad}", f"{sh}!{kolon}{r}", veri))
    return out

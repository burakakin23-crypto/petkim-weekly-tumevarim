"""Örnek bir Model Alt dosyasından tarif öğrenme.

Girdi: örnek Model Alt (.xlsx, formüllü), aynı dönemin RAW dosyaları, ay. Çıktı: rakamsız tarif (JSON).

Adımlar
1. Hedefler: Model Alt'ın üç sayfasında ay kolonundaki dolu hücreler.
2. Her hedefin bağımlılık kapanışı çıkarılır. Yapraklar: ara dosyaya (Forecast / Hammadde / Üretim
   planı, Gas Power) giden dış başvurular, Model Alt içindeki sabitler, diğer dış kitaplar.
   Yaprakları yalnız ara dosyalar olan hedef "raw" türüdür; diğerleri "sablon" (değeri koşuda aylık
   modelden okunur, tarif değer taşımaz).
3. Ara dosya hücresi RAW hücresine bağlanır: Model Alt'ın dış bağlantı önbelleğindeki değer RAW'da aranır.
   Her (ara sayfa, kolon) için RAW'daki (dosya, sayfa, kolon, satır kayması) oylanır; çoğunluğun kuralı
   sıfır hücrelere de uygulanır ve değerle doğrulanır. Kurala uymayan hücre tek ve sıfırdan farklı değer
   eşleşmesiyle bağlanır; o da yoksa "çözülemedi" (ara dosyada RAW'da olmayan değer: elle ya da kendi
   formülü) olarak kalır ve hedef "sablon" olur.
4. RAW hücresi etiketle yazılır (konum.py); ay belirteçlerle genelleştirilir.
"""
from __future__ import annotations

import argparse
import collections
import html
import json
import re
import sys
import urllib.parse
import zipfile
from pathlib import Path

from openpyxl.utils import column_index_from_string, get_column_letter

from ..model_kod.hesapci import tokenize
from . import konum

SAYFALAR = ("M-Purchases", "M-Op Inputs", "M-Traded G.Inputs")
# Model Alt'ın bağlandığı ara dosyaların rolü (dosya adı yalnız öğrenmede, Model Alt'ın kendi bağlantı
# listesinden okunur; koşuda dosyalar intake'in içerikten verdiği rollerle bulunur).
# Yıllık (bütçe) dosya adları da tanınır: "2027 Forecast.xlsx", "PETKİM - STAR Budget Prices.xlsx" (24.12.2026).
ROL_KALIP = (("hammadde", r"Hammadde Plan"), ("uretim", r"Üretim Plan"), ("gaz", r"Gas Power|STAR Budget Prices"),
             ("forecast", r"(?:\d+ \d+|^\d{4}) Forecast(?! \d{4}_Model| Model|.*RAW)"))
# Ara dosyanın değerleri hangi RAW rollerinde aranır. "forecast_aylik": aylık n+m Forecast RAW (hammadde
# fiyatlarının bir kısmı oradan); "star": STAR Financial Model (STAR nafta fiyatı). İkisi isteğe bağlıdır.
ROL_RAW = {"forecast": ("forecast", "forecast_aylik"), "hammadde": ("hammadde", "forecast", "forecast_aylik", "star"),
           "uretim": ("uretim",), "gaz": ("gaz",)}


def ay_kolonu(S: dict, sayfa: str, yil: int, ay: int) -> str:
    """Başlıktaki dönem başı tarihinden ay kolonunu bulur (5. satır: 'Start of period')."""
    import datetime as dt
    hedef = dt.datetime(yil, ay, 1)
    for cell, (_f, v) in S[sayfa].items():
        if re.fullmatch(r"[A-Z]+5", cell) and isinstance(v, dt.datetime) and v.replace(hour=0, minute=0) == hedef:
            return re.match(r"[A-Z]+", cell).group(0)
    raise ValueError(f"{sayfa}: {yil}-{ay:02d} kolonu bulunamadı")


def model_alt_oku(path) -> tuple[dict, dict]:
    """(S, dis): S = {sayfa: {hücre: (formül|None, değer)}}; dis = {no: (dosya adı, {(sayfa, hücre): değer})}."""
    import openpyxl
    wf = openpyxl.load_workbook(path)
    wv = openpyxl.load_workbook(path, data_only=True)
    S = {}
    for ws in wf.worksheets:
        d = {}
        vs = wv[ws.title]
        for row in ws.iter_rows():
            for c in row:
                if c.value is None:
                    continue
                f = c.value if isinstance(c.value, str) and c.value.startswith("=") else None
                d[c.coordinate] = (f, vs[c.coordinate].value)
        S[ws.title] = d
    return S, dis_kitaplar(path)


def dis_kitaplar(path) -> dict:
    z = zipfile.ZipFile(path)
    wbx = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rm = {}
    for m in re.finditer(r"<Relationship ([^>]*)/>", rels):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        rm[a["Id"]] = a["Target"]
    out = {}
    for i, rid in enumerate(re.findall(r'<externalReference r:id="([^"]+)"', wbx), 1):
        t = rm[rid]
        d, b = t.rsplit("/", 1)
        try:
            rr = z.read("xl/" + d + "/_rels/" + b + ".rels").decode()
            fn = urllib.parse.unquote(html.unescape(re.findall(r'Target="([^"]+)"', rr)[0]))
            fn = fn.replace("\\", "/").split("/")[-1]
        except KeyError:
            fn = "?"
        x = z.read("xl/" + t).decode()
        sheets = [html.unescape(s) for s in re.findall(r'<sheetName val="([^"]+)"', x)]
        cells = {}
        for sid, body in re.findall(r'<sheetData sheetId="(\d+)"(?:[^>/]*)(?:/>|>(.*?)</sheetData>)', x, re.S):
            for ref, attrs, v in re.findall(r'<cell r="([A-Z]+\d+)"([^>]*)>\s*<v[^>]*>([^<]*)</v>', body or ""):
                tt = re.findall(r't="(\w+)"', attrs)
                try:
                    val = html.unescape(v) if (tt and tt[0] in ("str", "s", "e")) else float(v)
                except ValueError:
                    val = html.unescape(v)
                cells[(sheets[int(sid)], ref)] = val
        out[i] = (fn, cells)
    return out


RAW_KALIP = (("forecast", r"Cost Model .*RAW"), ("hammadde", r"Hammadde .*RAW"), ("uretim", r"Üretim Plan.*RAW"),
             ("star", r"STAR .*Financial Model"), ("forecast_aylik", r"Forecast_RAW"))


def raw_rolu(ad: str) -> str | None:
    """Ara dosyanın bağlandığı kitabın RAW rolü (yalnız öğrenmede, ara dosyanın bağlantı listesinden)."""
    for rol, kalip in RAW_KALIP:
        if re.search(kalip, ad):
            return rol
    return None


_VLOOKUP = re.compile(r"^=\+?(?:IFERROR\()?VLOOKUP\((\$?[A-Z]+\$?\d+),'?\[(\d+)\]([^'!]+)'?!\$?([A-Z]+)(?:\$?\d+)?:"
                      r"\$?([A-Z]+)(?:\$?\d+)?,(\d+),(?:0|FALSE)\)(?:,0\))?$", re.I)


def kitap_rolu(ad: str) -> str | None:
    if "Model Alt" in ad:
        return None
    for rol, kalip in ROL_KALIP:
        if re.search(kalip, ad):
            return rol
    return None


_REF = re.compile(r"^(?:(?:'((?:[^']|'')+)'|(\[\d+\][^!]*)|([^'!]+))!)?(\$?[A-Z]{1,3}\$?\d+)(?::(\$?[A-Z]{1,3}\$?\d+))?$")


def ref_coz(tok: str, cur: str):
    """(dış kitap no|None, sayfa, ilk hücre, son hücre|None)."""
    m = _REF.match(tok)
    if not m:
        return None
    sh = m.group(1) or m.group(2) or m.group(3)
    if sh:
        sh = sh.replace("''", "'")
    ext = None
    if sh and sh.startswith("["):
        mm = re.match(r"\[(\d+)\](.*)", sh)
        ext, sh = int(mm.group(1)), mm.group(2)
    return ext, sh or cur, m.group(4).replace("$", ""), (m.group(5) or "").replace("$", "") or None


def _hucreler(a: str, b: str | None) -> list[list[str]]:
    if b is None:
        return [[a]]
    m1, m2 = re.match(r"([A-Z]+)(\d+)", a), re.match(r"([A-Z]+)(\d+)", b)
    c1, c2 = column_index_from_string(m1.group(1)), column_index_from_string(m2.group(1))
    r1, r2 = int(m1.group(2)), int(m2.group(2))
    return [[f"{get_column_letter(c)}{r}" for c in range(c1, c2 + 1)] for r in range(r1, r2 + 1)]


class Derleyici:
    """Hedeflerin kapanışını çıkarır; dış başvuruları sanal 'L' sayfasına taşır.

    `aralar` verilirse ({rol: (S, dis)}), Model Alt'tan ara dosyaya giden başvuru ara dosyanın içine
    izlenir: ara dosyanın hücreleri "<rol>§<sayfa>" adlı iç sayfalar olur; RAW'a giden doğrudan bağlantı
    ve ürün adıyla arama (VLOOKUP) yaprağı yapısal olarak (adres ve anahtar) kaydedilir.
    """

    def __init__(self, S, dis, aralar=None, kurallar=None):
        self.S, self.dis = dict(S), dis
        self.kurallar = kurallar or {}   # (önekli sayfa, hücre) -> formül (config/model_alt_kurallar.yaml)
        self.aralar = aralar or {}
        self.ara_dis = {}            # önekli sayfa -> o ara dosyanın dis'i
        for rol, (aS, adis) in self.aralar.items():
            for sh, cells in aS.items():
                self.S[f"{rol}§{sh}"] = cells
                self.ara_dis[f"{rol}§{sh}"] = adis
        self.ic = {}                 # (sayfa, hücre) -> yeniden yazılmış formül
        self.yaprak = {}             # L hücresi -> ("onbellek", ext, sh, cell) | ("raw", rol, sh, cell, onb) | ("vlookup", ...)
        self._yaprak_no = {}
        self._kolon = 0
        self.sorun = {}              # (sayfa, hücre) -> neden kümesi
        self.kural_kullanildi = set()

    def _l_blok(self, anahtar_on, cells2d, yap):
        h, w = len(cells2d), len(cells2d[0])
        anahtar = anahtar_on + (cells2d[0][0], cells2d[-1][-1])
        if anahtar in self._yaprak_no:
            return self._yaprak_no[anahtar]
        c0 = self._kolon + 1
        self._kolon += w
        for i, row in enumerate(cells2d):
            for j, cell in enumerate(row):
                self.yaprak[f"{get_column_letter(c0 + j)}{i + 1}"] = yap(cell)
        a = f"{get_column_letter(c0)}1"
        b = f"{get_column_letter(c0 + w - 1)}{h}"
        # tırnaklı: tırnaksız "K19-L!A1" yazımında sayfa adı "K19-L" diye okunabiliyor
        ref = f"'L'!{a}" if (h, w) == (1, 1) else f"'L'!{a}:{b}"
        self._yaprak_no[anahtar] = ref
        return ref

    def _ekle(self, key, neden):
        self.sorun.setdefault(key, set()).add(neden)

    def kapanis(self, sayfa, hucre):
        key = (sayfa, hucre)
        if key in self.ic:
            return
        ara = "§" in sayfa
        f, v = self.S.get(sayfa, {}).get(hucre, (None, None))
        if key in self.kurallar:
            f = self.kurallar[key]
            self.kural_kullanildi.add(key)
        if f is None:
            if v not in (None, ""):
                self._ekle(key, "ara_sabit" if ara else "sabit")
            self.ic[key] = None
            return
        self.ic[key] = "…"            # döngü koruması
        dis = self.ara_dis.get(sayfa, self.dis)
        if ara:
            m = _VLOOKUP.match(f.strip())
            if m:
                kref, ext, rsh, c1, c2, k = m.group(1).replace("$", ""), int(m.group(2)), m.group(3), m.group(4), m.group(5), int(m.group(6))
                anahtar = self.S.get(sayfa, {}).get(kref, (None, None))
                if anahtar[0] is not None:          # anahtar da formül: desteklenmiyor
                    self._ekle(key, "ara_formul_desteklenmiyor")
                    self.ic[key] = None
                    return
                rol = raw_rolu(dis.get(ext, ("?",))[0])
                if rol is None:
                    self._ekle(key, "diger_kitap:" + dis.get(ext, ("?",))[0])
                vc = get_column_letter(column_index_from_string(c1) + k - 1)
                yap = ("vlookup", rol, rsh, str(anahtar[1]).strip(), c1, vc, "IFERROR" in f.upper())
                self.ic[key] = "=" + self._l_blok(("vl",) + yap[1:], [["X"]], lambda _c: yap)
                return
        parca = []
        for kind, tok in tokenize(f[1:]):
            if kind == "fn":
                parca.append(tok + "(")
                continue
            if kind != "ref":
                parca.append(tok)
                continue
            r = ref_coz(tok, sayfa.split("§", 1)[-1])
            if r is None:
                parca.append(tok)
                continue
            ext, sh, a, b = r
            if ext is None and sh.startswith("RAW:"):          # kural formülündeki doğrudan RAW başvurusu
                _r, rrol, rsh = sh.split(":", 2)
                parca.append(self._l_blok(("raw", rrol, rsh, "kural"), _hucreler(a, b),
                                          lambda c, rrol=rrol, rsh=rsh: ("raw", rrol, rsh, c, None)))
                continue
            if ext is not None:
                ad, onb = dis.get(ext, ("?", {}))
                if not ara:
                    rol = kitap_rolu(ad)
                    if rol is not None and rol in self.aralar:
                        hedef = f"{rol}§{sh}"
                        for row in _hucreler(a, b):
                            for cell in row:
                                self.kapanis(hedef, cell)
                                for k2 in self.sorun.get((hedef, cell), ()):
                                    self._ekle(key, k2)
                        parca.append(f"'{hedef}'!" + (a if b is None else f"{a}:{b}"))
                        continue
                    if rol is None:
                        self._ekle(key, "diger_kitap:" + ad)
                    parca.append(self._l_blok(("on", ext, sh), _hucreler(a, b),
                                              lambda c, ext=ext, sh=sh: ("onbellek", ext, sh, c)))
                else:
                    rol = raw_rolu(ad)
                    if rol is None:
                        self._ekle(key, "diger_kitap:" + ad)
                    parca.append(self._l_blok(("raw", rol, sh, sayfa), _hucreler(a, b),
                                              lambda c, rol=rol, sh=sh, onb=onb: ("raw", rol, sh, c, onb.get((sh, c)))))
            else:
                hedef = f"{sayfa.split('§', 1)[0]}§{sh}" if ara else sh
                for row in _hucreler(a, b):
                    for cell in row:
                        self.kapanis(hedef, cell)
                        for k2 in self.sorun.get((hedef, cell), ()):
                            self._ekle(key, k2)
                q = f"'{hedef}'!" if hedef != sayfa else ""
                parca.append(q + (a if b is None else f"{a}:{b}"))
        self.ic[key] = "=" + "".join(parca)

    def bagimlilar(self, sayfa, hucre, acc=None):
        """Hedefin kapanışındaki iç hücreler ve L yaprakları."""
        acc = acc if acc is not None else (set(), set())
        if (sayfa, hucre) in acc[0]:
            return acc
        acc[0].add((sayfa, hucre))
        f = self.ic.get((sayfa, hucre))
        if not f:
            return acc
        for kind, tok in tokenize(f[1:]):
            if kind != "ref":
                continue
            r = ref_coz(tok, sayfa)
            if r is None:
                continue
            _e, sh, a, b = r
            for row in _hucreler(a, b):
                for cell in row:
                    if sh == "L":
                        acc[1].add(cell)
                    else:
                        self.bagimlilar(sh, cell, acc)
        return acc


def _esit(a, b) -> bool:
    fa = float(a) if isinstance(a, (int, float)) and not isinstance(a, bool) else 0.0
    fb = float(b) if isinstance(b, (int, float)) and not isinstance(b, bool) else 0.0
    return abs(fa - fb) <= 1e-9 * max(1.0, abs(fa), abs(fb))


def baglayici(raws: dict) -> "Baglayici":
    return Baglayici(raws)


class Baglayici:
    """Ara dosya hücresini RAW hücresine bağlar. raws = {rol: {sayfa: konum.Sayfa}}."""

    def __init__(self, raws):
        self.raws = raws
        self._deger = collections.defaultdict(list)     # (rol, değer) -> [(sayfa, r, c)]
        for rol, kitap in raws.items():
            for sname, sp in kitap.items():
                for (r, c), v in sp.h.items():
                    if isinstance(v, (int, float)) and not isinstance(v, bool) and v != 0:
                        self._deger[(rol, round(float(v), 9))].append((sname, r, c))

    def aday(self, rol, v):
        if not isinstance(v, (int, float)) or v == 0:
            return []
        out = []
        for rr in ROL_RAW[rol]:
            if rr in self.raws:
                out += [(rr,) + x for x in self._deger.get((rr, round(float(v), 9)), [])]
        return out

    def kural_ogren(self, yapraklar: list) -> dict:
        """yapraklar: [(rol, ara sayfa, hücre, değer)]. (rol, ara sayfa, kolon) -> (raw rol, sayfa, kolon, kayma)."""
        oy = collections.defaultdict(collections.Counter)
        for rol, sh, cell, v in yapraklar:
            ad = self.aday(rol, v)
            if not ad:
                continue
            m = re.match(r"([A-Z]+)(\d+)", cell)
            col, row = m.group(1), int(m.group(2))
            for (rr, s2, r2, c2) in ad:
                oy[(rol, sh, col)][(rr, s2, c2, r2 - row)] += 1.0 / len(ad)
        return {k: c.most_common(1)[0][0] for k, c in oy.items()}

    def bagla(self, rol, sh, cell, v, kural):
        m = re.match(r"([A-Z]+)(\d+)", cell)
        col, row = m.group(1), int(m.group(2))
        k = kural.get((rol, sh, col))
        if k is not None:
            rr, s2, c2, off = k
            sp = self.raws[rr].get(s2)
            hv = sp.h.get((row + off, c2)) if (sp is not None and row + off >= 1) else None
            # sıfır değer ancak RAW'da açıkça yazılı bir sıfıra bağlanır (boş hücreye değil)
            if hv is not None and _esit(hv, v) and not (v == 0 and not isinstance(hv, (int, float))):
                return (rr, s2, row + off, c2), "kural"
        ad = self.aday(rol, v)
        if len(ad) == 1:
            return ad[0][0:4], "tek_deger"
        if isinstance(v, (int, float)) and v == 0 and k is not None:
            return None, "sifir_kurala_uymadi"
        return None, ("cok_aday" if ad else "bulunamadi")


def kurallar_oku(path) -> dict:
    import yaml
    d = yaml.safe_load(open(path, encoding="utf-8")) or {}
    out = {}
    for k, f in d.items():
        sh, cell = str(k).rsplit("!", 1)
        out[(sh, cell)] = str(f)
    return out


def ogren(model_alt, raw_yollari: dict, yil: int, ay: int, ara_yollari: dict | None = None,
          kurallar: dict | None = None, baglama=None) -> dict:
    """baglama(S, dis, aralar, raws) → (ek kurallar, bulgular): yıllık ara dosyaların koşu ayını haftalık RAW'lara
    bağlayan kurallar (haftalik_baglama); ara dosyaların bağlantı listesine ek yapabilir. Bulgular sonuçta
    "baglama_bulgulari" anahtarıyla döner (tarife yazılmaz)."""
    S, dis = model_alt_oku(model_alt)
    raws = {rol: konum.oku(p) for rol, p in raw_yollari.items() if p}
    aralar = {rol: model_alt_oku(p) for rol, p in (ara_yollari or {}).items() if p}
    bag_bul = []
    if baglama is not None:
        ek, bag_bul = baglama(S, dis, aralar, raws)
        kurallar = {**(kurallar or {}), **ek}
    der = Derleyici(S, dis, aralar, kurallar)
    hedefler = []
    for sayfa in SAYFALAR:
        col = ay_kolonu(S, sayfa, yil, ay)
        for cell, (f, v) in S[sayfa].items():
            m = re.fullmatch(rf"{col}(\d+)", cell)
            if not m or int(m.group(1)) < 8:
                continue
            if f is None and not isinstance(v, (int, float)):
                continue
            der.kapanis(sayfa, cell)
            hedefler.append((sayfa, cell))
    g = lambda x: konum.genellestir(x, yil, ay)

    def etiket_loc(rr, s2, r2, c2, why, ek):
        sp = raws[rr][s2]
        se, ke = sp.etiket(r2, c2)
        return {"rol": rr, "sayfa": g(s2), "satir": [g(x) for x in se], "kolon": [g(x) for x in ke],
                "sira": sp.sira(r2, c2), "yol": why, **ek}

    # 1) Model Alt önbelleğiyle bağlanacak yapraklar (ara dosya verilmediyse)
    onb_yap = {lc: y for lc, y in der.yaprak.items() if y[0] == "onbellek"}
    yaprak_bilgi = {}
    for lc, (_t, ext, sh, cell) in onb_yap.items():
        ad, onb = dis.get(ext, ("?", {}))
        yaprak_bilgi[lc] = (kitap_rolu(ad), sh, cell, onb.get((sh, cell)))
    bag = Baglayici(raws)
    kural = bag.kural_ogren([x for x in yaprak_bilgi.values() if x[0]])
    loc, neden = {}, collections.Counter()
    for lc, (rol, sh, cell, v) in yaprak_bilgi.items():
        if rol is None:
            continue
        hit, why = bag.bagla(rol, sh, cell, v, kural)
        neden[why] += 1
        if hit is None:
            loc[lc] = {"cozulemedi": why, "ara": [rol, sh, cell]}
            continue
        loc[lc] = etiket_loc(*hit, why, {"ara": [rol, sh, cell]})
    # 2) Ara dosyanın RAW'a doğrudan bağlantısı: adres belli, etiketle yazılır
    for lc, y in der.yaprak.items():
        if y[0] == "raw":
            _t, rol, sh, cell, onb = y
            if rol not in raws or sh not in raws.get(rol, {}):
                loc[lc] = {"cozulemedi": f"girdi_yok:{rol}", "ara": [rol, sh, cell]}
                neden["girdi_yok"] += 1
                continue
            m = re.match(r"([A-Z]+)(\d+)", cell)
            r2, c2 = int(m.group(2)), column_index_from_string(m.group(1))
            hv = raws[rol][sh].h.get((r2, c2))
            why = "adres" if (onb is None or _esit(hv, onb)) else "adres_deger_farkli"
            neden[why] += 1
            loc[lc] = etiket_loc(rol, sh, r2, c2, why, {"kaynak": [rol, sh, cell]})
        elif y[0] == "vlookup":
            _t, rol, sh, anahtar, kc, vc, iferror = y
            neden["vlookup"] += 1
            loc[lc] = {"tur": "vlookup", "rol": rol, "sayfa": g(sh), "anahtar": anahtar, "anahtar_kolon": kc,
                       "deger_kolon": vc, "bulunmazsa_sifir": bool(iferror), "yol": "vlookup"}
            if rol not in raws:
                loc[lc] = {"cozulemedi": f"girdi_yok:{rol}", "ara": [rol, sh, anahtar]}
    # hedeflerin türü
    tarif_hedef, ic_gerekli, l_gerekli = [], set(), set()
    coz_hedef = collections.defaultdict(list)
    tur_say = collections.Counter()
    for sayfa, cell in hedefler:
        icler, ls = der.bagimlilar(sayfa, cell)
        sorun = set(der.sorun.get((sayfa, cell), set()))
        cozulemeyen = [x for x in ls if "cozulemedi" in loc.get(x, {"cozulemedi": "rol_yok"})]
        for x in cozulemeyen:
            if x in loc:
                coz_hedef[x].append(f"{sayfa}!{cell}")
        if not ls:
            tur = "sablon"
        elif sorun or cozulemeyen:
            tur = "sablon"
        else:
            tur = "raw"
        tur_say[tur] += 1
        r = int(re.match(r"[A-Z]+(\d+)", cell).group(1))
        etk = [str(S[sayfa].get(f"{c}{r}", (None, ""))[1] or "").strip() for c in "BCDEFGH"]
        # satır numarası hücre adresi olarak tutulur ("V123"): tarifte yalın sayı durmaz
        h = {"sayfa": sayfa, "hucre": cell, "tur": tur}
        if tur == "raw":
            h["etiket"] = [e for e in etk if e]
        if tur == "sablon":
            h["neden"] = sorted(sorun) + (["cozulemeyen_yaprak"] if cozulemeyen else []) + ([] if ls else ["ara_dosya_yok"])
        else:
            ic_gerekli |= icler
            l_gerekli |= ls
        tarif_hedef.append(h)
    ay_kol = {s: ay_kolonu(S, s, yil, ay) for s in SAYFALAR}
    ic = {f"{s}!{c}": der.ic[(s, c)] for (s, c) in sorted(ic_gerekli) if der.ic.get((s, c))}
    # formüllerdeki ay kolonu: koşuda tarif başka aya uygulanırken kolon harfi değişmez; Model Alt hücre
    # adresleri yalnız tarifin içindeki sanal adreslerdir.
    return {
        "surum": 1,
        "ogrenilen_ay": f"{yil}-{ay:02d}",
        "ay_kolonu": ay_kol,
        "hedefler": tarif_hedef,
        "ic": ic,
        "yapraklar": {k: loc[k] for k in sorted(l_gerekli, key=lambda x: (len(x), x)) if k in loc},
        "kurallar": sorted(f"{s}!{c}" for s, c in der.kural_kullanildi),
        "ozet": {"hedef_turu": dict(tur_say), "yaprak_baglama": dict(neden)},
        "baglama_bulgulari": bag_bul,
        "cozulemeyen": [{"ara": loc[x].get("ara"), "neden": loc[x]["cozulemedi"], "hedefler": sorted(set(h))}
                        for x, h in sorted(coz_hedef.items())],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Örnek Model Alt'tan tarif öğren")
    ap.add_argument("--model-alt", required=True)
    ap.add_argument("--forecast-raw", required=True)
    ap.add_argument("--hammadde-raw", required=True)
    ap.add_argument("--uretim-raw", required=True)
    ap.add_argument("--gaz", required=True)
    ap.add_argument("--forecast-aylik-raw", help="aylık n+m Forecast RAW (isteğe bağlı)")
    ap.add_argument("--star-model", help="STAR Financial Model .xlsb (isteğe bağlı)")
    ap.add_argument("--ara-forecast", help="Forecast ara dosyası (Satış ve Ticari Bütçe); öğrenmede zinciri izlemek için")
    ap.add_argument("--ara-hammadde", help="Hammadde planı ara dosyası")
    ap.add_argument("--ara-uretim", help="Üretim planı ara dosyası")
    ap.add_argument("--kurallar", help="ara dosya formülünün yerine geçen kurallar (config/model_alt_kurallar.yaml)")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    t = ogren(a.model_alt, {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw,
                            "gaz": a.gaz, "forecast_aylik": a.forecast_aylik_raw, "star": a.star_model},
              a.year, a.month, {"forecast": a.ara_forecast, "hammadde": a.ara_hammadde, "uretim": a.ara_uretim},
              kurallar_oku(a.kurallar) if a.kurallar else None)
    ozet = t.pop("ozet")                 # sayımlar tarife yazılmaz (tarif rakamsız durur)
    t.pop("baglama_bulgulari", None)
    Path(a.out).write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    print("hedef türü:", ozet["hedef_turu"])
    print("yaprak bağlama:", ozet["yaprak_baglama"])


if __name__ == "__main__":
    sys.exit(main())

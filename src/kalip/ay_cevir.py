"""Aylık modeli koşu ayına çevirir (formül kalıbı olarak).

1. Forecast başlangıcı: Controls sayfasında "Start of forecast periods" etiketli satırın değeri koşu ayının
   ilk günü olur.
2. Açılış stoğu: stok girdisi sayfasındaki ("Inv Inputs") stok raporu başvuruları koşu ayından önceki ayın
   raporlarına yeniden bağlanır. Raporun kolonları aydan aya kayar; kolon, rolüyle bulunur:
   - modelde F kolonundaki tek hücre bağlantıları "miktar", G kolonundakiler "birim maliyet" rolünü verir
     (rapor sayfası ve eski kolon başına çoğunluk);
   - yeni raporda rol, başlık satırındaki etiketten okunur ("Stok Mk" → miktar, "Birim Maliy" → birim
     maliyet; birden çok varsa en sağdaki, yani özet bloğu).
   Satırlar korunur; satırdaki ürün adı modeldeki ürün adıyla tutmazsa Warning.
Rolü bulunamayan kolon başvurusu Blocker'dır (sessiz bırakılmaz).
"""
from __future__ import annotations

import collections
import datetime as dt
import re
import unicodedata

from openpyxl.utils import column_index_from_string, get_column_letter

from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_kod import girdi

STOK_SAYFASI = "Inv Inputs"
STOK_KITAP = re.compile(r"Stok Envanter Raporu", re.I)
ROL_ETIKET = (("miktar", re.compile(r"Stok\s*Mk", re.I)), ("tutar", re.compile(r"Stok\s*Tut", re.I)),
              ("birim", re.compile(r"Birim\s*Maliy|Stok\s*Bir", re.I)))
BASLIK_SATIRI_EN_COK = 5
_DIS_REF = re.compile(r"('?\[(\d+)\]((?:[^'!]|'')+)'?!)(\$?)([A-Z]+)(\$?)(\d+)(?::(\$?)([A-Z]+)(\$?)(\d+))?")


def _seri(d: dt.date) -> float:
    from openpyxl.utils.datetime import to_excel
    return float(to_excel(dt.datetime(d.year, d.month, d.day)))


def _sade(s) -> str:
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]", "", s)


def forecast_baslangici(sayfalar: dict, yil: int, ay: int) -> list[Issue]:
    c = sayfalar.get("Controls", {})
    hedef = [ref for ref, (_f, v) in c.items() if isinstance(v, str) and v.strip().lower() == "start of forecast periods"]
    if len(hedef) != 1:
        return [Issue(BLOCKER, "kalip_baslangic", "Controls'ta 'Start of forecast periods' satırı tek değil")]
    satir = re.sub(r"\D", "", hedef[0])
    adaylar = [ref for ref, (f, v) in c.items() if re.sub(r"\D", "", ref) == satir and isinstance(v, (int, float))
               and not isinstance(v, bool)]
    if len(adaylar) != 1:
        return [Issue(BLOCKER, "kalip_baslangic", "forecast başlangıç değeri bulunamadı")]
    ref = adaylar[0]
    eski = c[ref][1]
    c[ref] = (None, _seri(dt.date(yil, ay, 1)))
    return [Issue(INFO, "kalip_baslangic", f"forecast başlangıcı koşu ayına alındı (eskisi {eski != c[ref][1] and 'farklıydı' or 'aynıydı'})",
                  f"Controls!{ref}")]


def _rapor_rolleri(rapor_sayfalari: dict) -> dict:
    """{sayfa: {rol: kolon harfi}} – başlık satırındaki etiketlerden; en sağdaki eşleşme."""
    out = {}
    for sh, cells in rapor_sayfalari.items():
        roller = {}
        for ref, (_f, v) in cells.items():
            m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
            if not m or int(m.group(2)) > BASLIK_SATIRI_EN_COK or not isinstance(v, str):
                continue
            for rol, kalip in ROL_ETIKET:
                if kalip.search(v):
                    c = column_index_from_string(m.group(1))
                    if c > roller.get(rol, 0):
                        roller[rol] = c
        out[sh] = {r: get_column_letter(c) for r, c in roller.items()}
    return out


def _urun_kolonu(rapor_cells: dict, rol_kolonu: str) -> str | None:
    """Rapor özet bloğunda ürün adı kolonu: rol kolonunun solundaki son 'ÜRÜN ADI' başlıklı kolon."""
    sinir = column_index_from_string(rol_kolonu)
    en = None
    for ref, (_f, v) in rapor_cells.items():
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        if m and int(m.group(2)) <= BASLIK_SATIRI_EN_COK and isinstance(v, str) and "ÜRÜN ADI" in v.upper():
            c = column_index_from_string(m.group(1))
            if c < sinir and (en is None or c > en):
                en = c
    return get_column_letter(en) if en else None


def _kolonlar(mt) -> list[str]:
    return [mt.group(5)] + ([mt.group(9)] if mt.group(9) else [])


def eski_rolleri(inv: dict, stok_n: set) -> dict:
    """{(kitap no, rapor sayfası): {kolon: rol}} – modelin stok sayfası formüllerinden (bkz. stok_baglantilari)."""
    miktar, g_kol = collections.defaultdict(set), collections.defaultdict(set)
    tutar, bolen = collections.defaultdict(set), collections.defaultdict(set)
    gler = []
    for ref, (f, _v) in inv.items():
        if not isinstance(f, str) or "[" not in f:
            continue
        kol = re.match(r"[A-Z]+", ref).group(0)
        if kol not in ("F", "G"):
            continue
        for mt in _DIS_REF.finditer(f):
            n = int(mt.group(2))
            if n not in stok_n:
                continue
            k = (n, mt.group(3).replace("''", "'"))
            for c in _kolonlar(mt):
                (miktar if kol == "F" else g_kol)[k].add(c)
        if kol == "G":
            gler.append(f)
    for f in gler:
        ms = [mt for mt in _DIS_REF.finditer(f) if int(mt.group(2)) in stok_n]
        for a, b in zip(ms, ms[1:]):
            if f[a.end():b.start()].strip() != "/" or a.group(9) or b.group(9) or a.group(7) != b.group(7):
                continue
            ka, kb = (int(a.group(2)), a.group(3).replace("''", "'")), (int(b.group(2)), b.group(3).replace("''", "'"))
            if ka == kb and a.group(5) != b.group(5):
                tutar[ka].add(a.group(5))
                bolen[ka].add(b.group(5))
    out = {}
    for k in set(miktar) | set(g_kol):
        roller = {c: "miktar" for c in miktar[k] | bolen[k]}      # tutar / miktar: bölen miktardır
        for c in g_kol[k] - set(roller):
            roller[c] = "tutar" if c in tutar[k] else "birim"
        out[k] = roller
    return out


def stok_baglantilari(sayfalar: dict, model_xlsx, raporlar: dict) -> list[Issue]:
    """raporlar: {dosya yolu: {sayfa: {hücre: (formül, değer)}}} – koşu ayından önceki ayın stok raporları."""
    bul = []
    inv = sayfalar.get(STOK_SAYFASI)
    if inv is None:
        return [Issue(BLOCKER, "kalip_stok", f"{STOK_SAYFASI} sayfası yok")]
    kit = girdi.dis_kitaplar(model_xlsx)
    import urllib.parse
    stok_n = {n for n, k in kit.items() if STOK_KITAP.search(urllib.parse.unquote(k.get("hedef", "") or ""))}
    # 1) eski kolonların rolü, stok sayfasındaki formüllerin yapısından:
    #    F kolonundaki formüllerde geçen rapor kolonları "miktar"; yalnız G'de geçenlerden, aynı satırdaki bir
    #    miktar hücresine bölünen kolon "tutar" (tutar / miktar), kalanı "birim".
    eski_rol = eski_rolleri(inv, stok_n)
    # 2) yeni raporların rolleri; kitap, okunan sayfa adlarıyla eşlenir (girdi.esle gibi tek aday)
    yeni = {}
    for n in stok_n:
        gerek = {sh for (k, sh) in eski_rol if k == n}
        if not gerek:
            continue
        aday = [p for p, ss in raporlar.items() if gerek <= set(ss)]
        if len(aday) > 1:                           # aynı sayfa adlı raporlar: dönemden bağımsız ad kökü
            kok = girdi.ad_koku(kit[n].get("hedef", ""))
            aday = [p for p in aday if girdi.ad_koku(p) == kok] or aday
        if len(aday) != 1:
            bul.append(Issue(BLOCKER, "kalip_stok_rapor", f"stok raporu bulunamadı ya da tek değil ({len(aday)})",
                             ", ".join(sorted(gerek))))
            continue
        yeni[n] = (aday[0], _rapor_rolleri({sh: raporlar[aday[0]][sh] for sh in gerek}))
    # 3) formülleri yeniden yaz
    degisen, rolsuz, ad_tutmayan, rolsuz_rapor, eslesme, ayni_duzen = 0, set(), [], set(), [], set()

    def cevir(mt):
        n, sh = int(mt.group(2)), mt.group(3).replace("''", "'")
        if n not in yeni or (n, sh) not in eski_rol:
            return mt.group(0)
        roller = yeni[n][1].get(sh, {})
        if not roller:                              # raporda rol başlığı yok: düzen sabit sayılır, kolon korunur
            rolsuz_rapor.add(f"{sh}")
            return mt.group(0)
        # bilinen rollerin hepsi aynı kolonda kalıyorsa rapor düzeni değişmemiştir: hiçbir kolon değişmez
        if all(roller.get(r) == c for c, r in eski_rol[(n, sh)].items()):
            ayni_duzen.add(sh)
            return mt.group(0)

        def kol(c):
            r = eski_rol[(n, sh)].get(c)
            if r is None:
                # aynı satırdaki eşi rolden çıkar: eski rol kolonları arasındaki konuma göre
                rolsuz.add(f"{sh}!{c}")
                return c
            if r not in roller:
                rolsuz.add(f"{sh}!{c}:{r}")
                return c
            return roller[r]
        s = f"{mt.group(1)}{mt.group(4)}{kol(mt.group(5))}{mt.group(6)}{mt.group(7)}"
        if mt.group(9):
            s += f":{mt.group(8)}{kol(mt.group(9))}{mt.group(10)}{mt.group(11)}"
        return s
    for ref, (f, v) in list(inv.items()):
        if not isinstance(f, str) or "[" not in f:
            continue
        f2 = _DIS_REF.sub(cevir, f)
        if f2 != f:
            inv[ref] = (f2, v)
            degisen += 1
            # ürün adı denetimi (tek hücre bağlantılarında)
            m = girdi._TEK.match(f2)
            if m and int(m.group("n")) in yeni:
                rpath, roller = yeni[int(m.group("n"))]
                sh = m.group("sh").replace("''", "'")
                uk = _urun_kolonu(raporlar[rpath][sh], m.group("c"))
                if uk:
                    rapor_ad = raporlar[rpath][sh].get(f"{uk}{m.group('r')}", (None, None))[1]
                    r = re.sub(r"\D", "", ref)
                    model_ad = inv.get(f"D{r}", (None, None))[1]
                    if rapor_ad is None or str(rapor_ad).strip() == "":
                        ad_tutmayan.append(f"{ref}: model '{model_ad}' / rapor satırı boş")
                    else:
                        eslesme.append(f"{ref}: {model_ad} ↔ {rapor_ad}")
    bul.append(Issue(INFO, "kalip_stok", f"{degisen} stok bağlantısı koşu ayının raporlarına çevrildi"))
    if rolsuz:
        bul.append(Issue(BLOCKER, "kalip_stok_rol", f"{len(rolsuz)} rapor kolonunun rolü bulunamadı",
                         "; ".join(sorted(rolsuz))))
    if ayni_duzen:
        bul.append(Issue(INFO, "kalip_stok_ayni_duzen", "rapor düzeni değişmemiş (bilinen roller aynı kolonda); kolonlar korundu",
                         ", ".join(sorted(ayni_duzen))))
    if rolsuz_rapor:
        bul.append(Issue(WARNING, "kalip_stok_duzen", "raporda miktar/birim maliyet başlığı yok; kolonlar modeldeki gibi "
                         "korundu (rapor düzeninin aydan aya aynı olduğu varsayılmadı, kontrol edilmeli)",
                         ", ".join(sorted(rolsuz_rapor))))
    if ad_tutmayan:
        bul.append(Issue(WARNING, "kalip_stok_ad", f"{len(ad_tutmayan)} bağlantıda rapor satırı boş (satır kaymış olabilir)",
                         "; ".join(ad_tutmayan)))
    if eslesme:
        bul.append(Issue(INFO, "kalip_stok_eslesme", f"{len(eslesme)} bağlantının model ↔ rapor ürün adı (gözden geçirmek için)",
                         "; ".join(eslesme)))
    return bul


ITHAL_ETILEN = {"sayfa": "M-Op Inputs", "alim_sayfasi": "M-Purchases", "ithal": "Imported Ethylene",
                "kendi": "Ethylene", "grup": "Raw Materials", "urun_grubu": "Products", "ana_urun": "LDPE"}


def _satir(ref: str) -> int:
    return int(re.sub(r"\D", "", ref))


def ithal_etilen_katsayisi(sayfalar: dict, kolon: str | None, c: dict = ITHAL_ETILEN) -> list[Issue]:
    """İthal etilen tüketim katsayısı (kullanıcı kararı 15.12.2026; açık soru #122'yi kapatır).

    İthal etilen üretime gönderilmek için alınır ve AYPE (LDPE) tesisinde tüketilir: katsayı = koşu ayının ithal
    etilen alım miktarı / tesisin ana ürün üretimi. Tesisin kendi etilen katsayısı = Model Alt'ın toplam etilen katsayısı − ithal katsayı (manuel
    modeldeki formül). Satırlar adresle değil modelin kendi etiketleriyle bulunur."""
    if not kolon:
        return [Issue(WARNING, "kalip_ithal_etilen", "koşu ayı kolonu bilinmiyor; ithal etilen katsayısı kuralı uygulanmadı")]
    op, al = sayfalar.get(c["sayfa"], {}), sayfalar.get(c["alim_sayfasi"], {})
    etiket = lambda cells, col, r: cells.get(f"{col}{r}", (None, None))[1]
    urun_satiri = lambda r: next((x for x in range(r - 2, max(r - 80, 0), -1) if etiket(op, "F", x) == c["urun_grubu"]), None)
    # ithal etilen satırı birkaç tesiste vardır; kural, ana ürünü `ana_urun` olan tesise uygulanır
    ithal = sorted(r for r in (_satir(ref) for ref, (_f, v) in op.items() if ref.startswith("D") and ref[1:].isdigit()
                               and v == c["ithal"] and etiket(op, "F", _satir(ref)) == c["grup"])
                   if urun_satiri(r) is not None and etiket(op, "D", urun_satiri(r)) == c["ana_urun"])
    alim = sorted(_satir(ref) for ref, (_f, v) in al.items() if ref.startswith("D") and ref[1:].isdigit() and v == c["ithal"])
    if len(ithal) != 1 or not alim:
        return [Issue(WARNING, "kalip_ithal_etilen", "ithal etilen satırı modelde tek değil ya da alım satırı yok; kural uygulanmadı")]
    r = ithal[0]
    kendi = r - 1
    uretim = urun_satiri(r)
    f_kendi = op.get(f"{kolon}{kendi}", (None, None))[0]
    if etiket(op, "D", kendi) != c["kendi"] or not (isinstance(f_kendi, str) and "[" in f_kendi):
        return [Issue(WARNING, "kalip_ithal_etilen", "ithal etilen satırının çevresi beklenen yapıda değil; kural uygulanmadı",
                      f"{c['sayfa']}!{kolon}{r}")]
    eski = f_kendi if f"{kolon}{r}" not in f_kendi else f_kendi.rsplit("-", 1)[0]     # önceden uygulanmışsa yinelenmez
    op[f"{kolon}{r}"] = (f"=IFERROR('{c['alim_sayfasi']}'!{kolon}{alim[0]}/{kolon}{uretim},0)", None)
    op[f"{kolon}{kendi}"] = (f"{eski}-{kolon}{r}", None)
    return [Issue(INFO, "kalip_ithal_etilen", "ithal etilen katsayısı = alım miktarı / ana ürün üretimi; kendi etilen = toplam − ithal",
                  f"{c['sayfa']}!{kolon}{kendi}, {kolon}{r} ← {c['alim_sayfasi']}!{kolon}{alim[0]} / {kolon}{uretim}")]


def miktar_ekle(sayfalar: dict, ekler: dict) -> list[Issue]:
    """Giriş hücrelerine miktar ekler (eksi stoğu kapatmak için; kullanıcı kararı 15.12.2026).
    ekler: {(sayfa, hücre): miktar} – açılış stoğu ya da alım miktarı hücreleri. Formül varsa korunur, üstüne eklenir."""
    for (sayfa, ref), x in ekler.items():
        cells = sayfalar.setdefault(sayfa, {})
        f, v = cells.get(ref, (None, None))
        if isinstance(f, str) and f.startswith("="):
            cells[ref] = (f"=({f[1:]})+{x!r}", None)
        else:
            cells[ref] = (None, (v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0) + x)
    return []


def uygula(sayfalar: dict, model_xlsx, yil: int, ay: int, raporlar: dict, kolon: str | None = None) -> list[Issue]:
    return (forecast_baslangici(sayfalar, yil, ay) + stok_baglantilari(sayfalar, model_xlsx, raporlar)
            + ithal_etilen_katsayisi(sayfalar, kolon))

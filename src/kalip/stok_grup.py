"""Açılış stoğu gruplaması: raporun özet bloğundaki satır aralıklarıyla değil, malzemelerden (kullanıcı kararı 17.12.2026).

Mamul ve yarımamul stok raporlarının özet sayfasında üç blok vardır:
- sol blok: malzeme düzeyi (malzeme kodu, tanım, miktar, tutar);
- eşleme: malzemenin ürün adı (mamulde sol blokla aynı satırda "ÜRÜN ADI1" kolonu; yarımamulde ayrı bir
  kod → ürün listesi);
- sağ blok (özet): ürün adı, miktar, tutar, birim maliyet – sol bloktan ürün adına göre toplanmış.
Model, açılış stoğunu sağ bloğun SATIR ARALIKLARINDAN okur (ör. bir grubun satırlarının toplamı). Satır sırası
değişirse ya da yeni malzeme ürün listesinde yoksa model sessizce yanlış toplar. Bu modül, modelin her açılış
satırının hangi ürünleri topladığını kalıbın kendi formüllerinden çıkarır; miktarı ve birim maliyeti sol
bloktaki malzemelerden yeniden toplar ve stok sayfasına değer olarak yazar. Rapor özetiyle fark bildirilir.
Ürün adı bulunamayan malzeme Warning'dir; hiçbir gruba konmaz (hangi gruba gideceğini ekip söyler).
Rakam yazılmaz; sütunlar başlıktan bulunur, bulunamazsa satır değiştirilmez ve bildirilir.
"""
from __future__ import annotations

import re
import unicodedata

from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

from ..common import BLOCKER, INFO, WARNING, Issue
from .ay_cevir import _DIS_REF, BASLIK_SATIRI_EN_COK, STOK_SAYFASI

URUN = "ÜRÜN ADI1"
_MK = re.compile(r"Stok\s*Mk", re.I)
_TUT = re.compile(r"Stok\s*Tut", re.I)
_BIR = re.compile(r"Birim", re.I)
_KUR = re.compile(r"/\s*\$?([A-Z]+)\$?(\d+)\s*,")       # IFERROR(T3/S3/$U$1,0) → U1


def ad(s) -> str:
    s = unicodedata.normalize("NFC", str(s or "")).replace("\xa0", " ")
    return " ".join(s.split()).upper()


def _sayi(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _hucre(cells, c: int, r: int):
    return cells.get(f"{gl(c)}{r}", (None, None))


def bloklar(cells: dict) -> dict | None:
    """Başlıktan blok kolonları. Döner: {kod, tanim, mk, tut, sag_urun, sag_mk, sag_tut, sag_bir, esle: (kod, urun),
    kur: değer, ilk_satir} ya da None (yapı tanınmadı)."""
    bas = {}
    for ref, (_f, v) in cells.items():
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        if m and int(m.group(2)) <= BASLIK_SATIRI_EN_COK and isinstance(v, str):
            bas.setdefault(int(m.group(2)), {})[ci(m.group(1))] = v.strip()
    for r, row in sorted(bas.items()):
        kodlar = [c for c, t in row.items() if t == "Malzeme"]
        mk = sorted(c for c, t in row.items() if _MK.search(t))
        tut = sorted(c for c, t in row.items() if _TUT.search(t))
        urun = sorted(c for c, t in row.items() if ad(t) == ad(URUN))
        bir = sorted(c for c, t in row.items() if _BIR.search(t))
        if not (kodlar and mk and tut and urun and bir):
            continue
        k = {"kod": min(kodlar), "mk": mk[0], "tut": tut[0], "sag_urun": urun[-1], "ilk_satir": r + 1}
        k["sag_mk"] = min((c for c in mk if c > k["sag_urun"]), default=None)
        k["sag_tut"] = min((c for c in tut if c > k["sag_urun"]), default=None)
        k["sag_bir"] = min((c for c in bir if c > k["sag_urun"]), default=None)
        k["tanim"] = k["kod"] + 1
        if None in (k["sag_mk"], k["sag_tut"], k["sag_bir"]) or k["mk"] >= k["sag_urun"]:
            return None
        # eşleme: sol blokla aynı satırdaki ÜRÜN ADI1 (mamul) ya da sol ile sağ blok arasında kod → ürün listesi
        orta = [c for c in urun if k["tut"] < c < k["sag_urun"]]
        if orta:
            k["esle"] = ("satir", orta[0])
        else:
            sol_kod = {int(_sayi(_hucre(cells, k["kod"], rr)[1])) for rr in range(k["ilk_satir"], k["ilk_satir"] + 2000)
                       if _sayi(_hucre(cells, k["kod"], rr)[1]) is not None}
            en, en_c = 0, None
            for c in range(k["tut"] + 1, k["sag_urun"] - 1):
                # kod kolonu: sol bloğun kodlarını taşır VE sağındaki kolon ürün adıdır (metin)
                say = sum(1 for rr in range(k["ilk_satir"], k["ilk_satir"] + 2000)
                          if _sayi(_hucre(cells, c, rr)[1]) is not None and int(_hucre(cells, c, rr)[1]) in sol_kod
                          and isinstance(_hucre(cells, c + 1, rr)[1], str))
                if say > en:
                    en, en_c = say, c
            if not en_c or en < len(sol_kod) // 2:
                return None
            k["esle"] = ("liste", en_c)
        son = max(int(re.sub(r"\D", "", ref)) for ref in cells)
        sag_grup = {ad(_hucre(cells, k["sag_urun"] + 1, rr)[1]) for rr in range(k["ilk_satir"], son + 1)
                    if isinstance(_hucre(cells, k["sag_urun"] + 1, rr)[1], str)}
        en, k["grup"] = 0, None
        for c in range(k["esle"][1] + 1, k["sag_urun"]):
            say = sum(1 for rr in range(k["ilk_satir"], son + 1)
                      if isinstance(_hucre(cells, c, rr)[1], str) and ad(_hucre(cells, c, rr)[1]) in sag_grup)
            if say > en:
                en, k["grup"] = say, c
        f = _hucre(cells, k["sag_bir"], k["ilk_satir"])[0]
        m = _KUR.search(f or "") if isinstance(f, str) else None
        kur = _sayi(cells.get(f"{m.group(1)}{m.group(2)}", (None, None))[1]) if m else None
        if not kur:
            return None
        k["kur"] = kur
        return k
    return None


def malzemeler(cells: dict, k: dict) -> list[dict]:
    """Sol bloktaki malzemeler: {kod, tanim, urun (eşlemeden, yoksa None), mk, tut}."""
    son = max(int(re.sub(r"\D", "", ref)) for ref in cells) if cells else 0
    liste = {}
    if k["esle"][0] == "liste":
        c = k["esle"][1]
        for rr in range(k["ilk_satir"], son + 1):
            kod = _sayi(_hucre(cells, c, rr)[1])
            u = _hucre(cells, c + 1, rr)[1]
            if kod is not None and isinstance(u, str) and u.strip() and not u.startswith("#"):
                liste.setdefault(int(kod), u)
    grup = {}
    if k.get("grup"):
        for rr in range(k["ilk_satir"], son + 1):
            u = _hucre(cells, k["esle"][1] + (k["esle"][0] == "liste"), rr)[1]   # liste: kod kolonunun sağı ürün
            g = _hucre(cells, k["grup"], rr)[1]
            if isinstance(u, str) and isinstance(g, str):
                grup.setdefault(ad(u), ad(g))
    out = []
    for rr in range(k["ilk_satir"], son + 1):
        kod = _sayi(_hucre(cells, k["kod"], rr)[1])
        mk = _sayi(_hucre(cells, k["mk"], rr)[1])
        if kod is None or mk is None:
            continue
        if k["esle"][0] == "satir":
            u = _hucre(cells, k["esle"][1], rr)[1]
        else:
            u = liste.get(int(kod))
        u = u if isinstance(u, str) and u.strip() and not u.strip().startswith("#") else None
        out.append({"kod": int(kod), "tanim": _hucre(cells, k["tanim"], rr)[1], "urun": u, "mk": mk,
                    "grup": grup.get(ad(u)) if u else None,
                    "tut": _sayi(_hucre(cells, k["tut"], rr)[1]) or 0.0, "satir": rr})
    return out


def uygula(sayfalar: dict, model_xlsx, raporlar: dict) -> list[Issue]:
    """Stok sayfasının mamul/yarımamul açılış satırlarını malzemelerden yeniden toplar (bkz. modül açıklaması).
    `raporlar`: {dosya: {sayfa: {hücre: (formül, değer)}}} – ay_cevir'in bağladığı koşu ayının raporları.
    ay_cevir.stok_baglantilari'ndan SONRA çağrılır (formüller yeni raporlara bağlıdır)."""
    from ..model_kod import girdi
    import urllib.parse
    inv = sayfalar.get(STOK_SAYFASI)
    if inv is None:
        return []
    kit = girdi.dis_kitaplar(model_xlsx)
    # kitap no → (rapor yolu, sayfa) : sayfa adı ve dosya adı kökü tek aday olmalı (ay_cevir ile aynı ilke)
    yapilar = {}
    for p, ss in raporlar.items():
        for sh, cells in ss.items():
            k = bloklar(cells)
            if k:
                yapilar[(p, sh)] = (k, malzemeler(cells, k), cells)
    kitap_rapor = {}
    for n, kk in kit.items():
        hedef = urllib.parse.unquote(kk.get("hedef", "") or "")
        aday = [(p, sh) for (p, sh) in yapilar if sh in kk.get("sayfalar", [])
                and girdi.ad_koku(p) == girdi.ad_koku(hedef)]
        if len(aday) == 1:
            kitap_rapor[n] = aday[0]
    bul, degisen, farklar, atlanan = [], [], [], []
    kullanilan = {key: set() for key in yapilar}
    for ref, (f, _v) in sorted(inv.items()):
        if not (isinstance(f, str) and ref.startswith("F") and "[" in f):
            continue
        refs = list(_DIS_REF.finditer(f))
        ilgili = [mt for mt in refs if int(mt.group(2)) in kitap_rapor
                  and mt.group(3).replace("''", "'") == kitap_rapor[int(mt.group(2))][1]]
        if not ilgili:
            continue
        satir = re.sub(r"\D", "", ref)
        etiket = inv.get(f"D{satir}", (None, None))[1]
        kalan = _DIS_REF.sub("", f)
        if len(ilgili) != len(refs) or not re.fullmatch(r"[=+\s(),]*(?:SUM[=+\s(),]*)*", kalan.replace("SUM", "SUM")):
            atlanan.append(f"{ref} ({etiket})")
            continue
        urunler, rapor_mk = set(), 0.0
        for mt in ilgili:
            key = kitap_rapor[int(mt.group(2))]
            k, _m, cells = yapilar[key]
            r1 = int(mt.group(7))
            r2 = int(mt.group(11)) if mt.group(11) else r1
            for rr in range(r1, r2 + 1):
                u = _hucre(cells, k["sag_urun"], rr)[1]
                if isinstance(u, str) and u.strip():
                    urunler.add((key, ad(u)))
                rapor_mk += _sayi(_hucre(cells, k["sag_mk"], rr)[1]) or 0.0
        mk = tut_usd = 0.0
        for key, u in urunler:
            k, mlz, _c = yapilar[key]
            for m in mlz:
                if m["urun"] is not None and ad(m["urun"]) == u:
                    mk += m["mk"]
                    tut_usd += m["tut"] / k["kur"]
                    kullanilan[key].add(m["satir"])
        birim = tut_usd / mk if mk else 0.0
        inv[ref] = (None, mk)
        inv[f"G{satir}"] = (None, birim)
        degisen.append(ref)
        if abs(mk - rapor_mk) > 1e-6:
            farklar.append({"satir": ref, "kalem": etiket, "rapor_ozeti": rapor_mk, "malzemelerden": mk})
    # ürün adı olmayan ya da hiçbir açılış satırına girmeyen malzemeler
    adsiz, disarida, grubu_icerde = [], [], []
    ic_gruplar = {}
    for key, (k, mlz, _c) in yapilar.items():
        ic_gruplar[key] = {m["grup"] for m in mlz if m["satir"] in kullanilan[key] and m["grup"]} - {"OTHER"}
    for key, (k, mlz, _c) in yapilar.items():
        if not any(key == v for v in kitap_rapor.values()):
            continue
        for m in mlz:
            if abs(m["mk"]) < 1e-9:
                continue
            if m["urun"] is None:
                adsiz.append({"rapor": key[1], "kod": m["kod"], "tanim": m["tanim"], "miktar": m["mk"]})
            elif m["satir"] not in kullanilan[key]:
                x = {"rapor": key[1], "kod": m["kod"], "urun": m["urun"], "grup": m["grup"], "miktar": m["mk"]}
                (grubu_icerde if m["grup"] in ic_gruplar[key] else disarida).append(x)
    bul.append(Issue(INFO, "stok_grup", f"{len(degisen)} açılış stoğu satırı malzemelerden yeniden toplandı "
                     "(miktar ve birim maliyet; kullanıcı kararı 17.12.2026)", ", ".join(degisen),
                     {"farklar": farklar}))
    if farklar:
        bul.append(Issue(WARNING, "stok_grup_fark", f"{len(farklar)} açılış satırında raporun özet bloğu malzeme "
                         "toplamından farklı (özet bloğu ürün listesi ya da satır sırası)",
                         "; ".join(f"{x['satir']} {x['kalem']}" for x in farklar), {"farklar": farklar}))
    if adsiz:
        bul.append(Issue(WARNING, "stok_grup_adsiz", f"{len(adsiz)} malzemenin raporda ürün adı yok; hiçbir açılış "
                         "satırına girmedi (hangi gruba gideceği ekibe sorulur)",
                         "; ".join(f"{x['kod']} {x['tanim']}" for x in adsiz), {"malzemeler": adsiz}))
    if grubu_icerde:
        bul.append(Issue(WARNING, "stok_grup_eksik_urun", f"{len(grubu_icerde)} malzemenin ürün grubu modelin açılış "
                         "satırlarında var ama ürünü hiçbir açılış satırının listesinde yok; açılış stoğuna girmedi "
                         "(dahil edilip edilmeyeceği sorulur)",
                         "; ".join(f"{x['urun']} [{x['grup']}]" for x in grubu_icerde), {"malzemeler": grubu_icerde}))
    if disarida:
        bul.append(Issue(INFO, "stok_grup_disarida", f"{len(disarida)} malzeme modelin hiçbir açılış satırının ürün "
                         "listesinde değil (ör. kalite dışı ürünler); modelde olduğu gibi dışarıda kaldı",
                         "; ".join(sorted({x['urun'] for x in disarida})), {"malzemeler": disarida}))
    if atlanan:
        bul.append(Issue(WARNING, "stok_grup_atlandi", f"{len(atlanan)} açılış satırının formülü yalnız rapor "
                         "başvurusu ve toplamdan oluşmuyor; yeniden toplanmadı", "; ".join(atlanan)))
    return bul

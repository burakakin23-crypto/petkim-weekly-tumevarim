"""Yıllık (bütçe) ara dosyalarının koşu ayını haftalık RAW'lara bağlayan kurallar.

Yılda bir kez verilen yıllık dosyalar (Forecast, Hammadde Planı, Üretim Planı ara dosyaları ve Model Alt) bütün ayları
bütçe RAW'larına bağlar. Haftalık çalışmada yalnız koşu ayı haftanın RAW'larına bağlanır (kullanıcı, 24.12.2026:
"weekly mantığımız değişmiyor, yalnız yıl geçişimiz var"). Bu modül o bağlamayı, bir önceki yılın haftalık ara
dosyalarında görülen kalıpla ve kullanıcı kararlarıyla, ADRESLE DEĞİL ETİKETLE kurar ve `ogren.Derleyici`'nin kural
sözlüğü olarak verir ({(sayfa, hücre): formül}); haftalık RAW başvurusu 'RAW:<rol>:<sayfa>'!<hücre> biçimindedir.

- Forecast: koşu ayı bloğu (on bir kolon) haftalık Cost Model RAW'ından ürün adıyla aranır (VLOOKUP); alım miktarı
  = ticari satış miktarları toplamı (ticari ürünler stoksuz).
- Hammadde Planı: miktar satırları Hammadde Alım Planı'ndan satır adıyla; nafta "dışarıdan alım" miktar ve fiyatı
  aynı dosyanın dışarıdan alım bölümünden (KARAR_GUNLUGU 14.12.2026); fiyat satırları Cost Model RAW'ının hammadde
  fiyatları sayfasından satır adıyla (yalnız haftalık RAW'da değeri olan satır). STAR modeline giden hücreler
  yıllık dosyadaki gibi kalır (rol eşlemesiyle haftalık STAR modelinden okunur).
- Üretim Planı: ay sayfası yıllık dosyada bütçe RAW'ının aynı adlı sayfasına bağlıdır; haftalık RAW aynı düzende
  olduğu için bağlantı role göre haftalık RAW'a gider. `uretim_etiket_kontrolu` satır adlarını karşılaştırır.
- Doğalgaz ve elektrik fiyatı: Model Alt'ın koşu ayı hücreleri Gas Power dosyasından etiketle; hangi ayın fiyatının
  okunacağı çağırandan gelir (yıl geçişinde bir önceki yılın son ayı; kullanıcı, 24.12.2026).
Karşılığı bulunamayan satır bağlanmaz (yıllık dosyadaki değer kalır) ve bulguda listelenir; tahmin edilmez.
Rakam yazdırmaz.
"""
from __future__ import annotations

import datetime as dt
import re
import unicodedata

from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl

from ..common import BLOCKER, INFO, WARNING, Issue
from . import konum, ogren

FORECAST_SAYFA = "Satış ve Ticari Bütçe"
BLOK = 11                                   # bir ayın kolon sayısı
# blok içi sıra → haftalık RAW'da ürün adından (G) sonraki kolon sırası; None: alım miktarı = ticari satış miktarları
FORECAST_SIRA = (2, 2, None, 4, 5, 6, 7, 8, 9, 10, 11)
RAW_URUN, RAW_SON = "G", "Q"
RAW_BASLIK = ("Purchase Price", "Purchase QTY", "Sales Price Domestic", "Sales QTY Domestic", "Sales Price Export",
              "Sales QTY Export", "Sales Price Domestic", "Sales QTY Domestic", "Sales Price Export", "Sales QTY Export")
RAW_FIYAT_SAYFA = "Hammadde Fiyatları"
NAFTA = (("HAFIFNAFTA", "HAFIFNAFTADISARIDANALIM"), ("AGIRNAFTA", "AGIRNAFTADISARIDANALIM"))


def sade(s) -> str:
    s = unicodedata.normalize("NFKD", str(s or "").replace("ı", "i").replace("İ", "I")).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def _satir(ref: str) -> int:
    return int(re.sub(r"\D", "", ref))


def _kolon(ref: str) -> str:
    return re.match(r"[A-Z]+", ref).group(0)


def _tarih_kolonu(cells: dict, satir: int, yil: int, ay: int, ilk: int = 1) -> str | None:
    for ref, (_f, v) in cells.items():
        if _satir(ref) == satir and ci(_kolon(ref)) >= ilk and isinstance(v, dt.datetime) and (v.year, v.month) == (yil, ay):
            return _kolon(ref)
    return None


def forecast_raw_sayfasi(raw: dict, yil: int, ay: int) -> tuple[str | None, bool]:
    """Haftalık Cost Model RAW'ında ürün tablosu sayfası: (ad, düzenlenmiş mi)."""
    duz = f"Total {konum.AYLAR[ay - 1]} Düzenlenmiş"
    if duz in raw:
        return duz, True
    return (FORECAST_SAYFA, False) if FORECAST_SAYFA in raw else (None, False)


def forecast(S: dict, dis: dict, raw: dict, raw_ad: str, yil: int, ay: int) -> tuple[dict, dict, list[Issue]]:
    """Döner: (kurallar, dis_ek {no: (ad, {})}, bulgular)."""
    cells = S.get(FORECAST_SAYFA)
    if cells is None:
        return {}, {}, [Issue(BLOCKER, "hb_forecast_sayfa", f"yıllık Forecast dosyasında '{FORECAST_SAYFA}' sayfası yok")]
    ay_adi = konum.AYLAR[ay - 1]
    # ay blokları: başlığı en üstte olan tablo (sağdaki özet tablolarının ay başlıkları daha alt satırlardadır);
    # bloğun ilk kolonunda ürün adıyla arama (VLOOKUP) olmalı
    bas = sorted((_satir(ref), ci(_kolon(ref))) for ref, (_f, v) in cells.items()
                 if isinstance(v, str) and v.strip() == ay_adi and _satir(ref) <= 4)
    bas = [x for x in bas if x[0] == bas[0][0]] if bas else []
    if len(bas) != 1:
        return {}, {}, [Issue(BLOCKER, "hb_forecast_ay", f"'{ay_adi}' başlığı tek değil ({len(bas)})")]
    c0 = bas[0][1]
    sayfa, duzenlenmis = forecast_raw_sayfasi(raw, yil, ay)
    if sayfa is None:
        return {}, {}, [Issue(BLOCKER, "hb_forecast_raw", "haftalık Cost Model RAW'ında ürün tablosu sayfası yok")]
    sp = raw[sayfa]
    g = ci(RAW_URUN)
    bs = next((r for r in range(1, 9) if all(str(sp.h.get((r, g + 1 + j)) or "").strip() == t
                                             for j, t in enumerate(RAW_BASLIK))), None)
    if bs is None:
        return {}, {}, [Issue(BLOCKER, "hb_forecast_baslik", "haftalık RAW'ın kolon başlıkları beklenen düzende değil", sayfa)]
    no = max(dis) + 1
    kur, urunler = {}, set()
    anahtar = f"forecast§{FORECAST_SAYFA}"
    for ref, (f0, _v0) in list(cells.items()):
        if _kolon(ref) != gl(c0) or not (isinstance(f0, str) and "VLOOKUP" in f0.upper()):
            continue
        r = _satir(ref)
        v = cells.get(f"F{r}", (None, None))[1]
        bos = not (isinstance(v, str) and v.strip())        # ürün adı boş ara satır: arama sonucu sıfırdır
        if not bos:
            urunler.add(sade(v))
        for j, k in enumerate(FORECAST_SIRA):
            kol = gl(c0 + j)
            kur[(anahtar, f"{kol}{r}")] = ("=0" if bos else f"=+{gl(c0 + 8)}{r}+{gl(c0 + 10)}{r}" if k is None else
                                           f"=+IFERROR(VLOOKUP($F{r},'[{no}]{sayfa}'!${RAW_URUN}:${RAW_SON},{k},0),0)")
    bul = [Issue(INFO, "hb_forecast", f"Forecast: {len(urunler)} ürün satırının {ay_adi} bloğu haftalık RAW'a ürün adıyla bağlandı",
                 f"{raw_ad} | {sayfa}")]
    if not duzenlenmis:
        bul.append(Issue(WARNING, "hb_forecast_duzenlenmis_yok", "haftalık RAW'da 'Total … Düzenlenmiş' sayfası yok; aynı düzendeki "
                         f"'{sayfa}' sayfası okundu", raw_ad))
    # RAW belirleyicidir: RAW'da hacmi olup yıllık dosyada satırı olmayan ürün
    disarida = []
    for (r, c), v in sp.h.items():
        if c == g and r > bs and isinstance(v, str) and v.strip() and sade(v) not in urunler:
            if any(isinstance(sp.h.get((r, g + j)), (int, float)) and sp.h.get((r, g + j)) for j in (2, 4, 6, 8, 10)):
                disarida.append(v.strip())
    if disarida:
        bul.append(Issue(WARNING, "hb_forecast_urun_disarida", f"{len(disarida)} ürünün haftalık RAW'da hacmi var ama yıllık Forecast "
                         "dosyasında satırı yok; sonuca akmaz (hangi yapıya bağlanacağı sorulur)", ", ".join(sorted(disarida))))
    return kur, {no: (raw_ad, {})}, bul


def _rol_nolari(dis: dict, rol_bul) -> dict:
    out = {}
    for n, (ad, _c) in dis.items():
        out.setdefault(rol_bul(ad), set()).add(n)
    return out


def _tek_baglanti(f) -> tuple[int, str, str] | None:
    m = re.fullmatch(r"=\+?'?\[(\d+)\]((?:[^'!]|'')+)'?!\$?([A-Z]+)\$?(\d+)", f.strip()) if isinstance(f, str) else None
    return (int(m.group(1)), m.group(2), m.group(3) + m.group(4)) if m else None


def hammadde(S: dict, dis: dict, raw_h: dict, raw_f: dict, yil: int, ay: int) -> tuple[dict, list[Issue]]:
    """raw_h: haftalık Hammadde Alım Planı ({sayfa: konum.Sayfa}); raw_f: haftalık Cost Model RAW."""
    sayfa = str(yil)
    cells = S.get(sayfa)
    if cells is None:
        return {}, [Issue(BLOCKER, "hb_hammadde_sayfa", f"yıllık Hammadde Planı'nda '{sayfa}' sayfası yok")]
    if len(raw_h) != 1 and sayfa not in raw_h:
        return {}, [Issue(BLOCKER, "hb_hammadde_raw", "haftalık Hammadde Alım Planı'nda tek sayfa bekleniyordu", ", ".join(raw_h))]
    rs = sayfa if sayfa in raw_h else next(iter(raw_h))
    sp = raw_h[rs]
    ay_adi = konum.AYLAR[ay - 1]
    if not any(isinstance(v, str) and v.strip() == ay_adi for (r, _c), v in sp.h.items() if r <= 2):
        return {}, [Issue(BLOCKER, "hb_hammadde_ay", f"haftalık Hammadde Alım Planı'nın başlığında '{ay_adi}' yok", rs)]
    # yıllık dosyada koşu ayı kolonları: miktar bloğu (ilk tarih satırı), fiyat satırları (ikinci tarih satırı), nafta bloğu
    tarih_satirlari = sorted({_satir(ref) for ref, (_f, v) in cells.items() if _kolon(ref) == "B" and isinstance(v, dt.datetime)})
    if len(tarih_satirlari) < 2:
        return {}, [Issue(BLOCKER, "hb_hammadde_duzen", "yıllık Hammadde Planı'nda iki tarih başlığı satırı bekleniyordu")]
    t1, t2 = tarih_satirlari[0], tarih_satirlari[1]
    mk = _tarih_kolonu(cells, t1, yil, ay)
    nafta_bas = sorted((_satir(ref), _kolon(ref)) for ref, (_f, v) in cells.items()
                       if isinstance(v, dt.datetime) and (v.year, v.month) == (yil, ay) and ci(_kolon(ref)) > 13)
    if mk is None or not nafta_bas:
        return {}, [Issue(BLOCKER, "hb_hammadde_ay_kolonu", "yıllık Hammadde Planı'nda koşu ayı kolonu bulunamadı")]
    roller = _rol_nolari(dis, ogren.raw_rolu)
    butce_h = roller.get("hammadde", set())
    kur, bul, baglanan, baglanmayan = {}, [], [], []
    anahtar = f"hammadde§{sayfa}"
    raw_satir = {}
    for (r, c), v in sp.h.items():
        if c == 1 and isinstance(v, str) and v.strip():
            raw_satir.setdefault(sade(v), r)
    bas = {}                                            # haftalık RAW başlıkları: {sade metin: [(satır, kolon)]}
    for (r, c), v in sp.h.items():
        if isinstance(v, str):
            bas.setdefault(sade(v), []).append((r, c))
    mik = [c for r, c in bas.get("MIKTAR", []) if r <= 3]
    if len(mik) != 1:
        return {}, [Issue(BLOCKER, "hb_hammadde_miktar", "haftalık Hammadde Alım Planı'nda 'Miktar' kolonu tek değil")]
    # 1) miktar satırları: yıllık dosyada bütçe RAW'ına bağlı satır → haftalık RAW'da aynı adlı satır
    for r in range(t1 + 1, t2):
        ad = cells.get(f"A{r}", (None, None))[1]
        tb = _tek_baglanti(cells.get(f"{mk}{r}", (None, None))[0])
        if not (isinstance(ad, str) and tb and tb[0] in butce_h):
            continue
        rr = raw_satir.get(sade(ad))
        if rr is None:
            baglanmayan.append(ad.strip())
            continue
        kur[(anahtar, f"{mk}{r}")] = f"='RAW:hammadde:{rs}'!{gl(mik[0])}{rr}"
        baglanan.append(ad.strip())
    # 2) nafta: dışarıdan alım miktarı ve fiyatı haftalık RAW'ın dışarıdan alım bölümünden (14.12.2026 kararı)
    dm = [c for _r, c in bas.get("MIKTARTON", [])]
    df = [c for _r, c in bas.get("FIYATTON", [])]
    for bolum, raw_ad in NAFTA:
        b = [(r, k) for r, k in nafta_bas if sade(cells.get(f"{gl(ci(k) - 1 - (ay - 1))}{r}", (None, None))[1]) == bolum]
        rr = raw_satir.get(raw_ad)
        if len(b) != 1 or rr is None or len(dm) != 1 or len(df) != 1:
            bul.append(Issue(BLOCKER, "hb_hammadde_nafta", "nafta dışarıdan alım kuralının yeri bulunamadı (yıllık dosyada bölüm "
                             "başlığı ya da haftalık RAW'da dışarıdan alım satırı)", bolum))
            continue
        r0, k = b[0]
        etk = gl(ci(k) - 1 - (ay - 1))                  # bölümün etiket kolonu (ilk ayın solundaki kolon)
        yer = {}
        for r in range(r0 + 1, r0 + 8):
            t = sade(cells.get(f"{etk}{r}", (None, None))[1])
            if t.startswith("QTYDISARIDAN"):
                yer["m"] = r
            elif t.startswith("PRICEDISARIDAN"):
                yer["f"] = r
            elif t.startswith("QTYSTAR"):
                yer["s"] = r
        toplam = [r for r in range(t1 + 1, t2) if sade(cells.get(f"A{r}", (None, None))[1]).startswith(bolum)]
        if set(yer) != {"m", "f", "s"} or len(toplam) != 1:
            bul.append(Issue(BLOCKER, "hb_hammadde_nafta", "nafta bölümünde STAR / dışarıdan alım satırları ya da miktar "
                             "bloğunda nafta satırı bulunamadı", bolum))
            continue
        kur[(anahtar, f"{k}{yer['m']}")] = f"='RAW:hammadde:{rs}'!{gl(dm[0])}{rr}"
        kur[(anahtar, f"{k}{yer['f']}")] = f"='RAW:hammadde:{rs}'!{gl(df[0])}{rr}"
        # toplam alım miktarı = STAR'dan alınan + dışarıdan alınan (kullanıcı kararı 24.12.2026, #127)
        kur[(anahtar, f"{mk}{toplam[0]}")] = f"={k}{yer['s']}+{k}{yer['m']}"
    # 3) fiyat satırları: bütçe Forecast RAW'ına bağlı satır → haftalık Cost Model'in hammadde fiyatları sayfası
    fk = _tarih_kolonu(cells, t2, yil, ay) or mk
    fp = raw_f.get(RAW_FIYAT_SAYFA)
    fiyat_bagli, fiyat_bos = [], []
    if fp is not None:
        mon = konum.MON[ay - 1].upper()
        kol = [c for (r, c), v in fp.h.items() if isinstance(v, str) and v.strip().upper().rstrip(".") == mon]
        urun = {}
        for (r, c), v in fp.h.items():
            if isinstance(v, str) and kol and c < kol[0] and v.strip():
                urun.setdefault(sade(v), r)
        son = max([_satir(ref) for ref in cells] or [t2])
        for r in range(t2 + 1, son + 1):
            ad = cells.get(f"A{r}", (None, None))[1]
            tb = _tek_baglanti(cells.get(f"{fk}{r}", (None, None))[0])
            if not (isinstance(ad, str) and tb) or len(kol) != 1:
                continue
            rol = ogren.raw_rolu(dis.get(tb[0], ("",))[0])
            if rol is not None or "RAW" not in dis.get(tb[0], ("",))[0]:        # STAR modeli vb.: olduğu gibi kalır
                continue
            rr = urun.get(sade(ad))
            v = fp.h.get((rr, kol[0])) if rr else None
            if rr is None or not isinstance(v, (int, float)):
                fiyat_bos.append(ad.strip())
                continue
            kur[(anahtar, f"{fk}{r}")] = f"='RAW:forecast:{RAW_FIYAT_SAYFA}'!{gl(kol[0])}{rr}"
            fiyat_bagli.append(ad.strip())
    bul.append(Issue(INFO, "hb_hammadde", f"Hammadde Planı: {len(baglanan)} miktar satırı, nafta dışarıdan alım miktar ve fiyatı, "
                     f"{len(fiyat_bagli)} fiyat satırı haftalık RAW'a bağlandı",
                     "miktar: " + ", ".join(baglanan) + " | fiyat: " + ", ".join(fiyat_bagli)))
    if baglanmayan:
        bul.append(Issue(WARNING, "hb_hammadde_satir_yok", f"{len(baglanmayan)} miktar satırının haftalık RAW'da karşılığı yok; "
                         "yıllık dosyadaki değer kaldı", ", ".join(baglanmayan)))
    if fiyat_bos:
        bul.append(Issue(WARNING, "hb_hammadde_fiyat_yok", f"{len(fiyat_bos)} fiyat satırının haftalık RAW'da değeri yok; "
                         "yıllık dosyadaki (bütçe) fiyat kaldı", ", ".join(fiyat_bos)))
    return kur, bul


def gaz(S_ma: dict, dis_ma: dict, raw_g: dict, yapraklar: list, yil: int, ay: int, fiyat_ayi: tuple[int, int],
        ay_kolonu: dict) -> tuple[dict, list[Issue]]:
    """Model Alt'ın koşu ayı hücrelerindeki gaz / elektrik fiyatı başvurularını Gas Power dosyasına etiketle bağlar.
    yapraklar: önceki tarifin gaz yaprakları ([{sayfa, satir, kolon, sira, ara: [rol, ara sayfa, hücre]}])."""
    nolar = {n for n, (ad, _c) in dis_ma.items() if ogren.kitap_rolu(ad) == "gaz"}
    kur, bul, n_bag = {}, [], 0
    tanim = {y["ara"][1]: y for y in yapraklar if y.get("ara")}
    for sayfa in ogren.SAYFALAR:
        kol = ay_kolonu[sayfa]
        for ref, (f, _v) in S_ma.get(sayfa, {}).items():
            if _kolon(ref) != kol or not isinstance(f, str):
                continue
            yeni, eksik = f, []

            def cevir(m):
                if int(m.group(1)) not in nolar:
                    return m.group(0)
                y = tanim.get(m.group(2).replace("''", "'"))
                yer = None
                if y is not None:
                    se = tuple(konum.doldur(x, *fiyat_ayi) for x in y["satir"])
                    ke = tuple(konum.doldur(x, *fiyat_ayi) for x in y["kolon"])
                    for ad, sp in raw_g.items():
                        rc = sp.bul(se, ke, y.get("sira", 0))
                        if rc is not None:
                            yer = (ad, rc)
                            break
                if yer is None:
                    eksik.append(m.group(2))
                    return m.group(0)
                return f"'RAW:gaz:{yer[0]}'!{gl(yer[1][1])}{yer[1][0]}"
            yeni = re.sub(r"'?\[(\d+)\]((?:[^'!]|'')+)'?!\$?[A-Z]+\$?\d+", cevir, f)
            if eksik:
                bul.append(Issue(BLOCKER, "hb_gaz_etiket", "gaz / elektrik fiyatı Gas Power dosyasında etiketle bulunamadı",
                                 f"{sayfa}!{ref} | {', '.join(eksik)} | {fiyat_ayi[0]}-{fiyat_ayi[1]:02d}"))
            elif yeni != f:
                kur[(sayfa, ref)] = yeni
                n_bag += 1
    bul.append(Issue(INFO, "hb_gaz", f"{n_bag} gaz / elektrik fiyatı hücresi Gas Power dosyasına bağlandı; okunan ay "
                     f"{fiyat_ayi[0]}-{fiyat_ayi[1]:02d}"))
    return kur, bul


def uretim_etiket_kontrolu(S: dict, dis: dict, raw_u: dict, yil: int, ay: int, esleme: dict | None = None) -> list[Issue]:
    """Yıllık Üretim Planı'nın ay sayfasında ürün tablosu bağlantıları (tek hücre) haftalık RAW'da aynı ürünün
    satırına mı gidiyor? Ürün adı kolonu C. Tutmayanlar gözden geçirmek için listelenir (Warning)."""
    sayfa = f"{yil % 100:02d}-{ay:02d}"
    cells, sp = S.get(sayfa), raw_u.get(sayfa)
    if cells is None or sp is None:
        return [Issue(BLOCKER, "hb_uretim_sayfa", f"'{sayfa}' sayfası yıllık Üretim Planı'nda ya da haftalık RAW'da yok")]
    nolar = _rol_nolari(dis, ogren.raw_rolu).get("uretim", set())
    es = {sade(a): sade(b) for a, b in (esleme or {}).items()}
    tutmayan, n = [], 0
    for ref, (f, _v) in sorted(cells.items()):
        tb = _tek_baglanti(f)
        if not tb or tb[0] not in nolar or tb[1] != sayfa or not ("D" <= _kolon(ref) <= "I" and len(_kolon(ref)) == 1):
            continue
        a = sade(cells.get(f"C{_satir(ref)}", (None, None))[1])
        b = sade(sp.h.get((_satir(tb[2]), 3)))
        n += 1
        if not (a == b or es.get(a) == b or es.get(b) == a or (a and b and (a in b or b in a))):
            tutmayan.append(f"{ref} ({cells.get(f'C{_satir(ref)}', (None, ''))[1]}) ← {tb[2]} ({sp.h.get((_satir(tb[2]), 3))})")
    out = [Issue(INFO, "hb_uretim", f"Üretim Planı: {n} ürün tablosu bağlantısının satır adı haftalık RAW'la karşılaştırıldı; "
                 f"{n - len(tutmayan)} tutuyor", sayfa)]
    if tutmayan:
        out.append(Issue(WARNING, "hb_uretim_ad", f"{len(tutmayan)} bağlantıda yıllık dosyadaki ürün adı haftalık RAW satırının "
                         "adından farklı (gözden geçirilmeli)", "; ".join(tutmayan)))
    return out


def _bicim(f) -> str | None:
    """Formülün karşılaştırma biçimi: RAW bağlantıları (yaprak, dış başvuru, ürün adıyla arama) tek simgeye iner."""
    if not isinstance(f, str):
        return None
    f = re.sub(r"'L'!\$?[A-Z]+\$?\d+", "RAW", f)
    f = re.sub(r"'?\[\d+\][^!]*'?!\$?[A-Z]+\$?\d+", "RAW", f)
    f = re.sub(r"VLOOKUP\([^)]*\)", "RAW", f)
    f = f.replace("$", "").replace("=+", "=").replace(" ", "")
    return re.sub(r"IFERROR\((.*),0\)$", r"\1", f)


def uretim_onceki(S: dict, onceki_tarif: dict, yil: int, ay: int) -> tuple[dict, list[Issue]]:
    """Üretim Planı'nın haftalık iç bağlantıları: bir önceki tarifte (son haftalık ara dosyadan öğrenilen) ay
    sayfası ve Duruşlar formülü yıllık dosyadakinden farklı biçimdeyse haftalık formül geçerlidir (ör. duruş günü
    ay sayfasının duruş kolonundan; nafta / reformat katsayısı = tüketim ÷ üretim). Satır düzeni iki yılda aynı
    olmalıdır; RAW'a giden bağlantılar (yaprak) taşınmaz, onlar role göre zaten haftalık RAW'a gider."""
    oy, oa = (int(x) for x in onceki_tarif["ogrenilen_ay"].split("-"))
    eski, yeni = f"{oy % 100:02d}-{oa:02d}", f"{yil % 100:02d}-{ay:02d}"
    cells, dur = S.get(yeni), S.get("Duruşlar")
    if cells is None:
        return {}, [Issue(BLOCKER, "hb_uretim_sayfa", f"yıllık Üretim Planı'nda '{yeni}' sayfası yok")]
    kur, tasinan = {}, []
    dk = None
    if dur is not None:
        # ay başlığı "yy-aa" metni ya da tarih; sayfada birden çok tablo varsa en soldaki (bütçe duruş günleri)
        ad = sorted(ci(_kolon(ref)) for ref, (_f, v) in dur.items() if _satir(ref) <= 4 and (
            (isinstance(v, str) and v.strip() == yeni) or (isinstance(v, dt.datetime) and (v.year, v.month) == (yil, ay))))
        dk = gl(ad[0]) if ad else None
    for k, f in onceki_tarif.get("ic", {}).items():
        if not isinstance(f, str) or "'L'!" in f:
            continue
        cevir = lambda x: x.replace(f"'uretim§{eski}'!", f"'{yeni}'!")
        if k.startswith(f"uretim§{eski}!"):
            cell = k.split("!", 1)[1]
            if _bicim(f) != _bicim(cells.get(cell, (None, None))[0]):
                kur[(f"uretim§{yeni}", cell)] = cevir(f)
                tasinan.append(f"{yeni}!{cell}")
        elif k.startswith("uretim§Duruşlar!") and dk:
            cell = f"{dk}{_satir(k.split('!', 1)[1])}"
            kur[("uretim§Duruşlar", cell)] = cevir(f)
            tasinan.append(f"Duruşlar!{cell}")
    bul = [Issue(INFO, "hb_uretim_haftalik", f"Üretim Planı: {len(tasinan)} hücrede önceki yılın haftalık formülü kullanıldı "
                 "(yıllık dosyadaki formül farklı biçimde)", ", ".join(sorted(tasinan)))]
    if dur is not None and dk is None:
        bul.append(Issue(BLOCKER, "hb_uretim_durus", "Duruşlar sayfasında koşu ayı kolonu bulunamadı"))
    return kur, bul


def baska_ay_basvurulari(S_ma: dict, dis_ma: dict, S_f: dict, yil: int, ay: int, ay_kolonu: dict,
                         duzelt: bool = False) -> tuple[dict, list[Issue]]:
    """Yıllık Model Alt'ın koşu ayı hücrelerinde Forecast dosyasının BAŞKA bir ayının bloğunu okuyan formüller.
    Varsayılan: düzeltilmez, bildirilir (İlke 4). duzelt=True (kullanıcı kararıyla): başvurular koşu ayı bloğunun
    aynı sıradaki kolonuna çevrilir. Döner: (kurallar, bulgular)."""
    nolar = {n for n, (ad, _c) in dis_ma.items() if ogren.kitap_rolu(ad) == "forecast"}
    cells = S_f.get(FORECAST_SAYFA, {})
    ay_adi = konum.AYLAR[ay - 1]
    bas = sorted((_satir(ref), ci(_kolon(ref))) for ref, (_f, v) in cells.items()
                 if isinstance(v, str) and v.strip() == ay_adi and _satir(ref) <= 4)
    if not bas:
        return {}, []
    c0 = bas[0][1]
    ilk = c0 - BLOK * (ay - 1)                           # ilk ayın bloğunun ilk kolonu
    desen = re.compile(r"('?\[(\d+)\]((?:[^'!]|'')+)'?!\$?)([A-Z]+)(\$?\d+)")
    out, kur = [], {}
    for sayfa in ogren.SAYFALAR:
        for ref, (f, _v) in S_ma.get(sayfa, {}).items():
            if _kolon(ref) != ay_kolonu[sayfa] or not isinstance(f, str):
                continue
            disarida = lambda m: (int(m.group(2)) in nolar and m.group(3) == FORECAST_SAYFA
                                  and ci(m.group(4)) >= ilk and not c0 <= ci(m.group(4)) < c0 + BLOK)
            dis_kol = {m.group(4) for m in desen.finditer(f) if disarida(m)}
            if dis_kol:
                etk = " / ".join(str(S_ma[sayfa].get(f"{c}{_satir(ref)}", (None, ""))[1] or "").strip() for c in "DE").strip(" /")
                out.append(f"{sayfa}!{ref} ({etk}): {', '.join(sorted(dis_kol))}")
                if duzelt:
                    kur[(sayfa, ref)] = desen.sub(lambda m: m.group(0) if not disarida(m) else
                                                  f"{m.group(1)}{gl(c0 + (ci(m.group(4)) - ilk) % BLOK)}{m.group(5)}", f)
    if not out:
        return {}, []
    if duzelt:
        return kur, [Issue(WARNING, "hb_baska_ay_duzeltildi", f"yıllık Model Alt'ta {len(out)} koşu ayı hücresi Forecast dosyasının "
                           "başka bir ayının kolonlarını okuyordu; kullanıcı kararıyla koşu ayı bloğunun aynı sıradaki "
                           "kolonlarına çevrildi", "; ".join(out))]
    return {}, [Issue(WARNING, "hb_baska_ay", f"yıllık Model Alt'ta {len(out)} koşu ayı hücresi Forecast dosyasının başka bir ayının "
                      "kolonlarını okuyor; haftalık RAW'a bağlanmadı, yıllık kalıptaki değerle kalır (ekibe sorulur)", "; ".join(out))]


def baglayici(yil: int, ay: int, raw_adlari: dict, fiyat_ayi: tuple[int, int], onceki_tarif: dict, ek_kurallar: dict | None = None,
              baska_ay_duzelt: bool = False):
    """`ogren.ogren(baglama=…)` için: yıllık ara dosyaların koşu ayını haftalık RAW'lara bağlayan kuralları üretir.
    raw_adlari: {rol: haftalık RAW dosya adı}; ek_kurallar: {(sayfa, hücre): formül} (kullanıcı kuralları)."""
    def uygula(S, dis, aralar, raws):
        from . import uret as ma_uret
        kur, bul = {}, []
        eksik = [r for r in ("forecast", "hammadde", "uretim") if r not in aralar or r not in raws]
        if eksik or "gaz" not in raws:
            return {}, [Issue(BLOCKER, "hb_girdi", "haftalık bağlama için ara dosya ya da RAW eksik",
                              ", ".join(eksik or ["gaz"]))]
        S_f, dis_f = aralar["forecast"]
        k, dis_ek, b = forecast(S_f, dis_f, raws["forecast"], raw_adlari["forecast"], yil, ay)
        dis_f.update(dis_ek)
        kur.update(k)
        bul += b
        k, b = hammadde(*aralar["hammadde"], raws["hammadde"], raws["forecast"], yil, ay)
        kur.update(k)
        bul += b
        ay_kol = {s: ogren.ay_kolonu(S, s, yil, ay) for s in ogren.SAYFALAR}
        gaz_yapraklari = [y for y in onceki_tarif.get("yapraklar", {}).values() if y.get("rol") == "gaz"]
        k, b = gaz(S, dis, raws["gaz"], gaz_yapraklari, yil, ay, fiyat_ayi, ay_kol)
        kur.update(k)
        bul += b
        k, b = baska_ay_basvurulari(S, dis, S_f, yil, ay, ay_kol, baska_ay_duzelt)
        kur.update(k)
        bul += b
        k, b = uretim_onceki(aralar["uretim"][0], onceki_tarif, yil, ay)
        kur.update(k)
        bul += b
        bul += uretim_etiket_kontrolu(*aralar["uretim"], raws["uretim"], yil, ay, ma_uret.esleme_oku().get("uretim"))
        kur.update(ek_kurallar or {})
        return kur, bul
    return uygula


def buda(tarif: dict) -> int:
    """Hiçbir 'raw' hedefin kapanışında olmayan yaprakları ve iç formülleri tariften çıkarır (kullanıcı kuralı bir
    hücrenin formülünü değiştirdiğinde eski formülün yaprakları boşta kalır). Çıkarılan yaprak sayısı döner."""
    from ..model_kod.hesapci import tokenize
    ic, gorulen, yaprak = tarif["ic"], set(), set()
    yigin = [(h["sayfa"], h["hucre"]) for h in tarif["hedefler"] if h["tur"] == "raw"]
    while yigin:
        sayfa, hucre = yigin.pop()
        if (sayfa, hucre) in gorulen:
            continue
        gorulen.add((sayfa, hucre))
        f = ic.get(f"{sayfa}!{hucre}")
        if not f:
            continue
        for kind, tok in tokenize(f[1:]):
            if kind != "ref":
                continue
            r = ogren.ref_coz(tok, sayfa)
            if r is None:
                continue
            _e, sh, a, b = r
            for row in ogren._hucreler(a, b):
                for cell in row:
                    (yaprak.add(cell) if sh == "L" else yigin.append((sh, cell)))
    once = len(tarif["yapraklar"])
    tarif["yapraklar"] = {k: v for k, v in tarif["yapraklar"].items() if k in yaprak}
    tarif["ic"] = {k: f for k, f in ic.items() if tuple(k.split("!", 1)) in gorulen}
    return once - len(tarif["yapraklar"])


def tarif_ogren(model_alt, ara_yollari: dict, raw_yollari: dict, yil: int, ay: int, fiyat_ayi: tuple[int, int],
                onceki_tarif: dict, ek: dict | None = None, ara_kurallari: dict | None = None,
                baska_ay_duzelt: bool = False) -> tuple[dict, list[Issue]]:
    """Yıllık Model Alt ve yıllık ara dosyalardan koşu ayının tarifini öğrenir.
    onceki_tarif: bir önceki yılın haftalık tarifi (ek uygulanmamış hali): gaz / elektrik fiyatı yapraklarının
    etiket tanımı ve Üretim Planı'nın haftalık iç formülleri buradan alınır;
    ek: kullanıcı kuralları (config/model_alt_tarif_ek.json içeriği); ara_kurallari: {(sayfa, hücre): formül}."""
    from pathlib import Path
    from . import uret as ma_uret
    adlar = {rol: Path(p).name for rol, p in raw_yollari.items() if p}
    t = ogren.ogren(model_alt, raw_yollari, yil, ay, ara_yollari,
                    baglama=baglayici(yil, ay, adlar, fiyat_ayi, onceki_tarif, ara_kurallari, baska_ay_duzelt))
    bul = t.pop("baglama_bulgulari")
    ozet = t.pop("ozet")
    if ek:
        ma_uret.ek_uygula(t, ek)
    atilan = buda(t)
    tur = {}
    for h in t["hedefler"]:
        tur[h["tur"]] = tur.get(h["tur"], 0) + 1
    bul.append(Issue(INFO, "hb_tarif", f"{yil}-{ay:02d} tarifi öğrenildi: {tur.get('raw', 0)} hedef haftalık girdilerden, "
                     f"{tur.get('sablon', 0)} hedef yıllık kalıptan (şablon); {len(t['yapraklar'])} yaprak ({atilan} boşta kalan atıldı)",
                     "; ".join(f"{k}: {v}" for k, v in sorted(ozet["yaprak_baglama"].items()))))
    if t.get("cozulemeyen"):
        bul.append(Issue(WARNING, "hb_cozulemeyen", f"{len(t['cozulemeyen'])} ara dosya hücresi haftalık girdilere bağlanamadı; "
                         "okuyan hedefler yıllık kalıptaki değerle kalır",
                         "; ".join(f"{x['ara']} ({x['neden']}) → {', '.join(x['hedefler'][:3])}" for x in t["cozulemeyen"][:40])))
    return t, bul


def yillik_tarif(model_alt, ara_yollari: dict, raw_yollari: dict, yil: int, ay: int, fiyat_ayi: tuple[int, int] | None = None,
                 onceki_tarif_yolu="config/model_alt_tarif.json", baska_ay_duzelt: bool = False) -> tuple[dict, list[Issue]]:
    """Koşunun çağırdığı biçim: önceki tarif, ek kurallar ve ara kuralları config'ten okunur.
    fiyat_ayi verilmezse gaz / elektrik fiyatı koşu ayından okunur."""
    import json
    from pathlib import Path
    import yaml
    kok = Path(onceki_tarif_yolu).parent
    onceki = json.load(open(onceki_tarif_yolu, encoding="utf-8"))
    ek_yolu = Path(onceki_tarif_yolu).with_name(Path(onceki_tarif_yolu).stem + "_ek.json")
    ek = json.load(open(ek_yolu, encoding="utf-8")) if ek_yolu.exists() else None
    ak = {}
    if (kok / "ara_kurallar.yaml").exists():
        for k, v in (yaml.safe_load(open(kok / "ara_kurallar.yaml", encoding="utf-8")) or {}).items():
            if isinstance(v, str):                       # sözlük biçimli kural (formül terimi) tarif ekinde karşılanır
                sh, cell = konum.doldur(str(k), yil, ay).rsplit("!", 1)
                ak[(sh, cell)] = konum.doldur(v, yil, ay)
    return tarif_ogren(model_alt, ara_yollari, raw_yollari, yil, ay, fiyat_ayi or (yil, ay), onceki, ek, ak, baska_ay_duzelt)

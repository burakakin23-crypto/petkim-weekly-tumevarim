"""Tarifi RAW dosyalarına uygulayıp Model Alt'ın ay kolonunu üretir.

Çıktı: {(sayfa, satır): değer} yalnız "raw" türü hedefler için; "sablon" hedefler koşuda aylık modelden
okunur (bu modül onlara değer vermez). Bulunamayan RAW hücresi Blocker'dır (sessiz 0 yok).
Kıyas: --karsilastir ile örnek bir Model Alt verilirse üretilen değerler onun ay kolonuyla karşılaştırılır.
"""
from __future__ import annotations

import argparse
import collections
import json
import re
from pathlib import Path
import sys

from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_kod.hesapci import Hesapci, XErr
from . import konum


_IC_BASVURU = re.compile(r"'?\[(?P<n>\d+)\](?P<sh>(?:[^'!\[\]]|'')+)'?!\$?(?P<c>[A-Z]+)\$?(?P<r>\d+)")


def _hucre(t: dict) -> tuple[str, int]:
    m = re.fullmatch(r"([A-Z]+)(\d+)", t["hucre"])
    return m.group(1), int(m.group(2))


def _vlookup(sp, y):
    """Excel VLOOKUP(...,0) gibi: anahtar kolonunda ilk eşleşen satırın değer kolonu (büyük/küçük harf duyarsız)."""
    from openpyxl.utils import column_index_from_string as ci
    kc, vc = ci(y["anahtar_kolon"]), ci(y["deger_kolon"])
    def tr_ust(x):
        return str(x).strip().replace("i", "İ").replace("ı", "I").upper()
    hedef = tr_ust(y["anahtar"])
    for r in range(1, sp.max_satir + 1):
        a = sp.h.get((r, kc))
        if a is not None and tr_ust(a) == hedef:
            v = sp.h.get((r, vc))
            return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0
    return None


def _adres_yedegi(kitap: dict, y: dict, yil: int, ay: int, ad_degisimi: bool = False):
    """Başlık yolu tutmayan yaprak için öğrenmedeki kayıtlı adres (kaynak ya da ara).
    Kabul şartları: sayfa var; o adresteki satır etiketi tarifteki satır etiketiyle birebir aynı; tarifin kolon
    etiketinde ay belirteci varsa yeni kolon etiketi koşu ayını taşır, yoksa sayfa adı ay belirteci taşır.
    Döner: (Sayfa, (r, c), 'sayfa!hücre') ya da None. Kolon başlığındaki öteki metinler aranmaz."""
    adres = y.get("kaynak") or y.get("ara")
    if not adres or len(adres) < 3:
        return None
    # kaynak: tarifin (ay belirteçli) sayfası; ara: öğrenmedeki ara sayfanın adı
    sayfa = konum.doldur(y["sayfa"], yil, ay) if y.get("kaynak") else adres[1]
    sp = kitap.get(sayfa)
    m = re.fullmatch(r"([A-Z]+)(\d+)", adres[2])
    if sp is None or not m:
        return None
    from openpyxl.utils import column_index_from_string as ci
    rc = (int(m.group(2)), ci(m.group(1)))
    v = sp.h.get(rc)
    if isinstance(v, str) or (v is not None and not isinstance(v, (int, float))) or isinstance(v, bool):
        return None
    se = tuple(konum.doldur(x, yil, ay) for x in y["satir"])
    dolgu = lambda t: tuple(x for x in t if not re.fullmatch(r"[-–—.]+", x))   # '--' gibi dolgu metinleri
    yeni = sp.satir_etiketi(*rc)
    if dolgu(yeni) == dolgu(se):
        yeni = se
    if yeni != se:
        # ad değişimi önerisi: aynı adres, aynı grup (ilk etiket) ve aynı etiket sayısı; ürün adı farklı
        if not (ad_degisimi and yeni and len(yeni) == len(se) and yeni[0] == se[0]):
            return None
    ay_bel = [x for x in y["kolon"] if "{" in x]
    if ay_bel:
        ke = sp.kolon_etiketi(*rc)
        if not all(konum.doldur(x, yil, ay) in ke for x in ay_bel):
            return None
    elif "{" not in y["sayfa"]:
        return None
    return sp, rc, f"{sayfa}!{adres[2]}" + (f" ({' / '.join(yeni)})" if yeni != se else "")


ESLEME_YOLU = Path(__file__).resolve().parents[2] / "config" / "model_alt_ad_esleme.yaml"
URUN_DUZEYI = 2          # kolon etiketinin ürün düzeyi kısmı: son iki başlık (ör. "Duruş / gün")
_DOLGU = re.compile(r"[-–—.]+")
BELIRSIZ = object()


def esleme_oku(yol=ESLEME_YOLU) -> dict:
    """Kullanıcının onayladığı ad eşlemeleri: {rol: {tarifteki ad: RAW'daki yeni ad}} (KARAR_GUNLUGU 17.12.2026)."""
    yol = Path(yol)
    if not yol.exists():
        return {}
    import yaml
    d = yaml.safe_load(open(yol, encoding="utf-8")) or {}
    return {rol: {str(k): str(v) for k, v in (m or {}).items()} for rol, m in d.items() if rol != "aciklama"}


def _esle(t: tuple, m: dict) -> tuple:
    return tuple(m.get(x, x) for x in t)


def _dolgusuz(t: tuple) -> tuple:
    return tuple(x for x in t if not _DOLGU.fullmatch(x))


def urun_duzeyi_bul(sp, se: tuple, ke: tuple, n: int, esleme: dict, ay_bel: list):
    """Başlığın üst (başlık/dönem) satırları değiştiğinde hücreyi satır etiketi + kolon etiketinin ürün düzeyi
    kısmıyla bulur (kullanıcı kararı 17.12.2026). En uzun son ekten başlar, en az URUN_DUZEYI başlık
    (kolon etiketi daha kısaysa tamamı) aranır. Onaylı ad eşlemesi uygulanır; dolgu metinleri ('--')
    sayılmaz. Tarifin ay belirteçli kolon parçaları bulunan kolonda da olmalıdır.
    Döner: (r, c), None ya da BELIRSIZ (aynı en uzun son ekte birden çok hücre; sessiz seçilmez)."""
    ke_e = _esle(ke, esleme)
    harita = sp._harita()
    alt = min(URUN_DUZEYI, len(ke_e))
    tam = {_dolgusuz(se), _dolgusuz(_esle(se, esleme))}
    # ikinci geçiş: RAW satırında grup etiketi hiç yoksa (ör. grup adı yalnız üstteki boş veri satırında kaldı)
    # tarif etiketinin grup dışı kısmıyla birebir aynı satır; başka grubun aynı adlı satırı bununla eşleşmez
    grupsuz = {t[1:] for t in tam if len(t) > 1}
    for se_ad in (tam, grupsuz):
        for kk in range(len(ke_e), max(alt, 1) - 1, -1):
            suf = ke_e[-kk:]
            aday = sorted(rc for (s2, k2), rcs in harita.items()
                          if _dolgusuz(s2) in se_ad and tuple(k2[-kk:]) == suf
                          and all(a in k2 for a in ay_bel) for rc in rcs)
            if not aday:
                continue
            if len({c for _r, c in aday}) > 1 or (se_ad is grupsuz and len(aday) > 1):
                return BELIRSIZ
            return aday[n] if n < len(aday) else None
    return None


def _etiketle_ara(kitap: dict, y: dict, yil: int, ay: int):
    """Sayfası olmayan yaprak için kitabın bütün sayfalarında aynı satır etiketi + koşu ayı kolonu; tek eşleşme şart."""
    se = tuple(konum.doldur(x, yil, ay) for x in y["satir"])
    ay_bel = [konum.doldur(x, yil, ay) for x in y["kolon"] if "{" in x]
    if not ay_bel:
        return None
    bulunan = []
    for ad, sp in kitap.items():
        for r in range(1, sp.max_satir + 1):
            for c in range(1, sp.max_kolon + 1):
                v = sp.h.get((r, c))
                if not isinstance(v, (int, float)) or isinstance(v, bool):
                    continue
                if sp.satir_etiketi(r, c) == se and all(a in sp.kolon_etiketi(r, c) for a in ay_bel):
                    bulunan.append((sp, (r, c), ad))
    if len(bulunan) != 1:
        return None
    from openpyxl.utils import get_column_letter as gl
    sp, (r, c), ad = bulunan[0]
    return sp, (r, c), f"{ad}!{gl(c)}{r}"


_TERIMLI = re.compile(r"=\s*\+?\s*(\d+(?:[.,]\d+)?)\s*\+\s*(\d+(?:[.,]\d+)?)\s*")


def formul_terimleri(yol, sayfalar: list, komsu_etiket: list):
    """RAW kitabında "=a+b" biçimindeki (iki sayılı) formülün terimleri.

    Aranan hücre: sağ komşusundaki metin `komsu_etiket` parçalarından ilkini ve kalanlardan en az birini içerir.
    Sayfalar verilen sırayla denenir; eşleşme olan ilk sayfa geçerlidir ve o sayfada eşleşme tek olmalıdır.
    Döner: ((a, b), 'sayfa!hücre') ya da (None, neden).
    """
    import openpyxl
    wb = openpyxl.load_workbook(yol)                 # formüller (değer değil)
    ilk, kalan = komsu_etiket[0].lower(), [x.lower() for x in komsu_etiket[1:]]
    for ad in sayfalar:
        if ad not in wb.sheetnames:
            continue
        ws, bulunan = wb[ad], []
        for row in ws.iter_rows():
            for c in row:
                m = _TERIMLI.fullmatch(c.value) if isinstance(c.value, str) else None
                if not m:
                    continue
                komsu = ws.cell(c.row, c.column + 1).value
                k = komsu.lower() if isinstance(komsu, str) else ""
                if ilk in k and (not kalan or any(x in k for x in kalan)):
                    bulunan.append((c.coordinate, tuple(float(x.replace(",", ".")) for x in m.groups())))
        if len(bulunan) == 1:
            return bulunan[0][1], f"{ad}!{bulunan[0][0]}"
        if len(bulunan) > 1:
            return None, f"{ad}: birden çok eşleşme"
    return None, "eşleşme yok"


def ek_uygula(tarif: dict, e: dict) -> dict:
    """Ek kuralları tarifin üstüne yazar. Ekteki adresler ay belirteçlidir: sayfa adında `{yy}-{mm}` vb., Model Alt
    hücresinde `{ay_kol:<sayfa>}`; tarifin öğrenildiği aya göre doldurulur (yaprak etiketleri belirteçli kalır)."""
    ya = tarif.get("ogrenilen_ay")

    def d(s: str) -> str:
        if not ya:                                 # ayı yazılı olmayan tarif: ek adresleri olduğu gibi
            return s
        yil, ay = (int(x) for x in ya.split("-"))
        return re.sub(r"\{ay_kol:([^}]+)\}", lambda m: tarif["ay_kolonu"][m.group(1)], konum.doldur(s, yil, ay))
    tarif["ic"].update({d(k): d(f) for k, f in e.get("ic", {}).items()})
    tarif["yapraklar"].update(e.get("yapraklar", {}))
    ekh = {(h["sayfa"], d(h["hucre"])): dict(h, hucre=d(h["hucre"])) for h in e.get("hedefler", [])}
    if ekh:                                        # kullanıcı kuralıyla türü değişen hedefler (ör. şablon → raw)
        tarif["hedefler"] = [ekh.pop((h["sayfa"], h["hucre"]), h) for h in tarif["hedefler"]] + list(ekh.values())
    return tarif


def tarif_oku(yol, ek_yolu=None) -> dict:
    """Tarifi okur; yanında `<ad>_ek.json` (ya da verilen `ek_yolu`) varsa onun kayıtlarını üstüne yazar.

    Ek dosya kullanıcı kararıyla konan ve öğrenmenin (ogren) üretemediği kuralları taşır; tarif yeniden
    öğrenildiğinde kaybolmaz."""
    yol = Path(yol)
    tarif = json.load(open(yol, encoding="utf-8"))
    ek = Path(ek_yolu) if ek_yolu else yol.with_name(yol.stem + "_ek.json")
    if ek.exists():
        ek_uygula(tarif, json.load(open(ek, encoding="utf-8")))
    return tarif


def uret(tarif: dict, raw_yollari: dict, yil: int, ay: int):
    raws = {rol: konum.oku(p) for rol, p in raw_yollari.items() if p}
    esleme = esleme_oku()
    esli, urun_duzeyi = [], []
    bulgular = []
    vlookup_eksik = []
    yedek = []
    ad_degisen = []
    L = {}
    terim_onbellek = {}
    for lc, y in tarif["yapraklar"].items():
        if "cozulemedi" in y:
            continue
        if y.get("yol") == "formul_terimi":          # RAW hücresindeki "=a+b" formülünün bir terimi (kullanıcı kuralı)
            yol = raw_yollari.get(y["rol"])
            if not yol:
                bulgular.append(Issue(BLOCKER, "model_alt_girdi_yok", f"tarifin istediği girdi verilmedi: {y['rol']}"))
                continue
            anahtar = (y["rol"], tuple(y["sayfalar"]), tuple(y["komsu_etiket"]))
            if anahtar not in terim_onbellek:
                terim_onbellek[anahtar] = formul_terimleri(
                    yol, [konum.doldur(x, yil, ay) for x in y["sayfalar"]], y["komsu_etiket"])
            terimler, yer = terim_onbellek[anahtar]
            if terimler is None or y["terim"] >= len(terimler):
                bulgular.append(Issue(BLOCKER, "model_alt_formul_terimi_yok",
                                      f"{y['rol']}: iki terimli formül bulunamadı ya da tek değil ({yer})",
                                      " | ".join(y["sayfalar"]) + " | " + " / ".join(y["komsu_etiket"])))
                continue
            L[lc] = (None, terimler[y["terim"]])
            if y["terim"] == 0:
                bulgular.append(Issue(INFO, "model_alt_formul_terimi", f"{y['rol']}: oran terimleri okundu", yer))
            continue
        sayfa = konum.doldur(y["sayfa"], yil, ay)
        kitap = raws.get(y["rol"])
        if kitap is None:
            bulgular.append(Issue(BLOCKER, "model_alt_girdi_yok", f"tarifin istediği girdi verilmedi: {y['rol']}"))
            continue
        sp = kitap.get(sayfa)
        if sp is None and y.get("tur") != "vlookup":
            rc = _adres_yedegi(kitap, y, yil, ay) or _etiketle_ara(kitap, y, yil, ay)
            if rc is not None:
                sp2, rc2, yer = rc
                v = sp2.h.get(rc2)
                L[lc] = (None, v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0)
                yedek.append(f"{y['rol']}: {sayfa} → {yer}")
                continue
        if sp is None:
            bulgular.append(Issue(BLOCKER, "model_alt_sayfa_yok", f"{y['rol']}: sayfa bulunamadı", sayfa))
            continue
        if y.get("tur") == "vlookup":
            v = _vlookup(sp, y)
            if v is None:
                if y.get("bulunmazsa_sifir"):
                    vlookup_eksik.append(y["anahtar"])
                    v = 0.0
                else:
                    bulgular.append(Issue(BLOCKER, "model_alt_anahtar_yok", f"{y['rol']}: anahtar bulunamadı",
                                          f"{sayfa} | {y['anahtar']}"))
                    continue
            L[lc] = (None, v)
            continue
        se = tuple(konum.doldur(x, yil, ay) for x in y["satir"])
        ke = tuple(konum.doldur(x, yil, ay) for x in y["kolon"])
        rc = sp.bul(se, ke, y.get("sira", 0))
        es = esleme.get(y["rol"], {})
        if rc is None and es and (_esle(se, es) != se or _esle(ke, es) != ke):
            rc = sp.bul(_esle(se, es), _esle(ke, es), y.get("sira", 0))
            if rc is not None:
                esli.append(f"{y['rol']}: {' / '.join(se)} → {' / '.join(_esle(se, es))}")
        if rc is None:
            ay_bel = [konum.doldur(x, yil, ay) for x in y["kolon"] if "{" in x]
            g = urun_duzeyi_bul(sp, se, ke, y.get("sira", 0), es, ay_bel)
            if g is BELIRSIZ:
                bulgular.append(Issue(BLOCKER, "model_alt_belirsiz", f"{y['rol']}: ürün düzeyi başlıkta birden çok kolon",
                                      f"{sayfa} | {' / '.join(se)} | {' / '.join(ke)}"))
                continue
            if g is not None:
                from openpyxl.utils import get_column_letter as _gl
                urun_duzeyi.append(f"{y['rol']}: {' / '.join(se)} → {sayfa}!{_gl(g[1])}{g[0]}"
                                   + (" (onaylı ad eşlemesi)" if _esle(se, es) != se or _esle(ke, es) != ke else ""))
                rc = g
        if rc is None:
            # "aynı adres, farklı ad" yedeği kaldırıldı (kullanıcı kararı 17.12.2026): satır kaymışsa yanlış ürün okur
            yd = _adres_yedegi(kitap, y, yil, ay)
            if yd is not None:
                sp2, rc2, yer = yd
                v = sp2.h.get(rc2)
                L[lc] = (None, v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0)
                yedek.append(f"{y['rol']}: {' / '.join(se)} → {yer}")
                continue
            bulgular.append(Issue(BLOCKER, "model_alt_etiket_yok", f"{y['rol']}: etiket bulunamadı",
                                  f"{sayfa} | {' / '.join(se)} | {' / '.join(ke)}"))
            continue
        v = sp.h.get(rc)
        L[lc] = (None, v if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0)
    if yedek:
        bulgular.append(Issue(WARNING, "model_alt_adres_yedegi",
                              f"{len(yedek)} hedefte başlık yolu tutmadı; satır etiketi aynı olan kayıtlı adresten okundu "
                              "(RAW başlığı değişmiş; gözden geçirilmeli)", "; ".join(yedek)))
    if esli:
        bulgular.append(Issue(INFO, "model_alt_ad_esleme",
                              f"{len(esli)} hedef onaylı ad eşlemesiyle okundu (config/model_alt_ad_esleme.yaml)",
                              "; ".join(esli)))
    if urun_duzeyi:
        bulgular.append(Issue(WARNING, "model_alt_urun_duzeyi",
                              f"{len(urun_duzeyi)} hedefte başlığın üst satırları tutmadı; kolon ürün düzeyi başlıktan, "
                              "satır etiketten bulundu (RAW başlığı ya da satır sırası değişmiş)", "; ".join(urun_duzeyi)))
    if vlookup_eksik:
        bulgular.append(Issue(INFO, "model_alt_anahtar_bulunmadi",
                              f"{len(set(vlookup_eksik))} ürün adı RAW'da yok; ara dosyadaki gibi sıfır alındı",
                              ", ".join(sorted(set(map(str, vlookup_eksik))))))
    S = {"L": L}
    for k, f in tarif["ic"].items():
        sh, cell = k.split("!", 1)
        S.setdefault(sh, {})[cell] = (f, None)
    h = Hesapci(S, hesaplanan=[s for s in S if s != "L"])
    out = {}
    eksik = {k for k, (_f, v) in L.items()}
    for t in tarif["hedefler"]:
        if t["tur"] != "raw":
            continue
        col, satir = _hucre(t)
        try:
            v = h.cell(t["sayfa"], f"{col}{satir}")
        except Exception as e:          # bilinmeyen işlev vb.: sessiz geçilmez
            bulgular.append(Issue(BLOCKER, "model_alt_hesap", f"hesaplanamadı: {type(e).__name__}",
                                  f"{t['sayfa']}!{col}{satir}"))
            continue
        if isinstance(v, XErr):
            bulgular.append(Issue(WARNING, "model_alt_hata_degeri", str(v), f"{t['sayfa']}!{col}{satir}"))
            v = None
        out[(t["sayfa"], satir)] = v
    return out, bulgular


def sablon_degerleri(model_xlsx, duzelt=None) -> tuple[dict, dict, list]:
    """Aylık modelin Model Alt bağlantı hücreleri: {(sayfa, hücre): değer}, {(sayfa, satır): modeldeki etiket}.

    Model Alt kitabı dosya adından değil, bağlantının okuduğu sayfa adlarından tanınır (üç Model Alt sayfası).
    Değer, modelin o bağlantı hücresinde kayıtlı önbellek değeridir (= aylık Model Alt'ın değeri).
    `duzelt(sayfalar)`: okunan sayfalara uygulanır (ör. .xlsb'den çevrilen kopyada sıfırlanmış dış bağlantı
    önbelleklerini özgün .xlsb'den geri yazmak); döndürdüğü bulgular eklenir.
    """
    from ..model_kod import girdi
    from ..readers import result_file
    from .ogren import SAYFALAR
    bul = []
    rf = result_file.read(model_xlsx, list(SAYFALAR))
    if duzelt is not None:
        bul += list(duzelt(rf.sheets) or [])
    kitaplar = girdi.dis_kitaplar(model_xlsx)
    aday = [n for n, k in kitaplar.items() if set(SAYFALAR) <= set(k["sayfalar"])]
    # aynı sayfa adlarını taşıyan başka kitap (ör. eski yılın modeli) olabilir: Model Alt, bu sayfalardaki
    # bağlantıların çoğunluğunun gittiği kitaptır; ikinci aday da çok bağlantı taşıyorsa karar verilmez.
    sayi = {n: 0 for n in aday}
    for sh in SAYFALAR:
        for ref, (f, v) in rf.sheets.get(sh, {}).items():
            m = girdi._TEK.match(f) if isinstance(f, str) else None
            if m and int(m.group("n")) in sayi:
                sayi[int(m.group("n"))] += 1
    sirali = sorted(sayi.items(), key=lambda x: -x[1])
    if not sirali or sirali[0][1] == 0 or (len(sirali) > 1 and sirali[1][1] * 10 > sirali[0][1]):
        bul.append(Issue(BLOCKER, "model_alt_baglantisi", "modelde Model Alt bağlantısı ayırt edilemedi"))
        return {}, {}, bul
    n = sirali[0][0]
    deger, etiket = {}, {}
    for sh in SAYFALAR:
        cells = rf.sheets.get(sh, {})
        for ref, (f, v) in cells.items():
            m = girdi._TEK.match(f) if isinstance(f, str) else None
            if not m or int(m.group("n")) != n:
                continue
            kaynak_sh = m.group("sh").replace("''", "'")
            deger[(kaynak_sh, m.group("c") + m.group("r"))] = v
            r = int(re.match(r"[A-Z]+(\d+)", ref).group(1))
            lab = []
            for c in "BCDEFGH":
                x = cells.get(f"{c}{r}", (None, None))[1]
                if x not in (None, ""):
                    lab.append(str(x).strip())
            etiket[(kaynak_sh, int(m.group("r")))] = lab
    # Karma formül (Model Alt bağlantısı + başka işlem, ör. bağlantı + sabit): kaynak hücrenin değeri hücrenin
    # kendi önbelleğinde değildir; modelin dış bağlantı önbelleğinden alınır. Bulunamazsa sessiz 0 olmaz, uyarılır.
    karma, eksik = [], []
    for sh in SAYFALAR:
        for ref, (f, _v) in rf.sheets.get(sh, {}).items():
            if not isinstance(f, str) or girdi._TEK.match(f):
                continue
            for m in _IC_BASVURU.finditer(f):
                if int(m.group("n")) != n:
                    continue
                key = (m.group("sh").replace("''", "'"), m.group("c") + m.group("r"))
                if key in deger:
                    continue
                ev = getattr(rf, "ext_values", {}).get((n,) + key)
                if isinstance(ev, (int, float)) and not isinstance(ev, bool):
                    deger[key] = float(ev)
                    karma.append(f"{sh}!{ref}")
                else:
                    eksik.append(f"{sh}!{ref}")
    if karma:
        bul.append(Issue(INFO, "model_alt_karma_sablon", f"{len(karma)} karma formülün okuduğu Model Alt hücresi modelin "
                         "dış bağlantı önbelleğinden alındı", "; ".join(sorted(karma))))
    if eksik:
        bul.append(Issue(WARNING, "model_alt_karma_sablon_yok", f"{len(eksik)} karma formülün okuduğu Model Alt hücresi "
                         "modelin dış bağlantı önbelleğinde yok; değer boş kaldı", "; ".join(sorted(eksik))))
    return deger, etiket, bul


def yaz(out: dict, tarif: dict, model_xlsx, hedef, duzelt=None) -> list:
    """Üretilmiş Model Alt: aylık modelin bağlantı değerleri + bu koşunun RAW'dan üretilen ay kolonu.

    Sayfa ve hücre adresleri Model Alt'ınkiyle aynıdır; Motor A bu dosyayı gerçek Model Alt gibi bağlar.
    Tarifin satır etiketi modeldeki etiketle tutmazsa Blocker (tarif yeniden öğrenilmeli).
    """
    import openpyxl
    deger, etiket, bul = sablon_degerleri(model_xlsx, duzelt)
    denetlenmeyen = 0
    for t in tarif["hedefler"]:
        if t["tur"] != "raw":
            continue
        me = [x for x in etiket.get((t["sayfa"], _hucre(t)[1]), []) if not re.fullmatch(r"[-\d.]+", x)]
        if not me or not t["etiket"]:
            denetlenmeyen += 1          # modelde metin etiket yok (formülle üretilen başlık): denetlenemez
            continue
        bosluk = lambda xs: {" ".join(x.split()) for x in xs}       # art arda boşluk farkı ad farkı değildir
        if not (bosluk(me) & bosluk(t["etiket"])):
            bul.append(Issue(BLOCKER, "model_alt_tarif_etiket", "tarif satırı modeldeki etiketle tutmuyor",
                             f"{t['sayfa']}!{t['hucre']}"))
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    from .ogren import SAYFALAR
    sayfa = {sh: wb.create_sheet(sh) for sh in SAYFALAR}
    for (sh, cell), v in deger.items():
        if sh in sayfa and isinstance(v, (int, float, str)):
            sayfa[sh][cell] = v
    for (sh, r), v in out.items():
        col = tarif["ay_kolonu"][sh]
        sayfa[sh][f"{col}{r}"] = v if isinstance(v, (int, float)) else 0.0
    wb.save(hedef)
    if denetlenmeyen:
        bul.append(Issue(INFO, "model_alt_etiket_denetlenmedi",
                         f"{denetlenmeyen} hedefte modelde metin etiket yok; satır denetimi yapılamadı"))
    return bul


def karsilastir(out: dict, tarif: dict, model_alt) -> dict:
    import openpyxl
    wv = openpyxl.load_workbook(model_alt, data_only=True, read_only=True)
    say = collections.Counter()
    fark = []
    for (sh, r), v in out.items():
        col = tarif["ay_kolonu"][sh]
        e = wv[sh][f"{col}{r}"].value
        ev = float(e) if isinstance(e, (int, float)) and not isinstance(e, bool) else 0.0
        vv = float(v) if isinstance(v, (int, float)) else 0.0
        if abs(ev - vv) <= 1e-6 * max(1.0, abs(ev)):
            say["ayni"] += 1
        else:
            say["farkli"] += 1
            fark.append((sh, r))
    return {"sayim": dict(say), "farkli": fark}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Tariften Model Alt ay kolonunu üret")
    ap.add_argument("--tarif", required=True)
    ap.add_argument("--forecast-raw", required=True)
    ap.add_argument("--hammadde-raw", required=True)
    ap.add_argument("--uretim-raw", required=True)
    ap.add_argument("--gaz", required=True)
    ap.add_argument("--forecast-aylik-raw", help="aylık n+m Forecast RAW (tarif isterse)")
    ap.add_argument("--star-model", help="STAR Financial Model .xlsb (tarif isterse)")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--karsilastir", help="örnek Model Alt (.xlsx): üretilen değerler bununla kıyaslanır")
    ap.add_argument("--sablon-model", help="aylık n+m modeli (.xlsx): şablon değerleri ve etiket denetimi")
    ap.add_argument("--yaz", help="üretilmiş Model Alt dosyasının yolu (_staging/ ya da _runs/ altında)")
    a = ap.parse_args(argv)
    tarif = tarif_oku(a.tarif)
    out, bul = uret(tarif, {"forecast": a.forecast_raw, "hammadde": a.hammadde_raw, "uretim": a.uretim_raw,
                            "gaz": a.gaz, "forecast_aylik": a.forecast_aylik_raw, "star": a.star_model},
                    a.year, a.month)
    print(f"üretilen hedef: {len(out)}; bulgular: " + ", ".join(f"{k} {v}" for k, v in
          collections.Counter(b.severity for b in bul).items()))
    for b in bul[:20]:
        print(" ", b)
    if a.yaz:
        if not a.sablon_model:
            ap.error("--yaz için --sablon-model gerekir")
        b2 = yaz(out, tarif, a.sablon_model, a.yaz)
        for b in b2[:20]:
            print(" ", b)
        print("yazıldı:", a.yaz)
    if a.karsilastir:
        k = karsilastir(out, tarif, a.karsilastir)
        print("kıyas:", k["sayim"])
        return 0 if not k["farkli"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

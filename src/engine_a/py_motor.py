"""Motor A – Python yolu (LibreOffice'siz). Haftalık koşunun Motor A yolu (#90, 05.12.2026).

Modelin formülleri `src/model_kod/hesapci.py` ile Python'da hesaplanır; girdi dosyaları modelin dış
bağlantı hücrelerine `src/model_kod/girdi.py` ile bağlanır; döngü kırma alanları makronun anlamıyla
(kopya → yapıştır, modelin kendi toleransı, Jacobi turları) kapatılır. Sonuç LibreOffice yolu
(`engine_a.run`, kontrol yolu) ile aynı biçimde döner: P&L satırları + bulgular.

Sessiz varsayılan yoktur (#91, 05.12.2026): bulunamayan her değer bulgu olarak sayılır.
- bağlanmamış dış kitap (bağlantı hücresi ya da formül içindeki dış başvuru modelin önbellek
  değeriyle kalır): Blocker; kitap `config/engine_a.yaml › kabul_edilen_dis_kitaplar` listesindeyse
  Warning. Liste kullanıcıdan gelir. Geçici anahtar `gecici_dis_kitap_kabul` açıkken (#111) hepsi Warning;
- iki aday bulan girdi eşlemesi: Blocker;
- boş kaynak hücre (Excel gibi 0 okunur), hesaplanmayan tanımlı ad, döngüsel başvuru (0 okunur),
  kopya hatası, P&L'de Excel hatası: Warning, sayısıyla;
- döngü kapanmazsa: `blocking_pairs` → Blocker, diğerleri → Warning;
- istisna: Blocker.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import time
import urllib.parse
import zipfile
from pathlib import Path

from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_kod import girdi
from ..model_kod.hesapci import Hesapci, XErr, col2n, n2col
from ..readers import result_file
from . import load_config, loops, month_column, pl_lines


def _sayfa_adlari(xlsx) -> list[str]:
    with zipfile.ZipFile(xlsx) as z:
        wb = z.read("xl/workbook.xml").decode("utf-8")
    return [html.unescape(n) for n in re.findall(r'<sheet\b[^>]*name="([^"]+)"', wb)]


def dizi_hucreleri(xlsx) -> set[tuple[str, str]]:
    """Dizi formülü (t="array") olan hücreler: (sayfa, hücre)."""
    out = set()
    with zipfile.ZipFile(xlsx) as z:
        wb = z.read("xl/workbook.xml").decode("utf-8")
        rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        hedef = {}
        for t in re.findall(r"<Relationship [^>]*>", rels):
            i, g = re.search(r'Id="([^"]+)"', t), re.search(r'Target="([^"]+)"', t)
            if i and g:
                hedef[i.group(1)] = g.group(1)
        for ad, rid in re.findall(r'<sheet\b[^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb):
            x = z.read("xl/" + hedef[rid].lstrip("/").removeprefix("xl/")).decode("utf-8")
            # doğrusal tarama: her hücrenin kendi gövdesinde (ilk </c>'ye kadar) dizi formülü aranır
            # (eski düzenli ifade büyük sayfalarda geri izlemeye düşüp takılıyordu)
            for m in re.finditer(r'<c r="([A-Z]+\d+)"[^>]*?(/?)>', x):
                if m.group(2):
                    continue
                son = x.find("</c>", m.end())
                govde = x[m.end(): son if son >= 0 else len(x)]
                if re.search(r'<f\b[^>]*\bt="array"', govde):
                    out.add((html.unescape(ad), m.group(1)))
    return out


def _alan(ad_metni: str) -> tuple[str, list[str]]:
    sh, a = ad_metni.rsplit("!", 1)
    sh = sh.strip("'").replace("''", "'")
    p, q = a.replace("$", "").split(":")
    m1, m2 = re.match(r"([A-Z]+)(\d+)", p), re.match(r"([A-Z]+)(\d+)", q)
    return sh, [f"{n2col(c)}{r}" for r in range(int(m1.group(2)), int(m2.group(2)) + 1)
                for c in range(col2n(m1.group(1)), col2n(m2.group(1)) + 1)]


def hesapci_kur(sayfalar, dizi, adlar_metin, sabit=None, dis=None) -> Hesapci:
    """Tanımlı adlar: sabit sayı → değer; hücre/aralık → başvuru (her seferinde hesaplanır, önbellekten okunmaz).
    Dış dosyaya ya da #REF'e giden adlar atlanır ve `h.atlanan_adlar`da sayılır."""
    h = Hesapci(sayfalar, list(sayfalar), sabit)
    h.dizi_hucreler = dizi
    h.dis_deger = dis
    h.atlanan_adlar = []
    for n, ref in adlar_metin.items():
        r = ref.lstrip("=")
        try:
            h.adlar[n] = float(r)
            continue
        except ValueError:
            pass
        if "[" in r or "#REF" in r or "!" not in r:
            h.atlanan_adlar.append(n)
            continue
        h.ad_ref[n] = r
    return h


def ad_degeri(h: Hesapci, ad: str):
    if ad in h.adlar:
        return h.adlar[ad]
    r = h.ad_ref.get(ad)
    if not r or ":" in r:
        return None
    sh, a = r.rsplit("!", 1)
    return h.cell(sh.strip("'").replace("''", "'"), a.replace("$", ""))


def _sayi(v):
    return v if isinstance(v, float) else (float(v) if isinstance(v, int) and not isinstance(v, bool) else None)


def yakinsat(sayfalar, dizi, adlar_metin, ciftler, sabit, tol, max_rounds, stall_rounds, log=None, dis=None):
    """Döngüleri makronun anlamıyla kapatır. Döner: (son hesapçı, açık hücre / çift, tur, durma nedeni)."""
    alanlar = [(c, _alan(adlar_metin[c]), _alan(adlar_metin[p])) for c, p in ciftler]
    yapis = {}
    for _, _, (ps, pc) in alanlar:
        for x in pc:
            v = sayfalar.get(ps, {}).get(x, (None, None))[1]
            yapis[(ps, x)] = v if _sayi(v) is not None else v
    # İlerleme çift başına izlenir: bir çiftin durması (ör. vergi döngüsü) kapanmakta olan başka çifti
    # (ör. üretim maliyeti) erken kesmesin. Açık çiftlerin hepsi durunca döngü biter.
    en_iyi, durgun, neden = {}, {}, "kapandı"
    kopya_hata = 0
    for tur in range(1, max_rounds + 1):
        t = time.time()
        h = hesapci_kur(sayfalar, dizi, adlar_metin, {**sabit, **yapis}, dis)
        acik, toplamlar, yeni = {}, {}, {}
        for ad, (cs, cc), (ps, pc) in alanlar:
            n, toplam = 0, 0.0
            for a, b in zip(cc, pc):
                v, eski = h.cell(cs, a), yapis[(ps, b)]
                if eski is None:
                    eski = 0.0                    # boş yapıştırma hücresi Excel'de 0'dır
                if v is None:
                    v = 0.0
                if _sayi(v) is not None and _sayi(eski) is not None:
                    fark = abs(v - eski)
                    if fark > tol:
                        n += 1
                        toplam += fark
                    yeni[(ps, b)] = v
                elif _sayi(v) is not None:
                    yeni[(ps, b)] = v
                    n += 1
                else:
                    yeni[(ps, b)] = eski          # hata ya da metin: makro gibi eski değer kalır
                    if isinstance(v, XErr):
                        kopya_hata += 1
            acik[ad] = n
            toplamlar[ad] = toplam
        if log:
            log(f"tur {tur}: {time.time() - t:.1f} sn, açık {sum(acik.values())}")
        h.kopya_hata = kopya_hata
        kopya_hata = 0
        if not sum(acik.values()):
            return h, acik, tur, neden
        for ad, t in toplamlar.items():
            if ad in en_iyi and t >= en_iyi[ad]:
                durgun[ad] = durgun.get(ad, 0) + 1
            else:
                en_iyi[ad], durgun[ad] = t, 0
        if all(durgun.get(ad, 0) >= stall_rounds for ad, n in acik.items() if n):
            return h, acik, tur, "ilerlemiyor"
        yapis = yeni
    return h, acik, max_rounds, "tur sınırı"


_KARMA_REF = re.compile(r"'?\[(\d+)\]((?:[^'!\[\]]|'')+)'?!")


def kitap_adi(kit: dict, n) -> str:
    """Dış kitabın dosya adı (modelin bağlantı kaydından); bulunamazsa numarasıyla."""
    hedef = (kit.get(n) or {}).get("hedef", "") if n is not None else ""
    return urllib.parse.unquote(Path(hedef.replace("\\", "/")).name) or f"dış bağlantı {n}"


def dis_kitap_bulgusu(kod: str, ad: str, sayi: int, ne: str, kabul, gecici: bool = False) -> Issue:
    """#91: bağlanmamış dış kitap Blocker; kullanıcının kabul listesindeki kitap Warning.
    `gecici` (#111, `config/engine_a.yaml › gecici_dis_kitap_kabul`): ayrıntılı girdiler gelene kadar
    bütün bağlanmamış dış kitaplar Warning olur ve her koşuda listelenir."""
    kabul_edildi = any(k.strip() and k.strip().lower() in ad.lower() for k in (kabul or []))
    sev = WARNING if (kabul_edildi or gecici) else BLOCKER
    if kabul_edildi:
        ek = " Kabul listesinde (config/engine_a.yaml)."
    elif gecici:
        ek = " Geçici kabul (#111): girdi pakette yok, değer modelden; ayrıntılı girdi gelince kaldırılacak."
    else:
        ek = " Girdi pakette yok; kitap pakete eklenmeli ya da kullanıcı kabul listesine almalı."
    return Issue(sev, kod, f"{ad}: {sayi} {ne} modelin önbellek değeriyle kaldı.{ek}")


def run(model, year: int, month: int, config: dict | None = None, sources=(), log=None,
        karma_girdiden: bool = True, degistir=None) -> dict:
    """Her istisna Blocker olur; sonuç sözlüğü her durumda döner.
    karma_girdiden=False yalnız teşhis içindir: karma girdi formülleri LibreOffice yolu gibi önbellekte kalır."""
    try:
        return _run(model, year, month, config, sources, log, karma_girdiden, degistir)
    except Exception as e:                           # sessiz yarıda kalma yok
        return {"lines": [], "issues": [Issue(BLOCKER, "py_istisna", f"{type(e).__name__}: {e}")]}


def _run(model, year: int, month: int, config: dict | None = None, sources=(), log=None,
         karma_girdiden: bool = True, degistir=None) -> dict:
    cfg = config or load_config()
    issues: list[Issue] = []
    model = Path(model)
    if model.suffix.lower() != ".xlsx":
        issues.append(Issue(BLOCKER, "py_motor_xlsx", "Python yolu yalnız .xlsx model okur."))
        return {"lines": [], "issues": issues}
    sayfalar = result_file.read(model, _sayfa_adlari(model)).sheets
    if degistir is not None:                        # formül kalıbı (src/kalip): model okunduktan sonra değişiklik
        issues.extend(degistir(sayfalar) or [])
        if any(i.severity == BLOCKER for i in issues):
            return {"lines": [], "issues": issues}
    dizi = dizi_hucreleri(model)
    adlar = loops.defined_names(model)
    ciftler = loops.loop_pairs(adlar, cfg.get("scope", "m"))

    # girdiler
    bag_tum = girdi.baglantilar(sayfalar)
    giris = set(cfg.get("input_sheets", []))
    # Motor A'nın girdi kapsamı: yalnız girdi sayfalarındaki bağlantılar bağlanır (LibreOffice yoluyla aynı)
    bag = {n: [x for x in it if x[0] in giris] for n, it in bag_tum.items()}
    bag = {n: it for n, it in bag.items() if it}
    bag_rapor = bag_tum                             # bağlanmayan her bağlantı aşağıda sayılır
    kit = girdi.dis_kitaplar(model)
    kabul = [str(k) for k in (cfg.get("kabul_edilen_dis_kitaplar") or [])]
    gecici = bool(cfg.get("gecici_dis_kitap_kabul", False))
    dosya_sayfa, degerler = {}, {}
    for s in sources:
        s = str(s)
        if Path(s).resolve() == model.resolve():
            continue
        try:
            ss = set(_sayfa_adlari(s))
        except Exception as e:                      # okunamayan girdi sessiz geçmez
            issues.append(Issue(BLOCKER, "py_girdi_okunamadi", f"{Path(s).name}: {e}"))
            continue
        if cfg["pl_sheet"] in ss:                    # modelin bir kopyası (aynı P&L sayfası): girdi değildir
            issues.append(Issue(INFO, "py_model_kopyasi", f"{Path(s).name}: model kopyası, girdi sayılmadı."))
            continue
        dosya_sayfa[s] = ss
    # girdi sayfalarındaki karma formüllerin (bağlantı + işlem) okuduğu kitap sayfaları: eşleme için bunlar da
    # gerekir; yalnız karma formülle okunan kitap (tek hücre bağlantısı yok) de girdi dosyasına bağlanır.
    karma_sayfa = {}
    for sh, cells in sayfalar.items():
        if sh not in giris:
            continue
        for ref, (f, _v) in cells.items():
            if isinstance(f, str) and "[" in f and not girdi._TEK.match(f):
                for m in _KARMA_REF.finditer(f):
                    karma_sayfa.setdefault(int(m.group(1)), set()).add(m.group(2).replace("''", "'"))
    esle_bag = {n: list(it) for n, it in bag.items()}
    for n, sler in karma_sayfa.items():
        esle_bag.setdefault(n, []).extend((None, None, s_, None) for s_ in sorted(sler))
    ad_ile = []
    es = girdi.esle(kit, dosya_sayfa, esle_bag, ad_ile=ad_ile)
    # yalnız karma formülle okunan kitapta sayfa adları azdır ve genel olabilir: dosya adı kökü de tutmalı
    for n in [n for n in es if n not in bag]:
        if girdi.ad_koku((kit.get(n) or {}).get("hedef", "")) != girdi.ad_koku(es[n]):
            del es[n]
    ad_ile = [(n, d) for n, d in ad_ile if n in es]
    for n, d in ad_ile:
        issues.append(Issue(INFO, "py_girdi_ad_ile", f"{kitap_adi(kit, n)}: aynı sayfa adlı birden çok girdi; "
                            f"dönemden bağımsız dosya adı köküyle {Path(d).name} seçildi."))
    for n, items in bag_rapor.items():
        items = [x for x in items if n not in es or x[0] not in giris]
        if not items:
            continue
        kapsamda = [x for x in items if x[0] in giris]
        gerek = {x[2] for x in kapsamda}
        aday = [d for d, ss in dosya_sayfa.items() if gerek <= ss] if kapsamda else []
        if len(aday) > 1:
            kok = girdi.ad_koku((kit.get(n) or {}).get("hedef", ""))
            aday = [d for d in aday if girdi.ad_koku(d) == kok] or aday
        ad = kitap_adi(kit, n)
        if len(aday) > 1:
            issues.append(Issue(BLOCKER, "py_girdi_iki_aday", f"{ad}: {len(aday)} girdi dosyası aynı sayfalara sahip."))
        else:
            issues.append(dis_kitap_bulgusu("py_bagsiz_dis_baglanti", ad, len(items), "bağlantı hücresi", kabul, gecici))
    for d in set(es.values()):
        need = {x[2] for n, f in es.items() if f == d for x in esle_bag[n]}
        need = sorted(need)
        degerler[d] = {k: {c: v for c, (f, v) in cells.items()} for k, cells in result_file.read(d, need).sheets.items()}
    sabit = girdi.sabitler(bag, {n: d for n, d in es.items() if n in bag}, degerler)
    from ..model_kod.hesapci import _YOK

    def dis(n, sayfa, hucre):
        if not karma_girdiden:
            return _YOK
        d = es.get(n)
        if d is None or sayfa not in degerler.get(d, {}):
            return _YOK
        v = degerler[d][sayfa].get(hucre)
        return float(v) if isinstance(v, int) and not isinstance(v, bool) else v
    # girdi kitabına bağlı ama tek hücre bağlantısı olmayan formüller (ör. bağlantı + elle sayı): modelde elle düzeltme
    karma = sorted(f"{sh}!{ref}" for sh, cells in sayfalar.items() if sh in giris for ref, (f, _v) in cells.items()
                   if isinstance(f, str) and any(f"[{n}]" in f for n in es) and not girdi._TEK.match(f))
    if karma:
        issues.append(Issue(WARNING, "py_karma_girdi_formulu",
                            f"{len(karma)} hücrede girdi bağlantısı başka bir işlemle birlikte (elle düzeltme olabilir); "
                            "değer girdiden okunup formül uygulanır. Kaynağı ekibe sorulmalı.", location="; ".join(karma)))
    bos = sum(1 for v in sabit.values() if v is None)
    if bos:
        issues.append(Issue(WARNING, "py_girdi_bos", f"{bos} bağlantı hücresinin kaynağı boş; Excel gibi 0 okundu."))
    issues.append(Issue(INFO, "py_girdi_baglandi", f"{len(sabit)} bağlantı hücresine girdi yazıldı ({len(set(es.values()))} dosya)."))

    tol_ad = cfg.get("tolerance_name", "Tolerance")
    h0 = hesapci_kur(sayfalar, dizi, adlar, None, dis)
    tol = ad_degeri(h0, tol_ad)
    if h0.atlanan_adlar:
        issues.append(Issue(WARNING, "py_ad_atlandi", f"{len(h0.atlanan_adlar)} tanımlı ad dış dosyaya ya da #REF'e gidiyor; hesaplanmadı.",
                            location="; ".join(h0.atlanan_adlar)))
    if not isinstance(tol, (int, float)):
        issues.append(Issue(BLOCKER, "py_tolerans", f"{tol_ad} okunamadı."))
        return {"lines": [], "issues": issues}
    t0 = time.time()
    h, acik, tur, neden = yakinsat(sayfalar, dizi, adlar, ciftler, sabit, float(tol),
                                   cfg.get("max_rounds", 200), cfg.get("stall_rounds", 3), log, dis)
    issues.append(Issue(INFO, "py_dongu", f"{tur} tur, {time.time() - t0:.0f} sn, durum: {neden}."))
    for ad, n in acik.items():
        if n:
            sev = BLOCKER if ad in cfg.get("blocking_pairs", []) else WARNING
            issues.append(Issue(sev, "py_dongu_acik", f"{ad}: {n} hücre kapanmadı ({neden})."))

    # P&L: modelin satır düzeni, koşu ayı kolonu hesaplanmış değerle
    pl = cfg["pl_sheet"]
    cells = sayfalar[pl]
    maxr = max(int(re.sub(r"[A-Z]+", "", k)) for k in cells)
    maxc = max(col2n(re.sub(r"\d+", "", k)) for k in cells)
    rows = [[cells.get(f"{n2col(c)}{r}", (None, None))[1] for c in range(1, maxc + 1)] for r in range(1, maxr + 1)]
    yer = month_column(rows, cfg["period_label"], year, month)
    if not yer:
        # kayıtlı başlık değeri bozuk olabilir (çevrilmiş kopya): dönem satırı hesaplanmış değerle denenir
        for r, row in enumerate(rows, 1):
            if any(isinstance(c, str) and c.strip() == cfg["period_label"] for c in row):
                for c in range(1, maxc + 1):
                    ref = f"{n2col(c)}{r}"
                    if cells.get(ref, (None,))[0]:
                        v = h.cell(pl, ref)
                        rows[r - 1][c - 1] = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
        yer = month_column(rows, cfg["period_label"], year, month)
    if not yer:
        issues.append(Issue(BLOCKER, "py_ay_kolonu", f"{pl}: {year}-{month:02d} kolonu bulunamadı."))
        return {"lines": [], "issues": issues}
    r0, c0 = yer
    hesaplanamayan = 0
    for r in range(r0 + 2, maxr + 1):
        for c in range(1, c0 + 1):                 # etiket kolonları da formülden hesaplanır (önbellek boş olabilir)
            lr = f"{n2col(c)}{r}"
            if cells.get(lr, (None,))[0]:
                try:
                    lv = h.cell(pl, lr)
                except ValueError:                 # etiket hesaplanamazsa önbellekteki etiket kalır
                    continue
                if not isinstance(lv, XErr):
                    rows[r - 1][c - 1] = lv
        ref = f"{n2col(c0 + 1)}{r}"
        if cells.get(ref, (None,))[0]:
            v = h.cell(pl, ref)
            if isinstance(v, XErr):
                hesaplanamayan += 1
            rows[r - 1][c0] = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v
    if h.sayac.get("dongusel_basvuru"):
        issues.append(Issue(WARNING, "py_dongusel_basvuru", f"{len(h.sayac['dongusel_basvuru'])} hücre (döngüsel başvuru, 0 okundu)."))
    bag_hucre = {(sh, ref) for it in bag_tum.values() for sh, ref, _s, _c in it}   # yukarıda sayıldı
    for n, kume in sorted(getattr(h, "dis_onbellek_kitap", {}).items(), key=lambda x: str(x[0])):
        kume = kume - bag_hucre
        if kume:
            issues.append(dis_kitap_bulgusu("py_dis_onbellek", kitap_adi(kit, n), len(kume),
                                            "hücrede formül içindeki dış başvuru", kabul, gecici))
    if getattr(h, "kopya_hata", 0):
        issues.append(Issue(WARNING, "py_kopya_hata", f"son turda {h.kopya_hata} kopya hücresi hata verdi; yapıştırma değeri değişmedi."))
    if hesaplanamayan:
        issues.append(Issue(WARNING, "py_pl_hata", f"{pl}: {hesaplanamayan} satır Excel hatası verdi (modelde de hata olabilir)."))
    # girdi bağlantısı → kaynak hücre (EBITDA zinciri ve hata hücresi sınıflaması için; src/engine_a/etki.py)
    kaynak = {(sh, ref.replace("$", "")): (Path(es[n]).name, s2, c2.replace("$", ""))
              for n, it in bag.items() if n in es for sh, ref, s2, c2 in it}
    kitap = {n: Path(d).name for n, d in es.items()}
    # stok kontrolü: koşu ayında kapanış stoğu eksiye dönen kalem bilgi olarak bildirilir (kullanıcı, 15.12.2026)
    from ..model_kod import stok_kontrol
    stok_b, stok_hata = buyuk_yiginda(lambda: stok_kontrol.negatif_stoklar(h, sayfalar, n2col(c0 + 1), cfg))
    issues += stok_b if stok_hata is None and stok_b is not None else [Issue(
        WARNING, "stok_kontrol_yapilamadi", f"eksi stok kontrolü çalışmadı: {type(stok_hata).__name__}")]
    return {"lines": pl_lines(rows, c0, r0), "issues": issues, "rounds": tur, "open": acik,
            "hesapci": h, "sayfalar": sayfalar, "kolon": n2col(c0 + 1), "kaynak": kaynak, "kitap": kitap,
            "model_adi": model.name, "ciftler": ciftler, "adlar": adlar}


def buyuk_yiginda(fn):
    """`fn()`'i derin formül zincirleri için büyük yığınlı bir iş parçacığında çalıştırır; (sonuç, istisna) döner."""
    import threading
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 200000))
    eski = threading.stack_size()
    threading.stack_size(1 << 29)
    kutu: dict = {}

    def _is():
        try:
            kutu["sonuc"] = fn()
        except Exception as e:                       # çağırana taşınır; sessiz değil
            kutu["hata"] = e
    try:
        th = threading.Thread(target=_is)
        th.start()
        th.join()
    finally:
        threading.stack_size(eski)
    return kutu.get("sonuc"), kutu.get("hata")


def calistir(model, year: int, month: int, config: dict | None = None, sources=(), log=None, degistir=None) -> dict:
    """`run`'ı büyük yığınlı iş parçacığında çalıştırır.
    İş parçacığı sonuç vermeden biterse (yığın taşması gibi) Blocker döner; sessiz yarıda kalma yok."""
    out, _hata = buyuk_yiginda(lambda: run(model, year, month, config, sources, log, degistir=degistir))
    if not out:
        return {"lines": [], "issues": [Issue(BLOCKER, "py_istisna", "koşu yarıda kaldı (iş parçacığı sonuç vermedi)")]}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Motor A – Python yolu")
    ap.add_argument("--model", required=True)
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--source", action="append", default=[])
    a = ap.parse_args(argv)
    out = calistir(a.model, a.year, a.month, sources=a.source, log=lambda m: print(m, flush=True))
    for i in out.get("issues", []):
        print(f"{i.severity:8} {i.code}: {i.message}")
    print(f"P&L satırı: {len(out.get('lines', []))}")
    return 1 if any(i.severity == BLOCKER for i in out.get("issues", [])) else 0


if __name__ == "__main__":
    raise SystemExit(main())

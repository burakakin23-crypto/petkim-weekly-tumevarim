"""Dikey dilim 1 – ticari ürünler bloğu, girdileri paketteki dosyadan etiketle (gece otomasyonu, STAR Tur 4 iş sırası).

Akış: (1) etiketli okuyucu: Model Alt'ın 'M-Traded G.Inputs' sayfasından ürün etiketleriyle (adres ezberlenmez) alış miktarı / fiyatı,
yurt içi / ihracat satış miktarı ve fiyatı; her değer dosya, sayfa, hücre ve etiket taşır. (2) Mutabakat (Ö7): aynı değerler
modelin bağlantı hücrelerinden (Motor A hesapçısı) okununca eşit mi – eşit sayısı / toplam. (3) Blok kendi koduyla hesaplanır
(`ticari.compute`); sonuç modelle aynı mı. (4) Kaynak sayımı: girdi (Model Alt), açılış (model hücresi; stok girdisi pakette
yok → kaynak açığı).
Kural (ticari ürünlerin stoklu / stoksuz olması) kararlaştırılmadı; blok modeli aynalar (ticari.py notu).
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from . import ticari

import datetime as _dt
_EXCEL_SIFIR = _dt.datetime.fromordinal(693594)   # Excel seri tarih sıfırı (gün sayısı olarak yazıldı)


def ay_kolonlari(cells: dict, year: int, ilk_ay: int, son_ay: int) -> tuple[list[str], list[str]]:
    """Kaynağın KENDİ dönem başlığından ('End of period' satırı) ilk_ay..son_ay kolonları (STAR Tur 5: kolon harfi modelden
    alınmaz). Döner: (kolonlar, eksik aylar). Tarih hücresi datetime ya da Excel seri sayısı olabilir."""
    import datetime as dt
    satir = None
    for ref, (_f, v) in cells.items():
        m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
        if m and int(m.group(2)) <= 12 and isinstance(v, str) and v.strip() == "End of period":
            satir = m.group(2)
            break
    bulunan = {}
    if satir:
        for ref, (_f, v) in cells.items():
            m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
            if not m or m.group(2) != satir:
                continue
            if isinstance(v, (int, float)) and not isinstance(v, bool) and 20000 < v < 80000:
                v = _EXCEL_SIFIR + dt.timedelta(days=float(v))
            if isinstance(v, (dt.datetime, dt.date)) and v.year == year and ilk_ay <= v.month <= son_ay:
                bulunan.setdefault(v.month, []).append(m.group(1))
    kol = [bulunan[a][0] for a in range(ilk_ay, son_ay + 1) if len(bulunan.get(a, [])) == 1]
    eksik = [a for a in range(ilk_ay, son_ay + 1) if len(bulunan.get(a, [])) != 1]
    return kol, eksik


def etiketli_oku(cells: dict, kolonlar: list[str], dosya: str, sayfa: str, etiket_kolonu: str = "D"):
    """ticari.read_inputs ile aynı değerler + her değerin kaynağı: {(ürün, kolon, alan): (dosya, sayfa, hücre, etiket)}.
    Döner: (değerler, kaynak, bulgular). Bulgular: beklenen etiketi olmayan alan ('varsayilan' – sessiz sıfır değil) ve
    aynı etiketin birden çok satırda geçmesi ('belirsiz')."""
    degerler = ticari.read_inputs(cells, kolonlar, etiket_kolonu)
    satir, cift = {}, set()
    for ref, (_f, v) in cells.items():
        m = re.fullmatch(rf"{etiket_kolonu}(\d+)", ref)
        if m and isinstance(v, str):
            e = ticari.norm(v)
            if e in satir and satir[e] != int(m.group(1)):
                cift.add(e)
            satir[e] = int(m.group(1))
    kaynak, bulgu = {}, {"varsayilan": [], "belirsiz": sorted(cift)}
    for urun in degerler:
        for alan, son in ticari.SUFFIX.items():
            r = satir.get(urun + son)
            if r is None:
                bulgu["varsayilan"].append((urun, alan))
                continue
            for k in kolonlar:
                kaynak[(urun, k, alan)] = (dosya, sayfa, f"{k}{r}", urun + son)
    return degerler, kaynak, bulgu


def mutabakat(a: dict, b: dict) -> dict:
    """İki okuma (ürün → kolon → Month) alan alan eşit mi. Döner: eşit / toplam ve farklı alanların listesi."""
    toplam = esit = 0
    farkli, eksik = [], []
    for urun in sorted(set(a) | set(b)):
        if urun not in a or urun not in b:
            eksik.append(urun)
            continue
        for k in a[urun]:
            for alan in ticari.SUFFIX:
                toplam += 1
                x, y = getattr(a[urun][k], alan), getattr(b[urun].get(k, ticari.Month()), alan)
                if abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y)):
                    esit += 1
                else:
                    farkli.append((urun, k, alan))
    return {"toplam": toplam, "esit": esit, "farkli": farkli, "eksik_urun": eksik}


def dilim(ma: dict, model_alt: str | Path, onceki: list[str], kolon: str, year: int | None = None,
          aylar: tuple[int, int] | None = None) -> dict:
    """Ticari blok dikey dilimi. ma: py_motor sonucu (hesapçı, sayfalar); onceki / kolon: modelin forecast kolonları (yalnız
    A' tarafı ve modelle kıyas için). aylar: (ilk ay, koşu ayı) verilirse Model Alt'ın kolonları kendi başlığından bulunur."""
    from ..readers import result_file
    h, S = ma["hesapci"], ma["sayfalar"]
    sh = "M-Traded G.Inputs"
    alt = result_file.read(str(model_alt), [sh]).sheets.get(sh, {})
    if year is not None and aylar is not None:
        alt_kol, eksik_ay = ay_kolonlari(alt, year, *aylar)
    else:
        alt_kol, eksik_ay = list(onceki), []
    if eksik_ay or len(alt_kol) != len(onceki):
        return {"blocker": f"Model Alt dönem başlığında ay bulunamadı ya da birden çok kolonda: {eksik_ay}"}
    girdi_alt, kaynak, okuma_bulgu = etiketli_oku(alt, alt_kol, Path(model_alt).name, sh)
    yeniden = dict(zip(alt_kol, onceki))          # Model Alt kolonu → modelin aynı ayı (yalnız kıyas için)
    girdi = {u: {yeniden[k]: m for k, m in a.items()} for u, a in girdi_alt.items()}
    # modelin bağlantı hücrelerinden aynı değerler (A' yolu)
    TI = S[sh]
    hucre = {k: (None, h.cell(sh, k) if k[0] != "D" else val) for k, (f, val) in TI.items()
             if k.startswith("D") or re.fullmatch(rf"(?:{'|'.join(onceki)})\d+", k)}
    model_okuma = ticari.read_inputs(hucre, onceki)
    mt = mutabakat(girdi, model_okuma)
    # açılış: 'Traded G.Inv Inputs' (model sayfası; stok girdisi pakette yok → model hücresi)
    inv = S.get("Traded G.Inv Inputs", {})
    acilis = {}
    for k, (_f, val) in inv.items():
        m = re.fullmatch(r"D(\d+)", k)
        if m and isinstance(val, str):
            g, i = inv.get(f"G{m.group(1)}", (None, 0))[1], inv.get(f"I{m.group(1)}", (None, 0))[1]
            acilis[ticari.norm(val)] = (float(g) if isinstance(g, (int, float)) else 0.0,
                                        float(i) if isinstance(i, (int, float)) else 0.0)
    kendi = {u: ticari.compute(a, onceki, acilis.get(u, (0.0, 0.0)))[kolon] for u, a in girdi.items()}
    aa = {u: ticari.compute(a, onceki, acilis.get(u, (0.0, 0.0)))[kolon] for u, a in model_okuma.items()}
    ayni = sum(1 for u in kendi if u in aa and abs(kendi[u].gross_profit - aa[u].gross_profit) <= 1e-6 * max(1.0, abs(aa[u].gross_profit)))
    sayac = Counter(girdi=len(kaynak), model_hucresi=2 * sum(1 for u in kendi if u in acilis))   # açılış: model hücresi
    sayac["varsayilan"] = len(okuma_bulgu["varsayilan"])
    # modelin KENDİ hesapladığı ticari P&L ile kıyas (STAR Tur 5 d): gelir ve satış maliyeti ayrı ayrı
    from .elle_kontrol import ebitda_koprusu
    k_ = ebitda_koprusu(h, S, kolon, onceki, ticari_girdi=girdi)
    model_kiyas = {a: {"elle_esit_model": k_["elle_model_ile_esit"][a]} for a in ("ticari gelir", "ticari satış maliyeti")}
    stok = {"acilisi_sifirdan_farkli": sum(1 for u in kendi if any(abs(x) > 1e-9 for x in acilis.get(u, (0.0, 0.0)))),
            "alis_satistan_farkli": sum(1 for u, a in girdi.items()
                                        if abs(a[kolon].purchase_qty - (a[kolon].dom_qty + a[kolon].exp_qty)) > 1e-9),
            # zincir önceki aydan başlarsa önceki ayın alış ≠ satışı koşu ayına açılış taşır (STAR Tur 6)
            "onceki_aylarda_alis_satistan_farkli": sum(1 for u, a in girdi.items() if any(
                abs(a[k].purchase_qty - (a[k].dom_qty + a[k].exp_qty)) > 1e-9 for k in onceki if k != kolon))}
    return {"mutabakat": mt, "urun": len(kendi), "ayni_fonksiyon_kiyasi": ayni, "model_kiyasi": model_kiyas,
            "kaynak_sayaci": dict(sayac), "okuma_bulgu": okuma_bulgu, "model_alt_kolonlari": alt_kol, "stok": stok,
            "kopru_model_hucresi": k_["model_hucresi_girdi"],
            "acilis_eksik_urun": sorted(u for u in kendi if u not in acilis)}


def ticari_girdisi(ma: dict, model_alt, onceki: list[str], year: int, aylar: tuple[int, int]) -> dict:
    """Köprüye verilecek ticari girdi: Model Alt'tan etiketle, modelin ay kolonu adlarıyla (ürün → kolon → Month)."""
    from ..readers import result_file
    sh = "M-Traded G.Inputs"
    alt = result_file.read(str(model_alt), [sh]).sheets.get(sh, {})
    kol, eksik = ay_kolonlari(alt, year, *aylar)
    if eksik or len(kol) != len(onceki):
        raise ValueError(f"Model Alt dönem başlığında ay bulunamadı: {eksik}")
    g, _k, _b = etiketli_oku(alt, kol, Path(model_alt).name, sh)
    yeniden = dict(zip(kol, onceki))
    return {u: {yeniden[k]: m for k, m in a.items()} for u, a in g.items()}

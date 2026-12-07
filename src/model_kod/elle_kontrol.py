"""Elle bloklarla Motor A kontrolü (gece denemesi; hakem değil, onun ön adımı).

Python yolunun hesapladığı model hücreleri, modelin formülleri kullanılmadan elle kurulan bloklarla karşılaştırılır:
blok 4 (M-CP kalemleri), üretimden satış maliyeti, duruş tüketimi, bakım duruş gideri. Çıktı yalnız sayımdır.
"""
from __future__ import annotations

import re

from . import blok4, durus


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def _esit(a, b, goreli=1e-6):
    return abs(a - b) <= goreli * max(1.0, abs(b))


def kontrol(h, S: dict, K: str, tol: float = 1e-3) -> list[dict]:
    """tol: döngü kalemleri için mutlak tolerans – modelin kendi yakınsama toleransı (Motor A döngüyü bununla kapatır)."""
    out = []
    g = blok4.okuyucu_girdileri(h, S, K)
    pcu, x, tur, bl = blok4.coz(g)
    CP = S["M-CP"]
    lab = lambda D, r: " ".join(str(D.get(f"D{r}", (None, ""))[1] or "").split())
    kop = {}
    # kopya alanı: aynı adın İLK formüllü satırı (aşağıdaki kontrol satırları aynı adı taşır)
    for r in sorted(int(k[len(K):]) for k, (f, _v) in CP.items() if re.fullmatch(rf"{K}\d+", k) and isinstance(f, str)):
        a = lab(CP, r)
        if a in x and a not in kop:
            kop[a] = _num(h.cell("M-CP", f"{K}{r}"))
    e = sum(1 for a, v in kop.items() if abs(x[a] - v) <= tol)
    out.append({"blok": "Üretim maliyeti döngüsü (M-CP kalemleri)", "toplam": len(kop), "esit": e,
                "not": bl or f"{tur} tur; tolerans modelinki", "bulgular": g.bulgular, "sayac": g.sayac})
    # üretimden satış maliyeti
    OC, PL = S["M- OC"], S["M-PL"]
    q = {}
    for k, (f, v) in OC.items():
        m = re.fullmatch(r"D(\d+)", k)
        if m and isinstance(v, str):
            mq = re.fullmatch(r"(.+?) (?:Domestic|Export) - Sales Quantity", " ".join(v.split()))
            if mq:
                q[mq.group(1)] = q.get(mq.group(1), 0.0) + _num(h.cell("M- OC", f"{K}{m.group(1)}"))
    rows = {lab(PL, int(k[1:])): int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k)}
    tg = sorted(int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k) and lab(PL, int(k[1:])) == "Trade Goods")
    son = rows.get("Total Sales", 0)
    n = es = 0
    fiyatsiz: list[str] = []
    for k in PL:
        m = re.fullmatch(r"D(\d+)", k)
        if not m:
            continue
        r = int(m.group(1))
        l = lab(PL, r)
        if son < r < (tg[1] if len(tg) > 1 else 10 ** 6) and l.endswith(" - Cost of Sales"):
            a = l[: -len(" - Cost of Sales")]
            u = blok4.fiyat_kontrollu(a, q.get(a, 0.0), g, pcu, fiyatsiz)
            n += 1
            es += _esit(-q.get(a, 0.0) * u, _num(h.cell("M-PL", f"{K}{r}")))
    out.append({"blok": "Üretimden satış maliyeti (M-PL)", "toplam": n, "esit": es,
                "not": f"stok fiyatı olmayan satışlı ürün: {', '.join(fiyatsiz)}" if fiyatsiz else "", "bulgular": [],
                "fiyatsiz": list(fiyatsiz)})
    if "M-Idle T & Maintanance S" in S:
        n0 = len(fiyatsiz)
        L = durus.duruslar(h, S, K, g, pcu, kayit=fiyatsiz)
        fd = fiyatsiz[n0:]      # duruşta bulunan fiyatsız kalemler de sonuca döner (gece Tur 43 eleştirmen)
        for b, ad in (("durus_tuketimi", "Duruş tüketimi"), ("bakim", "Bakım duruş gideri")):
            sec = [(e_, m_) for bb, _t, e_, m_ in L if bb == b]
            out.append({"blok": ad, "toplam": len(sec), "esit": sum(1 for e_, m_ in sec if _esit(e_, m_)),
                        "not": f"stok fiyatı olmayan kalem: {', '.join(fd)}" if fd else "", "bulgular": [],
                        "fiyatsiz": list(fd)})
    return out


def ebitda_koprusu(h, S: dict, K: str, onceki: list[str], ticari_girdi: dict | None = None) -> dict:
    """EBITDA = elle kurulan kısımlar + model satırı olarak alınan kısımlar; ikincisinin kaynağı etiketlenir.
    onceki: koşu ayına kadar forecast ay kolonları (ticari stok devri için), ör. ['U', 'V']."""
    from . import ticari
    PL = S["M-PL"]
    lab = lambda D, r: " ".join(str(D.get(f"D{r}", (None, ""))[1] or "").split())
    v = lambda sh, c: _num(h.cell(sh, c))
    satir = {}
    for k in PL:
        if re.fullmatch(r"D\d+", k):
            satir.setdefault(lab(PL, int(k[1:])), int(k[1:]))
    g = blok4.okuyucu_girdileri(h, S, K)
    pcu, x, tur, bl = blok4.coz(g)
    tg = sorted(int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k) and lab(PL, int(k[1:])) == "Trade Goods")
    son_gelir, son_smm = satir["Total Sales"], satir["Total Cost of Sales"]
    # üretim: miktar × fiyat ve miktar × stok fiyatı
    OC = S["M- OC"]
    q, p = {}, {}
    for k, (f, val) in OC.items():
        m = re.fullmatch(r"D(\d+)", k)
        if m and isinstance(val, str):
            l = " ".join(val.split())
            mq = re.fullmatch(r"(.+?) (Domestic|Export) - Sales Quantity", l)
            mp = re.fullmatch(r"(.+?) (Domestic|Export) Sales - Unit Price", l)
            if mq:
                q[(mq.group(1), mq.group(2))] = q.get((mq.group(1), mq.group(2)), 0.0) + v("M- OC", f"{K}{m.group(1)}")
            if mp:
                p[(mp.group(1), mp.group(2))] = v("M- OC", f"{K}{m.group(1)}")
    uretim_gelir = uretim_smm = 0.0
    fiyatsiz: list[str] = []
    for k in PL:
        m = re.fullmatch(r"D(\d+)", k)
        if not m:
            continue
        r, l = int(m.group(1)), lab(PL, int(m.group(1)))
        if r < tg[0] and l.endswith(" - Sales Revenue"):
            a = l[:-16]
            uretim_gelir += sum(q.get((a, t), 0.0) * p.get((a, t), 0.0) for t in ("Domestic", "Export"))
        if son_gelir < r < tg[1] and l.endswith(" - Cost of Sales"):
            a = l[:-16]
            miktar = sum(q.get((a, t), 0.0) for t in ("Domestic", "Export"))
            uretim_smm -= miktar * blok4.fiyat_kontrollu(a, miktar, g, pcu, fiyatsiz)   # sessiz 0 değil: listelenir
    # ticari: blok 1, girdiler hesapçıdan
    TI = S["M-Traded G.Inputs"]
    hucre = {k: (None, h.cell("M-Traded G.Inputs", k) if k[0] != "D" else val) for k, (f, val) in TI.items()
             if k.startswith("D") or re.fullmatch(rf"(?:{'|'.join(onceki)})\d+", k)}
    inv = S.get("Traded G.Inv Inputs", {})
    acilis = {}
    for k, (f, val) in inv.items():
        m = re.fullmatch(r"D(\d+)", k)
        if m and isinstance(val, str):
            acilis[ticari.norm(val)] = (_num(inv.get(f"G{m.group(1)}", (None, 0))[1]), _num(inv.get(f"I{m.group(1)}", (None, 0))[1]))
    ticari_gelir = ticari_smm = 0.0
    model_okuma = ticari.read_inputs(hucre, onceki)
    # sayaç kapsamı (STAR Tur 1/3): ticari girdileri model hücresinden okunuyorsa sayılır; etiketli okuyucudan (Model Alt)
    # geliyorsa yalnız açılış (stok girdisi pakette yok) model hücresi kalır
    kaynak_girdi = ticari_girdi if ticari_girdi is not None else model_okuma
    if ticari_girdi is None:
        g.sayac["model_hucresi_ticari_girdi"] = len(model_okuma) * len(onceki) * len(ticari.SUFFIX)
    g.sayac["model_hucresi_ticari_acilis"] = 2 * sum(1 for u in kaynak_girdi if u in acilis)
    for urun, aylar in kaynak_girdi.items():
        r_ = ticari.compute(aylar, onceki, acilis.get(urun, (0.0, 0.0)))[K]
        ticari_gelir += r_.revenue
        ticari_smm -= r_.cogs
    L = durus.duruslar(h, S, K, g, pcu, kayit=fiyatsiz) if "M-Idle T & Maintanance S" in S else []
    durus_t = -sum(e for b, _t, e, _m in L if b == "durus_tuketimi")
    bakim = -sum(e for b, _t, e, _m in L if b == "bakim")
    elle = {"üretim geliri": uretim_gelir, "üretim satış maliyeti": uretim_smm, "ticari gelir": ticari_gelir,
            "ticari satış maliyeti": ticari_smm, "duruş tüketimi": durus_t, "bakım duruş gideri": bakim}
    model_satirlari = ["Petlim", "WPP", "Port", "Penalty Interest Revenue", "Trade Goods Warehouse Expense",
                       "Marketing, Selling & Distribution Expenses", "General Administrative Expenses",
                       "Other Income/Expense, net", "Petlim - Operating Expenses", "WPP - Operating Expenses",
                       "Port - Operating Expenses", "Equity Pickup - STAR Rafineri", "Equity Pickup - Spare 1",
                       "Equity Pickup - Spare 2", "Total Depreciation", "Other"]
    # Petlim/WPP/Port hem gelir hem maliyet bölümünde aynı adla: ikisi de alınır
    model = {}
    for ad in model_satirlari:
        rs = [int(k[1:]) for k in PL if re.fullmatch(r"D\d+", k) and lab(PL, int(k[1:])) == ad
              and ((tg[0] < int(k[1:]) < son_gelir) or int(k[1:]) > tg[1])]
        if ad in ("Petlim", "WPP", "Port"):           # gelir ve maliyet bölümleri; amortisman kırılımındaki aynı adlar hariç
            rs = [r for r in rs if r < son_smm]
        if ad in ("Petlim",):
            rs = [r for r in rs if (PL.get(f"{K}{r}", (None,))[0] or "").startswith("=IF(")]
        if ad == "Other":
            rs = [r for r in rs if r > satir["Total Depreciation"]]
        model[ad] = sum(v("M-PL", f"{K}{r}") for r in rs)
    ebitda = v("M-PL", f"{K}{satir['EBITDA']}")
    kalan = ebitda - sum(elle.values()) - sum(model.values())
    kontrol_ = {"üretim geliri": sum(v("M-PL", f"{K}{r}") for r in range(1, tg[0]) if lab(PL, r).endswith(" - Sales Revenue")),
                "üretim satış maliyeti": sum(v("M-PL", f"{K}{r}") for r in range(son_gelir + 1, tg[1]) if lab(PL, r).endswith(" - Cost of Sales")),
                "ticari gelir": sum(v("M-PL", f"{K}{r}") for r in range(tg[0] + 1, son_gelir) if lab(PL, r).endswith(" - Sales Revenue")),
                "ticari satış maliyeti": sum(v("M-PL", f"{K}{r}") for r in range(tg[1] + 1, son_smm) if lab(PL, r).endswith(" - Cost of Sales")),
                "duruş tüketimi": v("M-PL", f"{K}{satir['Idle Time Costs']}"),
                "bakım duruş gideri": v("M-PL", f"{K}{satir['Maintenance Shutdown Expense']}")}
    return {"elle": elle, "elle_model_ile_esit": {k: _esit(elle[k], kontrol_[k]) for k in elle}, "referans_elle": kontrol_,
            "model": model, "ebitda": ebitda, "kalan": kalan, "kalan_sifir": abs(kalan) <= 1e-6 * max(1.0, abs(ebitda)),
            "fiyatsiz_urun": fiyatsiz, "model_hucresi_girdi": model_hucresi_girdileri(g.sayac)}


# `blok4.sayac`'ta model hücresinden okunan girdi sayıları: `model_hucresi*` anahtarları + alım tarafı (devir / elle
# fiyat). `sabit_taninmayan_formul` `model_hucresi_m_cp_sabit_fiyat`'ın alt kümesi olduğundan ayrıca sayılmaz.
MODEL_HUCRESI_EK = ("alim_model_hucresi",)


def model_hucresi_girdileri(sayac: dict) -> dict:
    return {k: v for k, v in sayac.items() if (k.startswith("model_hucresi") or k in MODEL_HUCRESI_EK) and v}


def pl_zinciri(kopru: dict):
    """`ebitda_koprusu` sonucunu Moderatör'ün `elle_pl` zincirine bağlar: elle satırlar `elle`, model satırları
    `model_hucresi`; değerler zaten işaretli olduğundan işaret +1. Döner: (ZincirSonucu, kıyas bulguları)."""
    from .elle_pl import ELLE, MODEL_HUCRESI, Deger, PLSatiri, kiyas, pl_zincir
    satirlar = [PLSatiri(ad, Deger(v, ELLE, "elle blok")) for ad, v in kopru["elle"].items()]
    satirlar += [PLSatiri(ad, Deger(v, MODEL_HUCRESI, "M-PL")) for ad, v in kopru["model"].items()]
    sonuc = pl_zincir(satirlar)
    # elle satırların girdilerinden hâlâ model hücresinden okunanların sayısı (yapısal kapının ölçüsü):
    # "modelsiz" ancak hem model_hucresi satırı hem bu sayı sıfırken söylenebilir
    mhg = sum((kopru.get("model_hucresi_girdi") or {}).values())
    sonuc.sayac["elle_satir_model_hucresi_girdisi"] = mhg
    from ..kapi import deger_tarafi                     # tek tanımın değer tarafı (K-G7); "modelsiz" sonucu kapıdadır
    from .elle_pl import kaynak_sayaci
    sonuc.sayac["modelsiz"] = int(deger_tarafi(kaynak_sayaci(sonuc.sayac))["temiz"])
    referans = {ad: v for ad, v in kopru["model"].items()}
    referans.update(kopru.get("referans_elle", {}))
    bulgu = kiyas(sonuc, referans, tol=1e-6 * max(1.0, abs(kopru["ebitda"])))
    return sonuc, bulgu

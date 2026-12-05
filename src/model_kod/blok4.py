"""Blok 4 – üretim maliyeti döngüsü, elle denklemlerle (gece tartışması, Tur 19; STAR Öneri A yolu).

Modelin formülleri değil, modelden okunan YAPI kullanılır (docs/model_maliyet_yapisi.md §2–5; ekip teyidi yok):
  tesis birim maliyeti_p = (Σ tüketim × fiyat + sabit − Σ yan ürün miktarı × yan ürün fiyatı) / üretim_p
  tüketim fiyatı         = kimyasal / ambalaj fiyatı (sabit) ya da stok ağırlıklı ortalaması:
                           (açılış değeri + x_kalem × üretim + alım fiyatı × alım) / (açılış + üretim + alım)
  M-CP kalemi x_k        = sınıfına göre: tesis birim maliyeti | oran × tesis birim maliyeti |
                           oran × başka kalemin x'i | oran × stok fiyatı | sabit (girdiden)
  M-CP'de olmayan yan ürün: modelin verdiği fiyat (girdi; ör. alım fiyatı).
Makro gibi tur tur çözülür (Jacobi); kapanmazsa Blocker (#84).

`okuyucu_girdileri` gerçek modelden bu yapının girdilerini çıkarır (değerleri hesapçıdan, yalnız döngü dışı
hücrelerden); `coz` saf hesaptır ve yalnız bu girdilerle çalışır.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .stok import OFS


@dataclass
class Girdiler:
    tesisler: dict          # ad → tesis_oku.TesisOku
    kalem: dict             # M-CP adı → sınıf demeti
    stok: dict              # ad → (açılış q, açılış v, üretim q, alım q, alım fiyatı)
    bulgular: list[str] = field(default_factory=list)
    sayac: dict = field(default_factory=dict)   # sessiz dal sayımları (gece Tur 25 Moderatör işi 2)
    blok: dict = field(default_factory=dict)    # ad → stok bloğu başlık satırı (modelin ilk eşleşmesi)


def _x(ad, g: Girdiler, pcu, derin=0):
    k = g.kalem.get(ad)
    if k is None or derin > 20:
        return 0.0
    if k[0] == "tesis":
        return pcu.get(k[1], 0.0)
    if k[0] == "oran_tesis":
        return k[2] * pcu.get(k[1], 0.0)
    if k[0] == "oran_uretim":
        return k[2] * _x(k[1], g, pcu, derin + 1)
    if k[0] == "oran_stok":
        u = stok_fiyati(k[1], g, pcu, derin + 1)
        return k[2] * (u or 0.0)
    return k[1]


def stok_fiyati(ad, g: Girdiler, pcu, derin=0):
    if ad not in g.stok:
        return None
    bq, bv, pq, aq, ap = g.stok[ad]
    payda = bq + pq + aq
    return (bv + _x(ad, g, pcu, derin) * pq + ap * aq) / payda if payda else 0.0


def fiyat_kontrollu(ad, miktar, g: Girdiler, pcu, kayit: list | None) -> float:
    """Stok fiyatı; fiyat yoksa ve miktar varsa ad `kayit`a eklenir (sessiz 0 değil). Sınıflama (Blocker/Warning)
    yalnız `elle_pl`'de yapılır; burada yalnız liste tutulur (gece, Moderatör Tur 40 öneri 1)."""
    u = stok_fiyati(ad, g, pcu)
    if u is None:
        if miktar and kayit is not None and ad not in kayit:
            kayit.append(ad)
        return 0.0
    return u


def coz(g: Girdiler, tol: float = 1e-10, max_tur: int = 500):
    """Döner: (tesis birim maliyetleri, M-CP kalemleri x, tur, blocker ya da None)."""
    pcu = {a: 0.0 for a in g.tesisler}
    for tur in range(1, max_tur + 1):
        yeni = {}
        for a, t in g.tesisler.items():
            top = t.sabit
            for s in t.satirlar:
                if s.kaynak == "stok":
                    u = stok_fiyati(s.kalem, g, pcu)
                    top += s.tuketim * (u if u is not None else s.fiyat)
                else:
                    top += s.tutar
            top -= sum(q * (_x(y, g, pcu) if y in g.kalem else p) for y, q, p in t.yan)
            yeni[a] = top / t.uretim if t.uretim else 0.0
        fark = max((abs(yeni[a] - pcu[a]) for a in pcu), default=0.0)
        pcu = yeni
        if fark < tol:
            return pcu, {ad: _x(ad, g, pcu) for ad in g.kalem}, tur, None
    return pcu, {ad: _x(ad, g, pcu) for ad in g.kalem}, max_tur, "döngü kapanmadı (#84)"


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


def okuyucu_girdileri(h, S: dict, K: str) -> Girdiler:
    """Gerçek modelden (M- OC, M-CP, M-Op Inputs, M-Inv) blok 4 girdileri; adres ezberlenmez, etiket ve formül biçimiyle."""
    from .tesis_oku import oku
    CP, OP, I, OC = S["M-CP"], S["M-Op Inputs"], S["M-Inv"], S["M- OC"]
    lab = lambda D, r: " ".join(str(D.get(f"D{r}", (None, ""))[1] or "").split())
    bulgu = []
    tesisler = {t.ad: t for t in oku(h, OC, K, alim=S.get("M-Purchases"), sayfalar=S)}
    pcu_row = {}
    for tr in sorted(int(k[1:]) for k, (f, v) in OC.items() if re.fullmatch(r"D\d+", k) and v == "Total Production Cost"):
        m = re.search(rf"{K}(\d+)\s*/\s*{K}(\d+)", OC.get(f"{K}{tr + 2}", (None,))[0] or "")
        if m:
            pcu_row[tr + 2] = re.sub(r" Production$", "", lab(OC, int(m.group(2))))
    # modelin araması (M-Inv özet listesi, MATCH ilk eşleşme): ad → stok bloğu
    blok = {}
    for k, (f, v) in I.items():
        m = re.fullmatch(rf"{K}(\d+)", k)
        if not m or not isinstance(f, str):
            continue
        l = lab(I, int(m.group(1)))
        mm = re.fullmatch(rf"={K}(\d+)", f)
        if l.endswith(" Consumption & Sales Cost per Unit") and mm:
            ad = l[: -len(" Consumption & Sales Cost per Unit")]
            r = int(m.group(1))
            if ad not in blok or r < blok[ad][0]:
                blok[ad] = (r, int(mm.group(1)) - OFS["uc"])
    blok = {a: hd for a, (_, hd) in blok.items()}
    # aynı adı taşıyan birden çok stok bloğu (ör. hammadde ve yan ürün): model ilk eşleşmeyi kullanır
    adlar_ = {}
    for k_, (f_, v_) in I.items():
        m_ = re.fullmatch(rf"{K}(\d+)", k_)
        if (m_ and isinstance(f_, str) and f_.startswith(f"=IF({K}$5 = ForecastStartPeriod")
                and lab(I, int(m_.group(1))).endswith(" BoP")):       # miktar açılışı (değer açılışı aynı formülle başlar)
            hd_ = int(m_.group(1)) - OFS["bop"]
            adlar_.setdefault(lab(I, hd_ + OFS["open"]), []).append(hd_)
    cift_ad = {a: v for a, v in adlar_.items() if len(v) > 1}
    uc_prod_row = {hd + OFS["uc_prod"]: a for a, hd in blok.items()}
    kalem = {}
    for k, (f, v) in CP.items():
        m = re.fullmatch(rf"{K}(\d+)", k)
        if not m or not isinstance(f, str) or "!" not in f:
            continue
        r, ad = int(m.group(1)), lab(CP, int(m.group(1)))
        if not ad:
            continue
        mo = re.match(rf"='M- OC'!{K}(\d+)$", f)
        if mo and int(mo.group(1)) in pcu_row:
            kalem[ad] = ("tesis", pcu_row[int(mo.group(1))])
            continue
        mp = re.match(rf"='M-Op Inputs'!{K}(\d+)$", f)
        if not mp:
            continue
        gr = int(mp.group(1))
        g = OP.get(f"{K}{gr}", (None,))[0] or ""
        G = _num(OP.get(f"G{gr}", (None, 0))[1])
        a1 = re.match(rf"='M- OC'!{K}\$?(\d+)\*\$?G\$?\d+$", g)
        a2 = re.match(rf"='M-Inv'!{K}\$?(\d+)\*\$?G\$?\d+$", g)
        if a1 and int(a1.group(1)) in pcu_row:
            kalem[ad] = ("oran_tesis", pcu_row[int(a1.group(1))], G)
        elif a2 and int(a2.group(1)) in uc_prod_row:
            kalem[ad] = ("oran_uretim", uc_prod_row[int(a2.group(1))], G)
        elif a2:
            il = lab(I, int(a2.group(1)))
            kalem[ad] = ("oran_stok", re.sub(r" Consumption & Sales Cost per Unit$", "", il), G)
        else:
            taninan = bool(re.fullmatch(rf"=\(*'M-Purchases'!{K}\d+\*\$?G\$?\d+(\*1000)?(\)\+{K}\d+\)/2)?|='\[\d+\][^!]+'!{K}\d+|=\$G\$\d+\*'M-Purchases'!{K}\d+|={K}\d+\+\$G\$\d+", g))
            kalem[ad] = ("sabit", _num(h.cell("M-Op Inputs", f"{K}{gr}")), "tanınan" if taninan else "tanınmayan")
    sv = lambda hd, k: _num(h.cell("M-Inv", f"{K}{hd + OFS[k]}"))
    # alım miktarı ve fiyatının kaynağı: stok bloğunun INDEX(M-Purchases …) satırı → M-Purchases satırının türü
    from .alim import siniflandir
    PU = S.get("M-Purchases", {})
    alim_turu = {}
    for a, hd in blok.items():
        for k_ in ("purch", "uc_purch"):
            f_ = I.get(f"{K}{hd + OFS[k_]}", (None,))[0] or ""
            mm = re.search(r"INDEX\('M-Purchases'!\$?[A-Z]+\$?(\d+):\$?[A-Z]+\$?(\d+),MATCH\(\$E(\d+),'M-Purchases'!\$E\$(\d+)", f_)
            tur_ = "yok"
            if mm:
                kod = I.get(f"E{mm.group(3)}", (None, None))[1]
                r0, r1 = int(mm.group(4)), int(mm.group(2))
                pr = next((r for r in range(r0, r1 + 1) if PU.get(f"E{r}", (None, None))[1] == kod), None)
                if pr is not None:
                    tur_ = siniflandir(*PU.get(f"{K}{pr}", (None, None)))
            alim_turu[(a, k_)] = tur_
    stok = {a: (sv(hd, "bop"), sv(hd, "v_bop"), sv(hd, "prod"), sv(hd, "purch"), sv(hd, "uc_purch")) for a, hd in blok.items()}
    # modelde devre dışı bırakılmış döngü fiyatı (×0 + başka fiyat): bildirilir, düzeltilmez
    for k, (f, v) in OC.items():
        if re.fullmatch(rf"{K}\d+", k) and isinstance(f, str) and re.search(r"\*0\s*\+", f):
            bulgu.append(f"Warning: M- OC!{k}: döngü fiyatı ×0 ile devre dışı, yerine başka fiyat ({lab(OC, int(k[len(K):]))}).")
    sayac = {
        "sabit_taninan": sum(1 for k in kalem.values() if k[0] == "sabit" and k[2] == "tanınan"),
        "sabit_taninmayan_formul": sum(1 for k in kalem.values() if k[0] == "sabit" and k[2] == "tanınmayan"),
        "stok_paydasi_sifir": sum(1 for v in stok.values() if not (v[0] + v[2] + v[3])),
        "m_cp_disi_yan_urun": sum(1 for t in tesisler.values() for y, q, p in t.yan if y and y not in kalem and q),
        # elle denklemlerin girdisi olup hâlâ model hücresinden okunanlar (iskele; "modelsiz" ancak bunlar sıfırken)
        "tuketim_miktari_girdiden": sum(1 for t in tesisler.values() for s_ in t.satirlar if s_.tuketim and s_.miktar_kaynagi == "girdi"),
        "model_hucresi_tuketim_miktari": sum(1 for t in tesisler.values() for s_ in t.satirlar
                                             if s_.tuketim and s_.miktar_kaynagi != "girdi"),
        "model_hucresi_sabit_fiyatli_tutar": sum(1 for t in tesisler.values() for s_ in t.satirlar if s_.kaynak != "stok" and s_.tutar),
        "model_hucresi_sabit_gider": sum(1 for t in tesisler.values() if t.sabit),
        "yan_urun_miktari_girdiden": sum(1 for t in tesisler.values() for (y, q, p), k in zip(t.yan, t.yan_kaynak) if q and k == "girdi"),
        "model_hucresi_yan_urun_miktari": sum(1 for t in tesisler.values() for (y, q, p), k in zip(t.yan, t.yan_kaynak) if q and k != "girdi"),
        "uretim_girdiden": sum(1 for t in tesisler.values() if t.uretim and t.uretim_kaynagi == "girdi"),
        "model_hucresi_uretim": sum(1 for t in tesisler.values() if t.uretim and t.uretim_kaynagi != "girdi"),
        "model_hucresi_m_cp_sabit_fiyat": sum(1 for k in kalem.values() if k[0] == "sabit"),
        "alim_girdiden": sum(1 for t in alim_turu.values() if t == "dis"),
        "alim_elle_kuralla": sum(1 for t in alim_turu.values() if t in ("ihtiyac", "tuketim")),
        "alim_model_hucresi": sum(1 for t in alim_turu.values() if t in ("sabit", "devir")),
        "alim_bos_ya_da_diger": sum(1 for t in alim_turu.values() if t not in ("dis", "ihtiyac", "tuketim", "sabit", "devir")),
        "stok_blogu_olmayan_tuketim": sum(1 for t in tesisler.values() for s_ in t.satirlar
                                          if s_.kaynak == "stok" and s_.kalem not in stok and s_.tuketim),
    }
    sayac["ayni_adli_stok_blogu"] = len(cift_ad)
    return Girdiler(tesisler, kalem, stok, bulgu, sayac, blok)


def coz_zincir(h, S: dict, kolonlar: list[str]):
    """Ayları sırayla çözer: ilk ayın açılışı modelden (stok girdisi), sonraki ayların açılışı önceki ayın
    elle kapanışı (stok.hesapla; utility kırpması modelin bloğundaki biçimden). Döner: [(kolon, pcu, x, Girdiler)]."""
    from .stok import hesapla
    I = S["M-Inv"]
    out = []
    devir = None
    for i, K in enumerate(kolonlar):
        g = okuyucu_girdileri(h, S, K)
        if devir is not None:
            g.stok = {a: (devir[a][0], devir[a][1], *v[2:]) if a in devir else v for a, v in g.stok.items()}
        pcu, x, tur, bl = coz(g)
        out.append((K, pcu, x, g, bl))
        if bl:
            break
        # kapanış: blok başına tüketim ve satış miktarı modelin hücresinden (girdi türevi), birim maliyet elle
        devir = {}
        bloklar = dict(g.blok)          # okuyucunun seçtiği blok (ilk eşleşme) – iki yol aynı bloğu kullanır
        for ad, hd in bloklar.items():
            bq, bv, pq, aq, ap = g.stok[ad]
            cons = _num(h.cell("M-Inv", f"{K}{hd + OFS['cons']}"))
            sales = _num(h.cell("M-Inv", f"{K}{hd + OFS['sales']}"))
            util = str(I.get(f"{K}{hd + OFS['eop']}", (None,))[0] or "").startswith("=IF(")
            ay = {"prod": pq, "purch": aq, "cons": cons, "sales": sales, "uc_prod": _x(ad, g, pcu), "uc_purch": ap}
            r = hesapla((bq, bv), [ay], utility=util)[0]
            devir[ad] = (r.eop_qty, r.eop_value)
    return out

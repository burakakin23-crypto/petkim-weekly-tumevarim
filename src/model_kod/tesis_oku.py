"""Tesis okuyucusu: M- OC tesis bloklarından `tesis.Tesis` tanımları (gece tartışması, Tur 16 işi 1).

Modelin formül düzeni okunur (etiketle ve formül biçimiyle; adres ezberlenmez):
- tesis = "Total Production Cost" satırı; birim maliyet satırı = IFERROR(toplam / üretim) → üretim satırı;
- özet satırları (toplamın SUM'ı) bölüm toplamlarına gider; bölüm toplamı = SUM(maliyet satırları);
- maliyet satırı = birim fiyat satırı × tüketim satırı; tüketim = katsayı × üretim;
- birim fiyat satırının formülü kaynağını söyler: yardımcı kimyasal → ambalaj → stok (M-Inv) zinciri;
- yan ürün satırı = fiyat × miktar; fiyat M-Op Inputs'ta M-CP yapıştırma alanından (döngü);
- "Fixed Costs" bölümü doğrudan tutardır (sabit, duruş etkisi modelin içinde).
Değerler hesapçıdan (`Hesapci`) okunur; okuyucu karar vermez, okuyamadığı satırı `okunamayan`da bildirir.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .hesapci import XErr

_REF = re.compile(r"\$?([A-Z]{1,3})\$?(\d+)")


def _sayi(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0


@dataclass
class Satir:
    kalem: str
    bolum: str
    tuketim: float
    katsayi: float
    fiyat: float
    kaynak: str          # kimyasal / ambalaj / stok / yok
    tutar: float
    miktar_kaynagi: str = ""   # tüketim çarpanlarının kaynağı: girdi / model_hucresi (bkz. zincir_kaynagi)


def girdi_kitaplari_bul(S: dict, sayfalar=("M-Op Inputs", "M-Purchases", "M-Traded G.Inputs")) -> tuple[str, ...]:
    """Girdi kitabı(ları): girdi sayfalarındaki tek hücrelik dış bağlantıların en çok gittiği kitap (içerikten;
    numara ezberlenmez). Bağlantı yoksa boş."""
    from collections import Counter
    c = Counter()
    for sh in sayfalar:
        for _k, (f, _v) in S.get(sh, {}).items():
            m = re.fullmatch(r"='?\[(\d+)\][^!]+'?!\$?[A-Z]+\$?\d+", f) if isinstance(f, str) else None
            if m:
                c[m.group(1)] += 1
    return (c.most_common(1)[0][0],) if c else ()


def zincir_kaynagi(S: dict, sheet: str, ref: str, girdi_kitaplari=None, derinlik: int = 12) -> str:
    """Tek başvuruluk zinciri izler (='Sayfa'!Hücre → …): girdi kitabına ulaşırsa 'girdi'; başka dış kitaba
    ulaşırsa 'dis_kitap'; formülsüz değerde biterse 'model_hucresi' (boş hücre dahil: modelde elle bırakılmış);
    başka formülde ya da derinlik dolunca 'model_formulu'. girdi_kitaplari verilmezse içerikten bulunur."""
    if girdi_kitaplari is None:
        girdi_kitaplari = girdi_kitaplari_bul(S)
    for _ in range(derinlik):
        f = S.get(sheet, {}).get(ref, (None, None))[0]
        if not isinstance(f, str):
            return "model_hucresi"
        m = re.fullmatch(r"='?\[(\d+)\][^!]+'?!\$?[A-Z]+\$?\d+", f)
        if m:
            return "girdi" if m.group(1) in girdi_kitaplari else "dis_kitap"
        m = re.fullmatch(r"=(?:'((?:[^']|'')+)'!|([A-Za-z][\w\- ]*)!)?\$?([A-Z]+)\$?(\d+)", f)
        if not m:
            return "model_formulu"
        sheet = (m.group(1) or m.group(2) or sheet).replace("''", "'")
        ref = m.group(3) + m.group(4)
    return "model_formulu"


def ifade_kaynagi(S: dict, sheet: str, ref: str, derinlik: int = 6) -> str:
    """Tek başvuru ya da iki başvurunun çarpımı olan formülleri izler; bütün yapraklar girdiyse 'girdi'."""
    f = S.get(sheet, {}).get(ref, (None, None))[0]
    if derinlik and isinstance(f, str):
        m = re.fullmatch(r"=\s*\$?([A-Z]+)\$?(\d+)\s*\*\s*\$?([A-Z]+)\$?(\d+)\s*", f)
        if m:
            ks = {ifade_kaynagi(S, sheet, m.group(1) + m.group(2), derinlik - 1),
                  ifade_kaynagi(S, sheet, m.group(3) + m.group(4), derinlik - 1)}
            return "girdi" if ks == {"girdi"} else "model_hucresi" if "model_hucresi" in ks else "model_formulu"
        m = re.fullmatch(r"=\s*\$?([A-Z]+)\$?(\d+)\s*", f)
        if m:
            return ifade_kaynagi(S, sheet, m.group(1) + m.group(2), derinlik - 1)
    return zincir_kaynagi(S, sheet, ref)


@dataclass
class TesisOku:
    ad: str              # ana ürün
    uretim: float
    toplam: float        # modelin toplam üretim maliyeti
    satirlar: list[Satir] = field(default_factory=list)
    sabit: float = 0.0
    yan: list[tuple[str, float, float]] = field(default_factory=list)   # (yan ürün, miktar, fiyat)
    yan_kaynak: list[str] = field(default_factory=list)                 # yan ürün miktarının kaynağı
    uretim_kaynagi: str = ""
    okunamayan: list[str] = field(default_factory=list)

    def yeniden_toplam(self) -> float:
        return sum(s.tutar for s in self.satirlar) + self.sabit - sum(q * p for _, q, p in self.yan)


def _etiket(cells, r):
    v = cells.get(f"D{r}", (None, None))[1]
    return " ".join(v.split()) if isinstance(v, str) else ""


def _kaynak(f: str) -> str:
    if "'M-Purchases'!" in f and "'M-Inv'!" in f:
        return "zincir"               # kimyasal → ambalaj → stok sırasıyla arayan formül (adres ezberlenmez)
    if "'M-Inv'!" in f:
        return "stok"
    return "diger"


def _ad_listesi(cells, r1, r2):
    return {" ".join(v.split()) for k, (_, v) in cells.items()
            if re.fullmatch(r"D\d+", k) and r1 <= int(k[1:]) <= r2 and isinstance(v, str) and v.strip()}


def oku(h, cells: dict, kolon: str, sheet: str = "M- OC", alim: dict | None = None,
        sayfalar: dict | None = None) -> list[TesisOku]:
    """alim: M-Purchases hücreleri; verilirse zincirli fiyatın hangi kaynaktan geldiği ada göre çözülür
    (formülün kendi aralıkları: kimyasal ve ambalaj ad listeleri)."""
    val = lambda r: h.cell(sheet, f"{kolon}{r}")
    form = lambda r: cells.get(f"{kolon}{r}", (None, None))[0] or ""
    out = []
    toplamlar = sorted(int(k[1:]) for k, (_, v) in cells.items() if re.fullmatch(r"D\d+", k) and v == "Total Production Cost")
    for t in toplamlar:
        fb = form(t + 2)
        m = re.search(rf"{kolon}(\d+)\s*/\s*{kolon}(\d+)", fb)
        if not m:
            continue
        p_row = int(m.group(2))
        ad = re.sub(r" Production$", "", _etiket(cells, p_row))
        ts = TesisOku(ad, _sayi(val(p_row)), _sayi(val(t)))
        if sayfalar is not None:
            ts.uretim_kaynagi = ifade_kaynagi(sayfalar, sheet, f"{kolon}{p_row}")
        ozet = [int(x) for x in re.findall(rf"{kolon}(\d+)", form(t))]
        for r in range(ozet[0], ozet[-1] + 1) if ozet else []:
            lab = _etiket(cells, r)
            fr = form(r)
            hedef = re.findall(rf"{kolon}(\d+)", fr)
            if not hedef:
                continue
            bt = int(hedef[0])
            if lab == "Fixed Costs":
                ts.sabit = _sayi(val(bt))
                continue
            satirlar = [int(x) for x in re.findall(rf"{kolon}(\d+)", form(bt))]
            if len(satirlar) == 2 and ":" in form(bt):
                satirlar = list(range(satirlar[0], satirlar[1] + 1))
            for cr in satirlar:
                fc = form(cr)
                ab = re.fullmatch(rf"=\s*{kolon}(\d+)\s*\*\s*{kolon}(\d+)\s*", fc)
                if not ab:
                    if fc:
                        ts.okunamayan.append(f"{sheet}!{kolon}{cr}")
                    continue
                a, b = int(ab.group(1)), int(ab.group(2))
                if lab == "By Product Cost":
                    yan = _etiket(cells, cr) or _etiket(cells, b)
                    ts.yan.append((yan, _sayi(val(b)), _sayi(val(a))))
                    if sayfalar is not None:
                        ts.yan_kaynak.append(ifade_kaynagi(sayfalar, sheet, f"{kolon}{b}"))
                    continue
                fiyat_r, tuk_r = (a, b) if "Cost per Unit" in _etiket(cells, a) else (b, a)
                kalem = re.sub(r" Consumption$", "", _etiket(cells, tuk_r))
                tuk = _sayi(val(tuk_r))
                fiyat = val(fiyat_r)
                kaynak = _kaynak(form(fiyat_r))
                if kaynak == "zincir" and alim is not None:
                    fa = form(fiyat_r)
                    ar = [tuple(map(int, x)) for x in re.findall(r"'M-Purchases'!\$D\$(\d+):\$D\$(\d+)", fa)]
                    if len(ar) >= 2:
                        kim, amb = _ad_listesi(alim, *ar[0]), _ad_listesi(alim, *ar[1])
                        kaynak = "kimyasal" if kalem in kim else "ambalaj" if kalem in amb else "stok"
                mk = ""
                if sayfalar is not None:
                    tf = form(tuk_r)
                    op = re.fullmatch(rf"=\s*{kolon}\$?(\d+)\s*\*\s*{kolon}\$?(\d+)\s*", tf)
                    if op:
                        ks = {zincir_kaynagi(sayfalar, sheet, f"{kolon}{x}") for x in op.groups()}
                        mk = "girdi" if ks == {"girdi"} else "model_hucresi" if "model_hucresi" in ks else "model_formulu"
                ts.satirlar.append(Satir(kalem, lab, tuk, tuk / ts.uretim if ts.uretim else 0.0,
                                         _sayi(fiyat) if not isinstance(fiyat, XErr) else 0.0, kaynak,
                                         _sayi(val(cr)), mk))
        out.append(ts)
    return out

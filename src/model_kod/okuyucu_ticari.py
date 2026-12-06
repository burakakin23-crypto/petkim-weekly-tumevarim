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


def etiketli_oku(cells: dict, kolonlar: list[str], dosya: str, sayfa: str, etiket_kolonu: str = "D"):
    """ticari.read_inputs ile aynı değerler + her değerin kaynağı: {(ürün, kolon, alan): (dosya, sayfa, hücre, etiket)}."""
    degerler = ticari.read_inputs(cells, kolonlar, etiket_kolonu)
    satir = {}
    for ref, (_f, v) in cells.items():
        m = re.fullmatch(rf"{etiket_kolonu}(\d+)", ref)
        if m and isinstance(v, str):
            satir[ticari.norm(v)] = int(m.group(1))
    kaynak = {}
    for urun in degerler:
        for k in kolonlar:
            for alan, son in ticari.SUFFIX.items():
                r = satir.get(urun + son)
                if r is not None:
                    kaynak[(urun, k, alan)] = (dosya, sayfa, f"{k}{r}", urun + son)
    return degerler, kaynak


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


def dilim(ma: dict, model_alt: str | Path, onceki: list[str], kolon: str) -> dict:
    """Ticari blok dikey dilimi. ma: py_motor sonucu (hesapçı, sayfalar); onceki: forecast başlangıcından koşu ayına kolonlar."""
    from ..readers import result_file
    h, S = ma["hesapci"], ma["sayfalar"]
    sh = "M-Traded G.Inputs"
    alt = result_file.read(str(model_alt), [sh]).sheets.get(sh, {})
    girdi, kaynak = etiketli_oku(alt, onceki, Path(model_alt).name, sh)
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
    sayac = Counter(girdi=len(kaynak), model_hucresi=2 * sum(1 for u in kendi if u in acilis))
    return {"mutabakat": mt, "urun": len(kendi), "sonuc_ayni": ayni, "kaynak_sayaci": dict(sayac),
            "acilis_eksik_urun": sorted(u for u in kendi if u not in acilis)}

"""Blok 3 adayı – üretim maliyeti döngüsünün doğrusal çözümü (gece tartışması, H3).

Veri'nin Tur 2'de tarif ettiği yapı (ekip teyidi yok, kural değil):
  birim üretim maliyeti_i = (doğrudan maliyet_i + Σ_j iç tüketim_ij × fiyat_j) / üretim_i
  fiyat_j (iç ürün)       = (açılış değeri_j + birim üretim maliyeti_j × üretim_j + alım değeri_j)
                            / (açılış_j + üretim_j + alım_j)            (stok bloğu, M-Inv)
Miktarlar sabitken bu, birim maliyetlerde x = A·x + b doğrusal sistemidir; makronun
kopyala-yapıştırı (Jacobi yinelemesi) bunu tur tur çözer. Burada tek seferde çözülür.

Dallar: üretimi 0 olan ürünün birim maliyeti 0 (modeldeki IFERROR / payda 0 dalı);
stok paydası 0 olan iç ürünün fiyatı 0. Tekil sistem Blocker'dır, tahmin yapılmaz.
Doğrusallık: sentetik testlerde ve Veri'nin oturumunda (LibreOffice `lin` deneyi, Tur 10) kanıtlı; repoda gerçek
modelden A'yı türeten kod henüz yok (gece_tartismasi.md, Tur 16).

`x_bag` (Tur 16): birim maliyete doğrudan bağlı terimler, (i, k) → c: maliyet_i += c × x_k. Modelde buharın XHS
birim maliyetinden oranla, proses gazının etilen birim maliyetinden oranla fiyatlanması ve yan ürün kredisinin
yapıştırma alanından okunması bu biçimdedir (docs/model_maliyet_yapisi.md §2, §5; teyitsiz). Kredi eksi c ile girer.

Makronun yinelemesi A'nın spektral yarıçapı < 1 değilse kapanmaz; Motor A makroyu aynaladığı için bu durumda
tek seferlik çözüm verilmez, Blocker döner (#84: döngü kapanmazsa Blocker).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Sonuc:
    birim_maliyet: dict[str, float]
    fiyat: dict[str, float]
    blocker: list[str] = field(default_factory=list)


def _katsayilar(urunler, dogrudan, ic_tuketim, uretim, stok_giris, x_bag=None):
    """x = A·x + b sisteminin A ve b'si. stok_giris: ürün → (açılış q, açılış v, alım q, alım v)."""
    n = len(urunler)
    idx = {u: k for k, u in enumerate(urunler)}
    A, b = np.zeros((n, n)), np.zeros(n)
    for (i, j), q in ic_tuketim.items():
        if i not in idx or j not in idx:
            raise KeyError(f"iç tüketim bilinmeyen ürüne bağlı: {i} ← {j}")
    for (i, k), c in (x_bag or {}).items():
        if i not in idx or k not in idx:
            raise KeyError(f"bağlı terim bilinmeyen ürüne bağlı: {i} ← {k}")
        pi = uretim.get(i, 0.0)
        if pi:
            A[idx[i], idx[k]] += c / pi
    for i in urunler:
        pi = uretim.get(i, 0.0)
        if not pi:
            continue  # üretim 0 → birim maliyet 0
        b[idx[i]] += dogrudan.get(i, 0.0) / pi
        for (ii, j), q in ic_tuketim.items():
            if ii != i or not q:
                continue
            bq, bv, aq, av = stok_giris.get(j, (0.0, 0.0, 0.0, 0.0))
            pay = bq + uretim.get(j, 0.0) + aq
            if not pay:
                continue  # fiyat 0
            # fiyat_j = (bv + av)/pay + x_j × üretim_j/pay
            b[idx[i]] += q * (bv + av) / pay / pi
            A[idx[i], idx[j]] += q * uretim.get(j, 0.0) / pay / pi
    return A, b


def fiyatlar(x: dict[str, float], uretim, stok_giris) -> dict[str, float]:
    out = {}
    for j, (bq, bv, aq, av) in stok_giris.items():
        pay = bq + uretim.get(j, 0.0) + aq
        out[j] = (bv + x.get(j, 0.0) * uretim.get(j, 0.0) + av) / pay if pay else 0.0
    return out


def coz(urunler: list[str], dogrudan: dict[str, float], ic_tuketim: dict[tuple[str, str], float],
        uretim: dict[str, float], stok_giris: dict[str, tuple[float, float, float, float]],
        x_bag: dict[tuple[str, str], float] | None = None) -> Sonuc:
    """Bir ayın birim üretim maliyetlerini tek seferde çözer."""
    A, b = _katsayilar(urunler, dogrudan, ic_tuketim, uretim, stok_giris, x_bag)
    M = np.eye(len(urunler)) - A
    if len(urunler) and abs(np.linalg.det(M)) < 1e-12:
        return Sonuc({}, {}, ["Blocker: üretim maliyeti sistemi tekil (birim maliyetler tek değil)"])
    if len(urunler) and max(abs(np.linalg.eigvals(A))) >= 1.0:
        return Sonuc({}, {}, ["Blocker: makro yinelemesi kapanmaz (spektral yarıçap ≥ 1)"])
    x = np.linalg.solve(M, b) if len(urunler) else np.zeros(0)
    xd = {u: float(x[k]) for k, u in enumerate(urunler)}
    return Sonuc(xd, fiyatlar(xd, uretim, stok_giris))


def jacobi(urunler, dogrudan, ic_tuketim, uretim, stok_giris, baslangic=None, tur=1000, tol=1e-12, x_bag=None):
    """Makronun yöntemi (kopya alanını yapıştırma alanına yazıp yeniden hesaplama) – karşılaştırma için."""
    A, b = _katsayilar(urunler, dogrudan, ic_tuketim, uretim, stok_giris, x_bag)
    x = np.array([(baslangic or {}).get(u, 0.0) for u in urunler], dtype=float)
    for k in range(1, tur + 1):
        y = A @ x + b
        if np.max(np.abs(y - x), initial=0.0) < tol:
            return {u: float(y[i]) for i, u in enumerate(urunler)}, k
        x = y
    return {u: float(x[i]) for i, u in enumerate(urunler)}, tur

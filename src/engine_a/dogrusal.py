"""Döngünün doğrusal katsayıları (gece tartışması, H3): kopya = A · yapıştırma + b, Python hesapçısından.

Yapıştırma alanı serbest bırakılır; b = T(0), A'nın k. sütunu = T(e_k) − b. Doğrusallık ayrıca sınanır
(iki yönlü bozmanın ortası merkezle aynı mı). Çözüm (I − A) x = b; spektral yarıçap ≥ 1 ise makro kapanmaz → Blocker.
Kullanım: teşhis ve yapı öğrenme; Motor A'nın koşu yolu makro yinelemesidir (py_motor.yakinsat).
"""
from __future__ import annotations

import numpy as np

from ..model_kod.hesapci import XErr
from . import py_motor


def _T(sayfalar, dizi, adlar, cs, cc, ps, pc, sabit, dis):
    def f(vec):
        h = py_motor.hesapci_kur(sayfalar, dizi, adlar, {**sabit, **{(ps, x): float(v) for x, v in zip(pc, vec)}}, dis)
        out = []
        for c in cc:
            v = h.cell(cs, c)
            out.append(float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0)
        return np.array(out)
    return f


def katsayilar(sayfalar, dizi, adlar, kopya_adi, yapistirma_adi, kolonlar=None, sabit=None, dis=None):
    """Döner: (A, b, yapıştırma hücreleri, kopya hücreleri, doğrusallık sapması)."""
    cs, cc = py_motor._alan(adlar[kopya_adi])
    ps, pc = py_motor._alan(adlar[yapistirma_adi])
    if kolonlar:
        sec = [i for i, x in enumerate(pc) if x.rstrip("0123456789") in kolonlar]
        cc, pc = [cc[i] for i in sec], [pc[i] for i in sec]
    T = _T(sayfalar, dizi, adlar, cs, cc, ps, pc, sabit or {}, dis)
    n = len(pc)
    b = T(np.zeros(n))
    A = np.zeros((n, n))
    for k in range(n):
        e = np.zeros(n)
        e[k] = 1.0
        A[:, k] = T(e) - b
    x0 = np.array([float(sayfalar.get(ps, {}).get(x, (None, 0.0))[1] or 0.0) for x in pc])
    ust, alt, orta = T(1.2 * x0 + 1.0), T(0.8 * x0 - 1.0), T(x0)
    sapma = float(np.max(np.abs((ust + alt) / 2 - orta) / np.maximum(1.0, np.abs(orta)))) if n else 0.0
    return A, b, pc, cc, sapma


def coz(A, b):
    """(I − A) x = b. Döner: (x, blocker metni ya da None)."""
    if A.size and max(abs(np.linalg.eigvals(A))) >= 1:
        return None, "spektral yarıçap ≥ 1: makro yinelemesi kapanmaz (#84)"
    return np.linalg.solve(np.eye(len(b)) - A, b), None

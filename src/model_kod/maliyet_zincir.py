"""Blok 4 adayı – üretim maliyeti döngüsünün aylar boyunca zinciri (gece tartışması, Tur 13).

`maliyet_cozucu.coz` bir ayı çözer; bu modül ayları sırayla bağlar:
  ay k'nın açılışı (miktar, değer) = ay k−1'in kapanışı (`stok.hesapla`, aynı birim maliyet kuralı).
Böylece "açılış stoğu yetişmediyse önceki aydan başlat" kuralının (CLAUDE.md "Stok") hesap tarafı
tek çağrıdır. Ekip teyidi yok; yapı Veri'nin Tur 2 tarifinden, kural değil.

İç tüketim miktarı (ürün j'nin başka ürünlerin üretiminde tüketilen kısmı) stok bloğunda
tüketime eklenir; böylece üretim maliyetine giren iç ürün değeri ile stoktan çıkan değer aynıdır
(değer korunumu; testte sınanır).

Bilinçli olarak YAPILMAYANLAR (açık konular, gece_tartismasi.md):
- utility kırpması (stok.hesapla utility=True) doğrusal değildir; zincirde yalnız
  `utility` listesindeki ürünlere, ay çözüldükten SONRA kapanışta uygulanır – ayın içindeki
  fiyat kırpmasız açılışla hesaplanır. Modelin aynı sırayı izleyip izlemediği hipotez.
- eksi payda, IFERROR'un hata dalı, ortak üretim dağıtımı yok.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.model_kod import maliyet_cozucu, stok


@dataclass
class AyGirdi:
    dogrudan: dict[str, float]                     # ürün → doğrudan maliyet (iç ürün dışı)
    ic_tuketim: dict[tuple[str, str], float]       # (üreten i, tüketilen j) → miktar
    uretim: dict[str, float]
    alim: dict[str, tuple[float, float]] = field(default_factory=dict)   # ürün → (miktar, değer)
    dis_tuketim: dict[str, float] = field(default_factory=dict)          # iç tüketim dışı tüketim
    satis: dict[str, float] = field(default_factory=dict)
    x_bag: dict[tuple[str, str], float] = field(default_factory=dict)   # (i, k) → c: maliyet_i += c × x_k


@dataclass
class AySonuc:
    birim_maliyet: dict[str, float]
    fiyat: dict[str, float]
    stok: dict[str, stok.Ay]
    blocker: list[str] = field(default_factory=list)


def ic_tuketim_miktari(ic_tuketim: dict[tuple[str, str], float]) -> dict[str, float]:
    out: dict[str, float] = {}
    for (_, j), q in ic_tuketim.items():
        out[j] = out.get(j, 0.0) + q
    return out


def coz_zincir(urunler: list[str], acilis: dict[str, tuple[float, float]], aylar: list[AyGirdi],
               utility: frozenset[str] | set[str] = frozenset()) -> list[AySonuc]:
    """Ayları sırayla çözer; bir ayda Blocker çıkarsa sonraki aylar hesaplanmaz."""
    q_v = {u: acilis.get(u, (0.0, 0.0)) for u in urunler}
    out: list[AySonuc] = []
    for k, a in enumerate(aylar):
        stok_giris = {u: (q_v[u][0], q_v[u][1], a.alim.get(u, (0.0, 0.0))[0], a.alim.get(u, (0.0, 0.0))[1])
                      for u in urunler}
        s = maliyet_cozucu.coz(urunler, a.dogrudan, a.ic_tuketim, a.uretim, stok_giris, a.x_bag)
        if s.blocker:
            out.append(AySonuc({}, {}, {}, [f"ay {k + 1}: {b}" for b in s.blocker]))
            break
        ic_q = ic_tuketim_miktari(a.ic_tuketim)
        bloklar: dict[str, stok.Ay] = {}
        for u in urunler:
            aq, av = a.alim.get(u, (0.0, 0.0))
            ay = {"prod": a.uretim.get(u, 0.0), "purch": aq,
                  "cons": ic_q.get(u, 0.0) + a.dis_tuketim.get(u, 0.0), "sales": a.satis.get(u, 0.0),
                  "uc_prod": s.birim_maliyet.get(u, 0.0), "uc_purch": av / aq if aq else 0.0}
            bloklar[u] = stok.hesapla(q_v[u], [ay], utility=u in utility)[0]
        out.append(AySonuc(s.birim_maliyet, s.fiyat, bloklar))
        q_v = {u: (bloklar[u].eop_qty, bloklar[u].eop_value) for u in urunler}
    return out

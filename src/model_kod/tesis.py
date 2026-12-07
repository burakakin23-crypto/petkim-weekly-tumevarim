"""Blok 4a – tesis bloğu (M- OC düzeni): tesis tanımından üretim maliyeti döngüsünün katsayıları (gece, Tur 16).

Yapı `docs/model_maliyet_yapisi.md` §2'den (Veri'nin modelden okuduğu; ekip teyidi yok, kural değil):
  tüketim_k           = birim tüketim katsayısı_k × ana ürün üretimi
  kalemin birim fiyatı: sırayla yardımcı kimyasal fiyatı → ambalaj fiyatı → iç ürün (stok ağırlıklı ortalaması,
                        döngüye girer) → bulunamazsa 0
  yan ürün kredisi    = yan ürün miktarı (ana üretim × verim) × yan ürünün birim maliyeti (yapıştırma alanı)
  toplam              = Σ tüketim × fiyat + sabit − yan ürün kredisi;  birim = toplam / ana ürün üretimi
Ek olarak "oranlı fiyat": kalemin fiyatı = oran × başka ürünün birim maliyeti (buhar ← XHS, proses gazı ← etilen).

Çıktı `maliyet_zincir.AyGirdi`'nin döngü parçalarıdır: `dogrudan` (döngü dışı maliyet), `ic_tuketim`
(stok fiyatından giren miktarlar), `x_bag` (birim maliyete doğrudan bağlı terimler; kredi eksi). Fiyatı
bulunamayan tüketim 0 fiyatla girer ama sessiz değildir: `bulgular`a Warning yazılır (modelde 0 dalı).

Bilinçli olarak YAPILMAYANLAR: sabit giderin duruş gün oranıyla nasıl çarpıldığı (oran mı, 1 − oran mı) okunmadı;
`sabit` çağıranın hesapladığı tutardır (Veri'ye iş). Ana ürün / yan ürün ayrımı tesis tanımındadır; bunu
modelden çıkaran okuyucu yok.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Tesis:
    ana_urun: str
    katsayi: dict[str, float]                                  # kalem → birim tüketim (ana ürün başına)
    verim: dict[str, float] = field(default_factory=dict)      # yan ürün → verim (ana ürün başına)
    sabit: float = 0.0                                         # dönemin sabit gideri (duruş etkisi dahil)
    oranli: dict[str, tuple[str, float]] = field(default_factory=dict)   # kalem → (ürün, oran)


@dataclass
class FiyatKaynagi:
    kimyasal: dict[str, float] = field(default_factory=dict)
    ambalaj: dict[str, float] = field(default_factory=dict)
    ic_urunler: frozenset[str] | set[str] = frozenset()        # stok bloğu olan, döngüye giren kalemler


@dataclass
class TesisSonuc:
    dogrudan: dict[str, float]
    ic_tuketim: dict[tuple[str, str], float]
    x_bag: dict[tuple[str, str], float]
    uretim: dict[str, float]
    bulgular: list[str] = field(default_factory=list)


def tesis_ay(tesisler: list[Tesis], uretim: dict[str, float], fiyat: FiyatKaynagi) -> TesisSonuc:
    """Bir ayın tesis bloklarından döngü katsayıları. `uretim`: ana ürün → üretim planı."""
    dogrudan: dict[str, float] = {}
    ic: dict[tuple[str, str], float] = {}
    bag: dict[tuple[str, str], float] = {}
    ur: dict[str, float] = {}
    bulgu: list[str] = []
    for t in tesisler:
        p = uretim.get(t.ana_urun, 0.0)
        ur[t.ana_urun] = ur.get(t.ana_urun, 0.0) + p
        d = t.sabit
        for kalem, kat in t.katsayi.items():
            q = kat * p
            if not q:
                continue
            if kalem in t.oranli:
                k, oran = t.oranli[kalem]
                bag[(t.ana_urun, k)] = bag.get((t.ana_urun, k), 0.0) + q * oran
            elif kalem in fiyat.kimyasal:
                d += q * fiyat.kimyasal[kalem]
            elif kalem in fiyat.ambalaj:
                d += q * fiyat.ambalaj[kalem]
            elif kalem in fiyat.ic_urunler:
                ic[(t.ana_urun, kalem)] = ic.get((t.ana_urun, kalem), 0.0) + q
            else:
                bulgu.append(f"Warning: tesis {t.ana_urun}: '{kalem}' için fiyat bulunamadı, 0 alındı")
        for yan, v in t.verim.items():
            q = v * p
            if q:
                bag[(t.ana_urun, yan)] = bag.get((t.ana_urun, yan), 0.0) - q
        dogrudan[t.ana_urun] = dogrudan.get(t.ana_urun, 0.0) + d
    return TesisSonuc(dogrudan, ic, bag, ur, bulgu)

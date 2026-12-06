"""Elle P&L zinciri: Motor A'nın modelsiz kapanış sayacı (gece tartışması, Moderatör Tur 24).

Amaç: elle bloklardan (ticari, stok, alım, blok 4, duruş, ...) gelen P&L satırlarını EBITDA'ya
kadar zincirlemek ve **her değerin kaynağını saymak**. Modelsiz Motor A'nın ölçütü:
`model_hucresi` sayacı sıfır (STAR Tur 7/12 "iskele sökme"). Bu modül kural koymaz:

- Satır adları, işaretleri ve hangi satırın EBITDA'ya girdiği çağırandan gelir (yapı modelden
  okunur, teyidi kullanıcıda; Anayasa 1). Sabit, oran ya da eşik yazılmaz (İlke 5).
- Kaynak sınıfları: `elle` (kodda denklemle hesaplandı), `girdi` (haftalık paketten okundu),
  `model_hucresi` (modelin önbelleğinden / formülünden alındı; iskele). Bilinmeyen sınıf Blocker.
- Sessiz varsayılan yok: değeri olmayan satır 0 alınmaz, Blocker olur; `model_hucresi` her satır
  için Warning `elle_pl_model_hucresi` (sayım + liste).
- Satış maliyeti: satış miktarı × stok fiyatı (Veri Tur 20'de okunan yapı); fiyatı olmayan
  ürün Blocker (0 sayılmaz).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from src.common import BLOCKER, WARNING, Issue

ELLE, GIRDI, MODEL_HUCRESI = "elle", "girdi", "model_hucresi"
KAYNAKLAR = (ELLE, GIRDI, MODEL_HUCRESI)


def kaynak_sayaci(sayac: dict) -> dict:
    """Elle zincir sayacını kapının değer kaynak sınıflarına çevirir: elle blok = hesaplandi, girdi = girdi,
    model hücresi satırı + elle satırların model hücresi girdileri = model_hucresi."""
    return {"hesaplandi": sayac.get(ELLE, 0), "girdi": sayac.get(GIRDI, 0),
            "model_hucresi": sayac.get(MODEL_HUCRESI, 0) + sayac.get("elle_satir_model_hucresi_girdisi", 0)}


@dataclass
class Deger:
    """Kaynağını taşıyan tek değer."""

    deger: float | None
    kaynak: str
    yer: str = ""  # blok adı, sayfa!hücre ya da girdi etiketi


@dataclass
class PLSatiri:
    ad: str
    deger: Deger
    isaret: int = 1  # EBITDA'ya katkı yönü; çağıran verir (modelden okunan yapı)
    ebitdaya_girer: bool = True


@dataclass
class ZincirSonucu:
    satirlar: list[PLSatiri]
    ebitda: float | None
    sayac: dict[str, int]
    issues: list[Issue] = field(default_factory=list)

    @property
    def modelsiz(self) -> bool:
        """Zincirin DEĞER tarafı temiz mi (model hücresi kaynağı yok, Blocker yok). Bu "modelsiz" sonucu değildir:
        o yalnız `src/kapi.temiz_kosu`'dur ve dosya erişim kaydı ister (K-G7). Burada kapı, erişim kaydı yerine boş kayıtla
        yalnız değer tarafını ölçmek için çağrılır."""
        from ..kapi import temiz_kosu
        return temiz_kosu([], kaynak_sayaci(self.sayac))["modelsiz"] and not any(
            i.severity == BLOCKER for i in self.issues)


def satis_maliyeti(satis: dict[str, float], stok_fiyati: dict[str, float],
                   kaynak: str = ELLE, yer: str = "satis_maliyeti") -> tuple[dict[str, Deger], list[Issue]]:
    """Ürün başına satış miktarı × stok fiyatı. Fiyatı olmayan ürün Blocker, 0 sayılmaz."""
    out: dict[str, Deger] = {}
    issues: list[Issue] = []
    for urun, miktar in satis.items():
        f = stok_fiyati.get(urun)
        if f is None:
            if miktar:
                issues.append(Issue(BLOCKER, "elle_pl_stok_fiyati_yok",
                                    "satışı olan ürünün stok fiyatı yok", location=urun))
            out[urun] = Deger(None if miktar else 0.0, kaynak, yer)
            continue
        out[urun] = Deger(miktar * f, kaynak, yer)
    return out, issues


def model_hucresi_sayaci(satirlar: list[PLSatiri]) -> dict[str, int]:
    sayac = {k: 0 for k in KAYNAKLAR}
    for s in satirlar:
        if s.deger.kaynak in sayac:
            sayac[s.deger.kaynak] += 1
    return sayac


def pl_zincir(satirlar: list[PLSatiri]) -> ZincirSonucu:
    """Satırları EBITDA'ya kadar topla; kaynakları say; sessiz varsayılan bırakma."""
    issues: list[Issue] = []
    adlar: set[str] = set()
    toplam = 0.0
    eksik = False
    for s in satirlar:
        if s.ad in adlar:
            issues.append(Issue(BLOCKER, "elle_pl_tekrar_satir", "aynı P&L satırı iki kez", location=s.ad))
        adlar.add(s.ad)
        if s.deger.kaynak not in KAYNAKLAR:
            issues.append(Issue(BLOCKER, "elle_pl_bilinmeyen_kaynak",
                                f"bilinmeyen kaynak sınıfı: {s.deger.kaynak}", location=s.ad))
        if s.isaret not in (1, -1):
            issues.append(Issue(BLOCKER, "elle_pl_isaret", "işaret +1 ya da -1 olmalı", location=s.ad))
        if s.deger.deger is None:
            issues.append(Issue(BLOCKER, "elle_pl_deger_yok", "satırın değeri yok (0 sayılmaz)", location=s.ad))
            eksik = True
            continue
        if s.ebitdaya_girer:
            toplam += s.isaret * s.deger.deger
    sayac = model_hucresi_sayaci(satirlar)
    mh = [s.ad for s in satirlar if s.deger.kaynak == MODEL_HUCRESI]
    if mh:
        issues.append(Issue(WARNING, "elle_pl_model_hucresi",
                            f"{len(mh)} satır hâlâ model hücresinden (modelsiz değil)",
                            data={"satirlar": mh}))
    return ZincirSonucu(satirlar, None if eksik else toplam, sayac, issues)


def kiyas(sonuc: ZincirSonucu, referans: dict[str, float], tol: float = 1e-6) -> list[Issue]:
    """Elle zinciri hesapçı/kayıtlı model satırlarıyla satır satır kıyasla (yalnız bulgu)."""
    issues: list[Issue] = []
    bizde = {s.ad: s for s in sonuc.satirlar}
    for ad in sorted(set(bizde) | set(referans)):
        if ad not in bizde:
            issues.append(Issue(BLOCKER, "elle_pl_eksik_satir", "referansta var, zincirde yok", location=ad))
            continue
        if ad not in referans:
            issues.append(Issue(WARNING, "elle_pl_fazla_satir", "zincirde var, referansta yok", location=ad))
            continue
        d = bizde[ad].deger.deger
        if d is None or abs(d - referans[ad]) > tol:
            issues.append(Issue(BLOCKER, "elle_pl_fark", "elle ≠ referans", location=ad))
    return issues

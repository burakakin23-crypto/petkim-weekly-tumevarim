"""Motor B – gelir (iskeletin ilk parçası).

Bağımsız motor ham girdiden başlar (karar K-028). Bu modül yalnız ham Forecast dosyasını okur ve geliri
"miktar × fiyat" olarak kurar: ürün × bölüm (üretimden satış / ticari) × kanal (yurt içi / ihracat).
Modelin formüllerine bağlı hiçbir paketi (`src/model_kod`, `src/kalip`, `src/model_alt`) içe almaz; okuma
başlık etiketleriyledir, sabit adres yoktur. Rakam içermez.

Kapsam bilerek dardır: satış maliyeti, stok, yan ürün ve sabit gider yöntemleri karar bekliyor
(açık sorular: yan ürün kredisi ve duruş, stok değerleme, ticari ürünlerde stok); onlar kurulmadı.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..common import BLOCKER, WARNING, Issue

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
BOLUMLER = {"Sales-Production": "uretim", "Sales-Trade": "ticari"}
ALANLAR = {("price", "domestic"): ("fiyat", "yurt_ici"), ("qty", "domestic"): ("miktar", "yurt_ici"),
           ("price", "export"): ("fiyat", "ihracat"), ("qty", "export"): ("miktar", "ihracat")}
URUN_BASLIGI = "Description"
BASLIK_SATIRI_SINIRI = 12


@dataclass
class Satis:
    urun: str
    bolum: str            # uretim | ticari
    kanal: str            # yurt_ici | ihracat
    miktar: float
    fiyat: float
    kaynak: str           # sayfa!hücre (miktar hücresi)

    @property
    def tutar(self) -> float:
        return self.miktar * self.fiyat


def _sayi(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _alan(metin: str):
    m = " ".join(str(metin).lower().split())
    if not m.startswith("sales"):
        return None
    tur = "price" if "price" in m else "qty" if "qty" in m else None
    kanal = "domestic" if "domestic" in m else "export" if "export" in m else None
    return ALANLAR.get((tur, kanal))


def basliklari_bul(satirlar: list[list]) -> dict | None:
    """Bölüm etiketlerinin satırı ve altındaki kolon etiketleri → {urun_kolonu, ilk_veri, kolonlar{(bolum, alan, kanal): c}}."""
    for r, satir in enumerate(satirlar[:BASLIK_SATIRI_SINIRI]):
        bolum_kolonlari = {c: BOLUMLER[str(v).strip()] for c, v in enumerate(satir) if isinstance(v, str) and v.strip() in BOLUMLER}
        if len(set(bolum_kolonlari.values())) < len(BOLUMLER) or r + 1 >= len(satirlar):
            continue
        alt = satirlar[r + 1]
        urun = next((c for c, v in enumerate(alt) if isinstance(v, str) and v.strip() == URUN_BASLIGI), None)
        kolonlar, bolum = {}, None
        for c, v in enumerate(alt):
            if c < len(satir) and isinstance(satir[c], str) and satir[c].strip():
                bolum = bolum_kolonlari.get(c)          # başka bir bölüm etiketi (ör. alım) bölümü kapatır
            alan = _alan(v) if isinstance(v, str) else None
            if bolum and alan:
                kolonlar[(bolum, *alan)] = c
        if urun is not None and kolonlar:
            return {"urun_kolonu": urun, "ilk_veri": r + 2, "kolonlar": kolonlar}
    return None


def satislar(satirlar: list[list], sayfa: str) -> tuple[list[Satis], list[Issue]]:
    from openpyxl.utils import get_column_letter
    b = basliklari_bul(satirlar)
    if b is None:
        return [], [Issue(BLOCKER, "motor_b_gelir_baslik_yok", "satış bölümlerinin başlıkları bulunamadı", sayfa)]
    out, bul, fiyatsiz = [], [], []
    for r in range(b["ilk_veri"], len(satirlar)):
        satir = satirlar[r]
        urun = satir[b["urun_kolonu"]] if b["urun_kolonu"] < len(satir) else None
        if not (isinstance(urun, str) and urun.strip()):
            continue
        for bolum in BOLUMLER.values():
            for kanal in ("yurt_ici", "ihracat"):
                cm, cf = b["kolonlar"].get((bolum, "miktar", kanal)), b["kolonlar"].get((bolum, "fiyat", kanal))
                miktar = _sayi(satir[cm]) if cm is not None and cm < len(satir) else None
                fiyat = _sayi(satir[cf]) if cf is not None and cf < len(satir) else None
                if not miktar:
                    continue
                kaynak = f"{sayfa}!{get_column_letter(cm + 1)}{r + 1}"
                if not fiyat:
                    fiyatsiz.append(f"{urun.strip()} ({kaynak})")       # hacmi var, fiyatı yok: sıfır sayılmaz, bildirilir
                    continue
                out.append(Satis(urun.strip(), bolum, kanal, miktar, fiyat, kaynak))
    if fiyatsiz:
        bul.append(Issue(WARNING, "motor_b_gelir_fiyatsiz_hacim", f"{len(fiyatsiz)} satırda hacim var, fiyat yok; gelire girmedi",
                         "; ".join(fiyatsiz[:20])))
    return out, bul


def oku(yol, yil: int, ay: int, sayfa_kalibi: str = "Total {ay} Düzenlenmiş") -> tuple[list[Satis], list[Issue]]:
    """Ham Forecast dosyasından ayın satış satırları. Sayfa adı kalıbı ayın adıyla doldurulur; sayfa yoksa Blocker."""
    import openpyxl
    sayfa = sayfa_kalibi.format(ay=AYLAR[ay - 1], yil=yil)
    wb = openpyxl.load_workbook(Path(yol), read_only=True, data_only=True)
    if sayfa not in wb.sheetnames:
        return [], [Issue(BLOCKER, "motor_b_gelir_sayfa_yok", "ham Forecast dosyasında ayın toplam sayfası yok", sayfa)]
    return satislar([list(r) for r in wb[sayfa].iter_rows(values_only=True)], sayfa)


def gelir(satis: list[Satis]) -> dict:
    """Toplam, bölüm bazında ve ürün × bölüm bazında gelir."""
    bolum, urun = {b: 0.0 for b in BOLUMLER.values()}, {}
    for s in satis:
        bolum[s.bolum] += s.tutar
        urun[(s.urun, s.bolum)] = urun.get((s.urun, s.bolum), 0.0) + s.tutar
    return {"toplam": sum(bolum.values()), "bolum": bolum, "urun": urun}

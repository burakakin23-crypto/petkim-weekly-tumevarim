"""RAW sayfalarında hücreyi etiketle bulma.

Bir hücrenin konumu üç parçadır: sayfa adı, satır etiketi, kolon etiketi.
- Satır etiketi: hücrenin solundaki metin hücreleri (kodlar dahil); ilk etiket
  kolonunda boşluk varsa yukarıdaki son dolu değer taşınır (birleştirilmiş grup adları).
- Kolon etiketi: üst başlık satırlarındaki metinler; satırda boş hücreye soldaki son metin taşınır
  (birleştirilmiş ay ve bölüm başlıkları).
- Ay belirteçleri ({yy}, {mm}, {ay}, ...) koşu ayına göre doldurulur; öğrenilen tarif başka ayda da çalışır.
Aynı (satır, kolon) etiketi birden çok hücrede varsa sıra numarası eklenir; çakışma bulgu olarak döner.
"""
from __future__ import annotations

import datetime as dt
import re

AYLAR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
AY3 = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
_KOD = re.compile(r"^[A-Z]?\d+$")
BASLIK_SATIR = 8          # kolon etiketi en çok bu kadar üst satırdan okunur
_YIL_PAYI = 50            # başlıktaki sayı, bugünden en çok bu kadar yıl uzak bir tarihse tarih sayılır


def _seri_tarih(v):
    """xlsb başlığındaki tarih seri numarası → datetime; tarih değilse None."""
    if not (isinstance(v, (int, float)) and not isinstance(v, bool) and float(v).is_integer() and v > 0):
        return None
    from openpyxl.utils.datetime import from_excel
    try:
        d = from_excel(v)
    except (ValueError, OverflowError):
        return None
    return d if abs(d.year - dt.date.today().year) <= _YIL_PAYI else None


def _metin(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, dt.datetime):
        return v.strftime("%Y-%m")
    if isinstance(v, str):
        s = " ".join(v.replace("\xa0", " ").split())
        if re.fullmatch(r"0x[0-9a-fA-F]+|#[A-Z/0!?]+", s):      # Excel hata değeri metin olarak gelmiş
            return None
        return s or None
    return None


def _baslik_metni(v) -> str | None:
    """Başlık hücresi: metin, tarih ya da tarih seri numarası (xlsb tarihleri sayı olarak gelir)."""
    d = _seri_tarih(v)
    if d is not None:
        return d.strftime("%Y-%m")
    return _metin(v)


def belirtecler(yil: int, ay: int) -> list[tuple[str, str]]:
    """(metin, belirteç) – uzun olan önce (ör. 'Aralık 26' içindeki 'Aralık' 'Ara'dan önce)."""
    yy = f"{yil % 100:02d}"
    mm = f"{ay:02d}"
    return [(f"{yil}-{mm}", "{yyyy}-{mm}"), (f"{yy}-{mm}", "{yy}-{mm}"), (AYLAR[ay - 1], "{ay}"),
            (MON[ay - 1], "{mon}"), (AY3[ay - 1], "{ay3}")]


def genellestir(s: str, yil: int, ay: int) -> str:
    for metin, bel in belirtecler(yil, ay):
        if bel == "{ay3}" or bel == "{mon}":
            s = re.sub(rf"(?<![\wçğıöşüÇĞİÖŞÜ]){re.escape(metin)}(?![\wçğıöşüÇĞİÖŞÜ])", bel, s)
        else:
            s = s.replace(metin, bel)
    return s


def doldur(s: str, yil: int, ay: int) -> str:
    for metin, bel in belirtecler(yil, ay):
        s = s.replace(bel, metin)
    return s


class Sayfa:
    """Bir RAW sayfasının etiket dizini. `hucreler`: {(satır, kolon): değer} (1 tabanlı)."""

    def __init__(self, hucreler: dict):
        self.h = hucreler
        self.max_satir = max((r for r, _ in hucreler), default=0)
        self.max_kolon = max((c for _, c in hucreler), default=0)
        self._satir = {}
        self._kolon = {}
        self._dizin = None
        self.cakisan = set()

    def satir_etiketi(self, r: int, c: int) -> tuple:
        key = (r, c)
        if key not in self._satir:
            out = []
            for j in range(1, c):
                t = _metin(self.h.get((r, j)))
                if t is None and j == self._ilk_etiket_kolonu(c):
                    t = self._yukaridan(r, j)
                if t is not None:
                    out.append(t)
            self._satir[key] = tuple(out)
        return self._satir[key]

    def _ilk_etiket_kolonu(self, c: int) -> int | None:
        if not hasattr(self, "_metin_kolonlari"):
            veri_satiri = {r for (r, _c), v in self.h.items()
                           if isinstance(v, (int, float)) and not isinstance(v, bool)}
            self._metin_kolonlari = sorted({cc for (r, cc), v in self.h.items()
                                            if isinstance(v, str) and r in veri_satiri})
        for j in self._metin_kolonlari:
            if j < c:
                return j
            break
        return None

    def _yukaridan(self, r: int, j: int):
        for rr in range(r - 1, 0, -1):
            t = _metin(self.h.get((rr, j)))
            if t is not None:
                return t
        return None

    def baslik_sonu(self) -> int:
        """Başlık bölgesinin son satırı: en az üç sayısal hücre taşıyan ilk satırdan öncesi (en çok BASLIK_SATIR)."""
        if getattr(self, "_bs", None) is None:
            say = {}
            for (r, _c), v in self.h.items():
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    say[r] = say.get(r, 0) + 1
            ilk = min((r for r, n in say.items() if n >= 3), default=BASLIK_SATIR + 1)
            # model biçimli sayfalarda (dönem başı/sonu tarih satırları) başlık tarih satırına kadar uzar
            tarih = {}
            for (r, _c), v in self.h.items():
                if r <= BASLIK_SATIR and (isinstance(v, dt.datetime) or _seri_tarih(v) is not None):
                    tarih[r] = tarih.get(r, 0) + 1
            son_tarih = max((r for r, n in tarih.items() if n >= 3), default=0)
            self._bs = min(max(ilk - 1, son_tarih), BASLIK_SATIR)
        return self._bs

    def kolon_etiketi(self, r: int, c: int) -> tuple:
        son = min(r - 1, self.baslik_sonu())
        key = (son, c)
        if key not in self._kolon:
            out = []
            for rr in range(1, son + 1):
                v0 = self.h.get((rr, c))
                t = _baslik_metni(v0)
                if v0 is None:                      # birleştirilmiş başlık: soldaki son dolu hücre
                    for j in range(c - 1, 0, -1):
                        v = self.h.get((rr, j))
                        if v is not None:
                            t = _baslik_metni(v)
                            break
                if t is not None:
                    out.append(t)
            self._kolon[key] = tuple(out)
        return self._kolon[key]

    def etiket(self, r: int, c: int) -> tuple[tuple, tuple]:
        return self.satir_etiketi(r, c), self.kolon_etiketi(r, c)

    def dizin(self) -> dict:
        """(satır etiketi, kolon etiketi, sıra) → (r, c) – her sayısal ya da boş veri hücresi için."""
        if self._dizin is None:
            d, say = {}, {}
            for r in range(1, self.max_satir + 1):
                for c in range(1, self.max_kolon + 1):
                    v = self.h.get((r, c))
                    if isinstance(v, str) or isinstance(v, dt.datetime):
                        continue
                    se, ke = self.etiket(r, c)
                    if not se and not ke:
                        continue
                    k = (se, ke)
                    n = say.get(k, 0)
                    say[k] = n + 1
                    d[(se, ke, n)] = (r, c)
            self._dizin = d
        return self._dizin

    def _harita(self) -> dict:
        if getattr(self, "_hrt", None) is None:
            m = {}
            for c in range(1, self.max_kolon + 1):
                for r in range(1, self.max_satir + 1):
                    v = self.h.get((r, c))
                    if isinstance(v, (str, dt.datetime)):
                        continue
                    m.setdefault(self.etiket(r, c), []).append((r, c))
            for v in m.values():
                v.sort()
            self._hrt = m
        return self._hrt

    def bul(self, se: tuple, ke: tuple, n: int = 0):
        """Etiketten hücre: (r, c) ya da None. Boş hücreler de bulunur."""
        aday = self._harita().get((tuple(se), tuple(ke)), [])
        return aday[n] if n < len(aday) else None

    def sira(self, r: int, c: int) -> int:
        """Hücrenin aynı etiketli hücreler arasındaki sırası (bul ile aynı sıralama)."""
        aday = self._harita().get(self.etiket(r, c), [])
        return aday.index((r, c)) if (r, c) in aday else 0


def oku(path, data_only: bool = True, sayfalar=None) -> dict:
    """Çalışma kitabını {sayfa: Sayfa} olarak okur (değerler). .xlsb de okunur (pyxlsb)."""
    if str(path).lower().endswith(".xlsb"):
        from pyxlsb import open_workbook
        out = {}
        with open_workbook(str(path)) as wb:
            for sname in wb.sheets:
                if sayfalar is not None and sname not in sayfalar:
                    continue
                h = {}
                with wb.get_sheet(sname) as sh:
                    for row in sh.rows(sparse=True):
                        for c in row:
                            if c.v is not None and c.v != "":
                                h[(c.r + 1, c.c + 1)] = c.v
                out[sname] = Sayfa(h)
        return out
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=data_only, read_only=True)
    out = {}
    for ws in wb.worksheets:
        h = {}
        for row in ws.iter_rows():
            for cell in row:
                if cell.value is not None and getattr(cell, "column", None):
                    h[(cell.row, cell.column)] = cell.value
        out[ws.title] = Sayfa(h)
    return out

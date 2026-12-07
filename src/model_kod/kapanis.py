"""Bağımlılık kapanışı ve kaynak etiketi sayacı (gece tartışması, Moderatör Tur 9).

Bir hedef hücreden (ör. aylık P&L'in EBITDA satırı) geriye doğru, formülleri **hesaplamadan** okuyarak
hedefin dokunduğu bütün hücreleri bulur ve her yaprağı kaynağına göre etiketler. Üç soruya hizmet eder:
- H1: aylık P&L hangi sayfalara dokunuyor ("yalnız aylık zincir" listesi);
- bir yapıştırma alanı (ör. finansman/vergi döngüsü) hedefin kapanışında var mı (durağan kanıt);
- "modelden okunan hücre" sayacı (STAR Tur 7, iskele sökme): etiket başına yaprak sayısı.

Kapanış tutucudur: `IF` dallarının ikisi de sayılır (fazla sayar, eksik saymaz). Eksik sayabilecek tek
yer dinamik başvurulardır (`OFFSET`, `INDIRECT`): bu hücreler `dinamik` kümesinde ayrıca listelenir;
kapanışın tam olduğu ancak bu küme boşsa söylenebilir. Çıktı yalnız hücre adresi ve sayımdır; değer okunmaz.

Yaprak etiketleri:
- `dis_baglanti`: başka dosyaya başvuru (`[n]Sayfa!Hücre`) – girdi bağlanmamış;
- `girdi`: girdi dosyasından bağlanan hücre (`girdi.sabitler` anahtarları);
- `yapistirma`: döngü yapıştırma alanı (yaprak sayılır; döngü burada kesilir);
- `model_onbellek`: hesaplanmayan sayfadaki formüllü hücre (değeri modelin önbelleğinden gelir);
- `elle_sabit`: formülsüz, değeri olan hücre (modelde elle yazılmış ya da yapıştırılmış değer);
- `bos`: formülsüz, değersiz hücre.
Ayrıca `gomulu_sayi`: içinde 0 ve 1 dışında sayı geçen formül hücreleri (formüle gömülü elle sayı).
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

from src.model_kod.hesapci import col2n, n2col, tokenize

_HUCRE = re.compile(r"([A-Z]+)(\d+)$")
_DINAMIK = ("OFFSET(", "INDIRECT(")


@dataclass
class Kapanis:
    hucreler: set = field(default_factory=set)        # kapanıştaki formüllü (iç) hücreler (sayfa, hücre)
    yapraklar: dict = field(default_factory=dict)     # (sayfa, hücre) -> etiket
    dinamik: set = field(default_factory=set)         # OFFSET / INDIRECT içeren hücreler
    gomulu_sayi: set = field(default_factory=set)     # formüle gömülü sayı içeren hücreler
    cozulemeyen: set = field(default_factory=set)     # ayrıştırılamayan formül / bilinmeyen ad

    def sayfa_sayim(self) -> dict:
        c = Counter(sh for sh, _ in self.hucreler)
        c.update(sh for sh, _ in self.yapraklar)
        return dict(c)

    def etiket_sayim(self) -> dict:
        return dict(Counter(self.yapraklar.values()))

    def icerir(self, hucreler) -> set:
        """Verilen hücrelerden kapanışta olanlar (ör. bir yapıştırma alanı hedefi etkiliyor mu)."""
        tum = self.hucreler | set(self.yapraklar)
        return {k for k in hucreler if k in tum}

    @property
    def tam(self) -> bool:
        return not self.dinamik and not self.cozulemeyen


def _sayfa_adres(t: str, sh0: str):
    if "!" in t:
        sh, a = t.rsplit("!", 1)
        sh = sh[1:-1].replace("''", "'") if sh.startswith("'") else sh
    else:
        sh, a = sh0, t
    return sh, a.replace("$", "")


def _genislet(sayfa_hucreleri: dict, a: str):
    """Aralığı sayfada var olan hücrelere açar (tam sütun dahil)."""
    if ":" not in a:
        return [a]
    p, q = a.split(":")
    m1, m2 = _HUCRE.match(p), _HUCRE.match(q)
    if m1 and m2:
        r1, r2 = sorted((int(m1.group(2)), int(m2.group(2))))
        c1, c2 = sorted((col2n(m1.group(1)), col2n(m2.group(1))))
    else:                                    # tam sütun A:C
        r1, r2 = 1, 10 ** 9
        c1, c2 = sorted((col2n(re.sub(r"\d", "", p)), col2n(re.sub(r"\d", "", q))))
    alan = (r2 - r1 + 1) * (c2 - c1 + 1)
    if alan <= len(sayfa_hucreleri):
        return [f"{n2col(c)}{r}" for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)]
    out = []
    for k in sayfa_hucreleri:
        m = _HUCRE.match(k)
        if m and r1 <= int(m.group(2)) <= r2 and c1 <= col2n(m.group(1)) <= c2:
            out.append(k)
    return out


def kapanis(sayfalar: dict, hedefler, hesaplanan, girdi=(), yapistirma=(), ad_ref=None) -> Kapanis:
    """`hedefler`: [(sayfa, hücre)]. `sayfalar`, `hesaplanan` Hesapci ile aynı biçimde.

    `girdi`, `yapistirma`: (sayfa, hücre) kümeleri; `ad_ref`: tanımlı ad -> başvuru metni.
    """
    hesaplanan, girdi, yapistirma = set(hesaplanan), set(girdi), set(yapistirma)
    ad_ref = ad_ref or {}
    k = Kapanis()
    yigin = [(sh, r.replace("$", "")) for sh, r in hedefler]
    gorulen = set()
    while yigin:
        key = yigin.pop()
        if key in gorulen:
            continue
        gorulen.add(key)
        sh, ref = key
        if key in yapistirma:
            k.yapraklar[key] = "yapistirma"
            continue
        if key in girdi:
            k.yapraklar[key] = "girdi"
            continue
        f, v = sayfalar.get(sh, {}).get(ref, (None, None))
        formullu = isinstance(f, str) and f.startswith("=") and f.strip() != "="
        if not formullu:
            k.yapraklar[key] = "bos" if v is None or v == "" else "elle_sabit"
            continue
        if sh not in hesaplanan:
            k.yapraklar[key] = "model_onbellek"
            continue
        k.hucreler.add(key)
        fu = f.upper()
        if any(d in fu for d in _DINAMIK):
            k.dinamik.add(key)
        try:
            toks = tokenize(f[1:])
        except ValueError:
            k.cozulemeyen.add(key)
            continue
        for tur, t in toks:
            if tur == "num" and float(t) not in (0.0, 1.0):
                k.gomulu_sayi.add(key)
            elif tur == "name" and t.upper() not in ("TRUE", "FALSE"):
                if t in ad_ref:
                    toks2 = tokenize(ad_ref[t].lstrip("="))
                    for tur2, t2 in toks2:
                        if tur2 == "ref":
                            _ekle(k, yigin, sayfalar, t2, sh)
                else:
                    k.cozulemeyen.add(key)
            elif tur == "ref":
                _ekle(k, yigin, sayfalar, t, sh)
    return k


def _ekle(k: Kapanis, yigin: list, sayfalar: dict, t: str, sh0: str):
    sh, a = _sayfa_adres(t, sh0)
    if re.match(r"\[\d+\]", sh):
        k.yapraklar[(sh, a)] = "dis_baglanti"
        return
    for r in _genislet(sayfalar.get(sh, {}), a):
        yigin.append((sh, r))

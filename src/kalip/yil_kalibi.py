"""Yıl geçişi: yeni yılın bütçe modelini haftalık kalıp yapar (açılış stoğu stok raporlarına bağlanır).

Bütçe modeli açılış stoğunu ("Inv Inputs", miktar ve birim maliyet kolonları) bir önceki yılın forecast modelinin
kapanışına bağlar. Haftalık çalışmada açılış stoğu stok raporlarından okunur (kullanıcı kuralı 24.12.2026: yeni
yılın ilk koşusunda açılış = verilen son stok raporları). Haftalık mantık değişmediği için bağlantılar yeniden
kurulmaz: bir önceki yılın haftalık kalıbındaki (son aylık n+m modeli) stok raporu bağlantıları, ürün adı aynı olan
satırlara aynen taşınır. Taşınan formüllerin okuduğu stok raporu kitapları yeni modele bağlantı olarak eklenir;
kolon çevirisi ve gruplama bundan sonra her koşuda olduğu gibi `ay_cevir` ve `stok_grup` ile yapılır.

Kurallar
- Eski kalıpta stok raporuna bağlı hücre → formül aynen taşınır (bağlantı numarası yeni modele göre çevrilir).
- Eski kalıpta boş ya da sabit, yeni modelde eski yılın forecast'ine bağlı hücre → eski kalıptaki gibi (boş / sabit)
  olur: stok raporunda olmayan kalemin açılışı bütçe varsayımından alınmaz. Kalemler bulguda listelenir.
- Eski kalıpta stok raporu dışında bir kitaba bağlı hücre → yeni modeldeki hali korunur ve bildirilir.
- Ürün adı tutmayan satır varsa hiçbir şey yazılmaz (Blocker); satır eşlemesi tahmin edilmez.
Rakam yazdırmaz.
"""
from __future__ import annotations

import html
import re
import sys
import urllib.parse
import zipfile
from pathlib import Path

from ..ara import xlsx_yaz
from ..common import BLOCKER, INFO, WARNING, Issue
from ..model_kod import girdi
from ..readers import result_file
from .ay_cevir import STOK_KITAP, STOK_SAYFASI

KOLONLAR = ("F", "G")            # miktar, birim maliyet
AD_KOLONU = "D"
_DIS = re.compile(r"\[(\d+)\]")
_CT_LINK = "application/vnd.openxmlformats-officedocument.spreadsheetml.externalLink+xml"
_CT_RELS = "application/vnd.openxmlformats-package.relationships+xml"
_REL_LINK = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/externalLink"


def _ad(kit: dict, n: int) -> str:
    return urllib.parse.unquote(kit[n].get("hedef", "") or "").replace("\\", "/").split("/")[-1]


def plan(yeni: dict, eski: dict, stok_e: set) -> tuple[dict, dict, list[Issue]]:
    """yeni / eski: stok sayfasının hücreleri {hücre: (formül, değer)}; stok_e: eski kalıpta stok raporu olan kitap
    numaraları. Döner: (formuller {hücre: eski numaralı formül | ''}, degerler {hücre: değer}, bulgular)."""
    satir = lambda ref: int(re.sub(r"\D", "", ref))
    son = max([satir(r) for r in list(yeni) + list(eski)] or [0])
    tutmayan = [str(r) for r in range(1, son + 1)
                if (yeni.get(f"{AD_KOLONU}{r}", (None, None))[1] or "") != (eski.get(f"{AD_KOLONU}{r}", (None, None))[1] or "")]
    if tutmayan:
        return {}, {}, [Issue(BLOCKER, "yil_stok_satir", f"{len(tutmayan)} satırda ürün adı iki modelde farklı; stok "
                              "bağlantıları taşınmadı", f"{STOK_SAYFASI}: satır " + ", ".join(tutmayan[:30]))]
    formuller, degerler, tasinan, sifirlanan, korunan = {}, {}, 0, [], []
    for r in range(1, son + 1):
        ad = yeni.get(f"{AD_KOLONU}{r}", (None, None))[1]
        for k in KOLONLAR:
            ref = f"{k}{r}"
            fe, ve = eski.get(ref, (None, None))
            fy, _vy = yeni.get(ref, (None, None))
            dis_e = {int(x) for x in _DIS.findall(fe)} if isinstance(fe, str) else set()
            dis_y = bool(isinstance(fy, str) and _DIS.search(fy))
            if dis_e and dis_e <= stok_e:
                formuller[ref] = fe
                tasinan += 1
            elif dis_e:
                if dis_y:
                    korunan.append(f"{ref} ({ad})")
            elif dis_y:                                    # eski kalıpta rapor bağlantısı yok: bütçe varsayımı alınmaz
                formuller[ref] = "" if not isinstance(fe, str) else fe
                degerler[ref] = ve if not isinstance(fe, str) else None
                if k == KOLONLAR[0]:
                    sifirlanan.append(str(ad))
    bul = [Issue(INFO, "yil_stok_tasindi", f"{tasinan} açılış stoğu hücresi önceki yılın haftalık kalıbındaki stok raporu "
                 "bağlantısına çevrildi")]
    if sifirlanan:
        bul.append(Issue(WARNING, "yil_stok_raporda_yok", f"{len(sifirlanan)} kalemin açılış stoğu stok raporlarına bağlı "
                         "değil (önceki yılın haftalık kalıbında da değildi); bütçe modelindeki açılış alınmadı",
                         ", ".join(sifirlanan)))
    if korunan:
        bul.append(Issue(WARNING, "yil_stok_korundu", f"{len(korunan)} hücre önceki kalıpta stok raporu dışında bir dosyaya "
                         "bağlı; bütçe modelindeki hali korundu", "; ".join(korunan)))
    return formuller, degerler, bul


def bos_hedefleri_bagla(sayfalar: dict, tarif: dict, out: dict) -> list[Issue]:
    """Tarifin haftalık girdilerden ürettiği bir Model Alt hedefi, modelin girdi sayfasında BOŞ hücreye denk geliyorsa
    (bütçede o kalem öngörülmediği için bağlantı kurulmamış) hücre Model Alt'a bağlanır; satır etiketi tarifin
    etiketiyle aynı olmalıdır. Haftalık RAW'daki değer böylece modele akar (RAW belirleyicidir). Etiketi olmayan
    satır (modelde o ürünün bloğu yok) bağlanmaz; haftalık değeri sıfırdan farklıysa bildirilir.
    out: {(sayfa, satır): değer} – tarifin bu koşuda ürettiği değerler."""
    import collections
    bosluk = lambda x: " ".join(str(x).split())
    baglanan, satirsiz = [], []
    for sh in {h["sayfa"] for h in tarif["hedefler"]}:
        cells = sayfalar.get(sh, {})
        kol = tarif["ay_kolonu"][sh]
        say = collections.Counter()
        for ref, (f, _v) in cells.items():
            m = girdi._TEK.match(f) if isinstance(f, str) else None
            if m and ref.startswith(kol) and m.group("sh").replace("''", "'") == sh and m.group("c") + m.group("r") == ref:
                say[int(m.group("n"))] += 1
        if not say:
            continue
        n = say.most_common(1)[0][0]
        for h in tarif["hedefler"]:
            if h["sayfa"] != sh or h["tur"] != "raw":
                continue
            ref = h["hucre"]
            f, v = cells.get(ref, (None, None))
            if f is not None or v not in (None, "", 0, 0.0):
                continue
            r = int(re.sub(r"\D", "", ref))
            etk = {bosluk(cells.get(f"{c}{r}", (None, None))[1]) for c in "BCDEFGH" if cells.get(f"{c}{r}", (None, None))[1]}
            if etk & {bosluk(x) for x in h.get("etiket", [])}:
                cells[ref] = (f"='[{n}]{sh}'!{ref}", None)
                baglanan.append(f"{sh}!{ref} ({' / '.join(h['etiket'][:2])})")
            elif h.get("etiket") and out.get((sh, r)):
                satirsiz.append(f"{sh}!{ref} ({' / '.join(h['etiket'][:2])})")
    bul = []
    if baglanan:
        bul.append(Issue(WARNING, "yil_bos_hedef_baglandi", f"{len(baglanan)} Model Alt hedefi bütçe modelinde boş hücreydi "
                         "(bağlantı kurulmamış); haftalık değer aksın diye Model Alt'a bağlandı", "; ".join(baglanan)))
    if satirsiz:
        bul.append(Issue(WARNING, "yil_hedef_satirsiz", f"{len(satirsiz)} Model Alt hedefinin haftalık değeri var ama modelde "
                         "satırı yok; sonuca akmadı (hangi yapıya bağlanacağı sorulur)", "; ".join(satirsiz)))
    return bul


def _sayfa_yolu(z: zipfile.ZipFile, sayfa: str) -> str:
    return xlsx_yaz._sayfa_yollari(z)[sayfa]


def stok_baglantilarini_tasi(yeni_xlsx, eski_xlsx, hedef_xlsx) -> list[Issue]:
    """Bütçe modelinin (.xlsx kopyası) stok sayfasını önceki yılın haftalık kalıbındaki stok raporu bağlantılarıyla
    yeniden yazar; sonucu `hedef_xlsx`'e kaydeder."""
    kit_e, kit_y = girdi.dis_kitaplar(eski_xlsx), girdi.dis_kitaplar(yeni_xlsx)
    stok_e = {n for n, k in kit_e.items() if STOK_KITAP.search(urllib.parse.unquote(k.get("hedef", "") or ""))}
    if not stok_e:
        return [Issue(BLOCKER, "yil_stok_kaynak", "önceki yılın kalıbında stok raporu bağlantısı yok")]
    yeni = result_file.read(yeni_xlsx, [STOK_SAYFASI]).sheets.get(STOK_SAYFASI)
    eski = result_file.read(eski_xlsx, [STOK_SAYFASI]).sheets.get(STOK_SAYFASI)
    if yeni is None or eski is None:
        return [Issue(BLOCKER, "yil_stok_sayfa", f"{STOK_SAYFASI} sayfası iki modelden birinde yok")]
    formuller, degerler, bul = plan(yeni, eski, stok_e)
    if any(b.severity == BLOCKER for b in bul):
        return bul
    kullanilan = sorted({int(x) for f in formuller.values() if f for x in _DIS.findall(f)})
    yeni_no = {n: len(kit_y) + i for i, n in enumerate(kullanilan, 1)}
    formuller = {ref: (_DIS.sub(lambda m: f"[{yeni_no[int(m.group(1))]}]", f) if f else f) for ref, f in formuller.items()}
    with zipfile.ZipFile(eski_xlsx) as ze, zipfile.ZipFile(yeni_xlsx) as zy, \
            zipfile.ZipFile(hedef_xlsx, "w", zipfile.ZIP_DEFLATED) as out:
        dis_e = xlsx_yaz._dis_yollari(ze)
        var = {int(m) for ad in zy.namelist() for m in re.findall(r"externalLinks/externalLink(\d+)\.xml$", ad)}
        rids = {int(x) for x in re.findall(r'Id="rId(\d+)"', zy.read("xl/_rels/workbook.xml.rels").decode())}
        parca, sira = {}, []
        for n in kullanilan:
            dosya = max(var | {0}) + 1
            var.add(dosya)
            rid = max(rids | {0}) + 1
            rids.add(rid)
            yol = dis_e[n]
            parca[f"xl/externalLinks/externalLink{dosya}.xml"] = ze.read(yol)
            parca[f"xl/externalLinks/_rels/externalLink{dosya}.xml.rels"] = ze.read(
                yol.replace("externalLinks/", "externalLinks/_rels/") + ".rels")
            sira.append((dosya, rid))
        stok_yolu = _sayfa_yolu(zy, STOK_SAYFASI)
        for info in zy.infolist():
            ad, veri = info.filename, zy.read(info.filename)
            if ad == "xl/calcChain.xml":
                continue
            if ad == "[Content_Types].xml":
                ek = "".join(f'<Override PartName="/xl/externalLinks/externalLink{d}.xml" ContentType="{_CT_LINK}"/>'
                             f'<Override PartName="/xl/externalLinks/_rels/externalLink{d}.xml.rels" ContentType="{_CT_RELS}"/>'
                             for d, _r in sira)
                veri = re.sub(rb'<Override[^>]*calcChain[^>]*/>', b"", veri).replace(b"</Types>", ek.encode() + b"</Types>")
            elif ad == "xl/_rels/workbook.xml.rels":
                ek = "".join(f'<Relationship Id="rId{r}" Type="{_REL_LINK}" Target="externalLinks/externalLink{d}.xml"/>'
                             for d, r in sira)
                veri = re.sub(rb'<Relationship [^>]*calcChain[^>]*/>', b"", veri).replace(
                    b"</Relationships>", ek.encode() + b"</Relationships>")
            elif ad == "xl/workbook.xml":
                ek = "".join(f'<externalReference r:id="rId{r}"/>' for _d, r in sira)
                veri = veri.replace(b"</externalReferences>", ek.encode() + b"</externalReferences>")
            elif ad == stok_yolu:
                x, yz = xlsx_yaz.sayfa_yaz(veri.decode(), degerler, formuller)
                if yz:
                    bul.append(Issue(BLOCKER, "yil_stok_yazilamadi", f"{len(yz)} hücre yazılamadı", ", ".join(yz[:20])))
                veri = x.encode()
            out.writestr(info, veri)
        for ad, veri in parca.items():
            out.writestr(ad, veri)
    bul.append(Issue(INFO, "yil_stok_kitap", f"{len(kullanilan)} stok raporu bağlantısı modele eklendi",
                     "; ".join(html.unescape(_ad(kit_e, n)) for n in kullanilan)))
    return bul


if __name__ == "__main__":
    for i in stok_baglantilarini_tasi(sys.argv[1], sys.argv[2], sys.argv[3]):
        print(f"{i.severity:8} {i.code}: {i.message}" + (f" [{i.location[:300]}]" if i.location else ""))
    print(Path(sys.argv[3]))

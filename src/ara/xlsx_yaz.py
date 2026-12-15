"""Kalıp .xlsx dosyasının kopyasına yeni hücre değerlerini, değişen formülleri ve yeni bağlantı adlarını yazar.

Dosya yeniden kurulmaz: zip içindeki sayfa XML'lerinde yalnız ilgili hücreler değiştirilir; biçim, formül,
tanımlı ad ve öteki her şey kalıptaki gibi kalır. Hesap zinciri (calcChain) silinir; Excel açılışta yeniden kurar.
"""
from __future__ import annotations

import html
import re
import urllib.parse
import zipfile

from ..model_kod.hesapci import XErr, col2n

_C = re.compile(r"<c\b([^>]*?)(/>|>(.*?)</c>)", re.S)
_ROW = re.compile(r"<row\b([^>]*?)(/>|>(.*?)</row>)", re.S)
_R = re.compile(r'\br="([A-Z]+)(\d+)"')
_F = re.compile(r"<f\b[^>]*?(?:/>|>.*?</f>)", re.S)


def _deger_xml(v) -> tuple[str, str]:
    """(t özniteliği, <v> içeriği); None → ('', '')."""
    if v is None or v == "":
        return "", ""
    if isinstance(v, XErr):
        return ' t="e"', f"<v>{html.escape(str(v))}</v>"
    if isinstance(v, bool):
        return ' t="b"', f"<v>{int(v)}</v>"
    if isinstance(v, (int, float)):
        return "", f"<v>{v!r}</v>"
    return ' t="str"', f"<v>{html.escape(str(v), quote=False)}</v>"


def _hucre(attrs: str, ic: str | None, ref: str, deger, formul) -> str:
    """Tek hücre öğesini yeniden kurar. formul: None → kalıptaki <f> korunur; '' → formül kaldırılır; metin → yeni formül."""
    attrs = re.sub(r'\s+t="[^"]*"', "", attrs or f' r="{ref}"')
    f_xml = ""
    if formul is None:
        m = _F.search(ic or "")
        f_xml = m.group(0) if m else ""
    elif formul:
        f_xml = f"<f>{html.escape(formul.lstrip('='), quote=False)}</f>"
    t, v = _deger_xml(deger)
    if not f_xml and not v:
        return f"<c{attrs}/>"
    return f"<c{attrs}{t}>{f_xml}{v}</c>"


def sayfa_yaz(xml: str, degerler: dict, formuller: dict, formul_metni=None) -> tuple[str, list]:
    """degerler: {hücre: değer}; formuller: {hücre: '' | yeni formül}. Kalıpta olmayan hücre satırına eklenir.
    formul_metni(hücre) → hücrenin açık formül metni: formülü değişen hücre paylaşılan bir formülün ana hücresiyse
    o formülü paylaşan öteki hücrelere kendi açık formülleri yazılır (paylaşım çözülür).
    Döner: (yeni xml, yazılamayan hücreler)."""
    kalan = dict(degerler)
    for ref in formuller:
        kalan.setdefault(ref, None)
    cozulen = set()                              # paylaşımı çözülecek formül grupları (si)
    for m in _C.finditer(xml):
        rm = _R.search(m.group(1))
        if rm and (rm.group(1) + rm.group(2)) in formuller:
            ana = re.search(r'<f\b[^>]*t="shared"[^>]*>', m.group(3) or "")
            if ana and " ref=" in ana.group(0):
                cozulen.add(re.search(r'\bsi="(\d+)"', ana.group(0)).group(1))

    def cevir(m):
        rm = _R.search(m.group(1))
        if not rm:
            return m.group(0)
        ref = rm.group(1) + rm.group(2)
        ic = m.group(3)
        if cozulen and ref not in formuller:
            pm = re.search(r'<f\b[^>]*t="shared"[^>]*\bsi="(\d+)"[^>]*?(?:/>|>.*?</f>)', ic or "", re.S)
            if pm and pm.group(1) in cozulen:
                metin = formul_metni(ref) if formul_metni else None
                if not metin:
                    raise ValueError(f"paylaşılan formül çözülemedi: {ref}")
                ic = ic.replace(pm.group(0), f"<f>{html.escape(metin.lstrip('='), quote=False)}</f>")
                if ref not in kalan:
                    return f"<c{m.group(1)}>{ic}</c>"
        if ref not in kalan:
            return m.group(0)
        v = kalan.pop(ref)
        return _hucre(m.group(1), ic, ref, v, formuller.get(ref))

    xml = _C.sub(cevir, xml)
    yazilamayan = []
    for ref, v in list(kalan.items()):          # kalıpta hücre öğesi yok: satırına sütun sırasıyla eklenir
        col, row = re.fullmatch(r"([A-Z]+)(\d+)", ref).groups()
        yeni = _hucre(None, None, ref, v, formuller.get(ref) or "")
        eklendi = False

        def satir(m):
            nonlocal eklendi
            if not re.search(rf'\br="{row}"', m.group(1)):
                return m.group(0)
            eklendi = True
            ic = m.group(3) or ""
            yer = len(ic)
            for cm in _C.finditer(ic):
                r2 = _R.search(cm.group(1))
                if r2 and col2n(r2.group(1)) > col2n(col):
                    yer = cm.start()
                    break
            return f"<row{m.group(1)}>{ic[:yer]}{yeni}{ic[yer:]}</row>"

        xml = _ROW.sub(satir, xml)
        if not eklendi:
            yazilamayan.append(ref)
    return xml, yazilamayan


def _sayfa_yollari(z: zipfile.ZipFile) -> dict:
    wbx = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    hedef = {}
    for m in re.finditer(r"<Relationship ([^>]*)/>", rels):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        hedef[a["Id"]] = a["Target"]
    out = {}
    for m in re.finditer(r"<sheet\b([^>]*)/>", wbx):
        a = dict(re.findall(r'([\w:]+)="([^"]*)"', m.group(1)))
        t = hedef[a["r:id"]]
        out[html.unescape(a["name"])] = t.lstrip("/") if t.startswith("/") else "xl/" + t
    return out


def _dis_yollari(z: zipfile.ZipFile) -> dict:
    """{bağlantı no: externalLink xml yolu} (workbook.xml sırasıyla)."""
    wbx = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    hedef = {}
    for m in re.finditer(r"<Relationship ([^>]*)/>", rels):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        hedef[a["Id"]] = a["Target"]
    return {i: "xl/" + hedef[rid] for i, rid in enumerate(re.findall(r'<externalReference r:id="([^"]+)"', wbx), 1)}


def _dis_onbellek_yaz(xml: str, deger) -> str:
    """Dış bağlantı önbelleğindeki hücreleri yeni kaynaktaki değerle günceller. deger(sayfa, hücre) → değer | KeyError."""
    adlar = [html.unescape(s) for s in re.findall(r'<sheetName val="([^"]*)"', xml)]

    def veri(m):
        sid = int(m.group(1))
        sayfa = adlar[sid] if sid < len(adlar) else None

        def hucre(cm):
            try:
                v = deger(sayfa, cm.group(1))
            except KeyError:
                return cm.group(0)
            if v is None or v == "":
                return cm.group(0)
            t, vx = _deger_xml(v)
            return f'<cell r="{cm.group(1)}"{t}>{vx}</cell>'
        return m.group(0)[:m.start(2) - m.start(0)] + re.sub(
            r'<cell r="([A-Z]+\d+)"[^>]*?(?:/>|>.*?</cell>)', hucre, m.group(2), flags=re.S) + "</sheetData>"
    return re.sub(r'<sheetData sheetId="(\d+)"[^>/]*>(.*?)</sheetData>', veri, xml, flags=re.S)


def yaz(kalip, hedef, sayfalar: dict, formuller: dict | None = None, baglanti_adlari: dict | None = None,
        baglanti_degerleri: dict | None = None, formul_metni=None) -> list:
    """sayfalar: {sayfa: {hücre: değer}}; formuller: {sayfa: {hücre: '' | formül}};
    baglanti_adlari: {no: yeni dosya adı}; baglanti_degerleri: {no: deger(sayfa, hücre)}.
    Döner: yazılamayan (sayfa, hücre) listesi."""
    formuller, baglanti_adlari, baglanti_degerleri = formuller or {}, baglanti_adlari or {}, baglanti_degerleri or {}
    yazilamayan = []
    with zipfile.ZipFile(kalip) as z, zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as out:
        yol = _sayfa_yollari(z)
        ters = {v: k for k, v in yol.items()}
        dis = _dis_yollari(z)
        dis_ters = {v: k for k, v in dis.items()}
        dis_rels = {v.replace("externalLinks/", "externalLinks/_rels/") + ".rels": k for k, v in dis.items()}
        for info in z.infolist():
            ad = info.filename
            veri = z.read(ad)
            if ad == "xl/calcChain.xml":
                continue
            if ad == "[Content_Types].xml":
                veri = re.sub(rb'<Override[^>]*calcChain[^>]*/>', b"", veri)
            elif ad == "xl/_rels/workbook.xml.rels":
                veri = re.sub(rb'<Relationship [^>]*calcChain[^>]*/>', b"", veri)
            elif ad in ters and (ters[ad] in sayfalar or ters[ad] in formuller):
                x, yz = sayfa_yaz(veri.decode(), sayfalar.get(ters[ad], {}), formuller.get(ters[ad], {}),
                                  (lambda r, _s=ters[ad]: formul_metni(_s, r)) if formul_metni else None)
                yazilamayan += [(ters[ad], r) for r in yz]
                veri = x.encode()
            elif ad in dis_ters and dis_ters[ad] in baglanti_degerleri:
                veri = _dis_onbellek_yaz(veri.decode(), baglanti_degerleri[dis_ters[ad]]).encode()
            elif ad in dis_rels and dis_rels[ad] in baglanti_adlari:
                yeni = urllib.parse.quote(baglanti_adlari[dis_rels[ad]])
                veri = re.sub(r'(Target=")([^"]*?)([^"/\\]*)(")', lambda m: m.group(1) + m.group(2) + yeni + m.group(4),
                              veri.decode()).encode()
            out.writestr(info, veri)
    return yazilamayan

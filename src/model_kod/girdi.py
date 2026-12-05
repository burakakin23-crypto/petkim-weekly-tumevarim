"""Python Motor A girdi bağlama: modelin dış bağlantı hücrelerine girdi dosyalarının değerleri.

Model, girdileri başka dosyalara bağlantı formülleriyle okur (='[n]Sayfa'!Hücre). Hangi n'nin hangi
dosya olduğu modelin kendi kaydından (xl/externalLinks) okunur; dosya adından değil, bağlantının
gösterdiği sayfaların girdi dosyasında bulunmasından eşlenir. Adres ezberlenmez.
"""
from __future__ import annotations

import html
import re
import zipfile
from collections import defaultdict

_TEK = re.compile(r"^=\+?'?\[(?P<n>\d+)\](?P<sh>(?:[^'!]|'')+)'?!\$?(?P<c>[A-Z]+)\$?(?P<r>\d+)$")


def dis_kitaplar(xlsx) -> dict[int, dict]:
    """n → {'hedef': dosya yolu, 'sayfalar': [sayfa adları]} (modelin externalReferences sırası)."""
    with zipfile.ZipFile(xlsx) as z:
        wb = z.read("xl/workbook.xml").decode("utf-8")
        rels = z.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        rid_hedef = dict(re.findall(r'Id="([^"]+)"[^>]*Target="([^"]+)"', rels))
        rid_hedef.update({a: b for b, a in re.findall(r'Target="([^"]+)"[^>]*Id="([^"]+)"', rels)})
        out = {}
        for i, rid in enumerate(re.findall(r'<externalReference r:id="([^"]+)"', wb), start=1):
            yol = "xl/" + rid_hedef[rid].lstrip("/").replace("xl/", "", 1)
            x = z.read(yol).decode("utf-8")
            r_yol = yol.replace("externalLinks/", "externalLinks/_rels/") + ".rels"
            hedef = ""
            if r_yol in z.namelist():
                m = re.search(r'Target="([^"]+)"', z.read(r_yol).decode("utf-8"))
                hedef = html.unescape(m.group(1)) if m else ""
            sayfalar = [html.unescape(s) for s in re.findall(r'<sheetName val="([^"]*)"', x)]
            out[i] = {"hedef": hedef, "sayfalar": sayfalar}
    return out


def baglantilar(sayfalar: dict) -> dict[int, list[tuple[str, str, str, str]]]:
    """n → [(model sayfası, model hücresi, kaynak sayfa, kaynak hücre)] – yalnız tek hücrelik bağlantılar."""
    out = defaultdict(list)
    for sh, cells in sayfalar.items():
        for ref, (f, _v) in cells.items():
            m = _TEK.match(f) if isinstance(f, str) else None
            if m:
                out[int(m.group("n"))].append((sh, ref, m.group("sh").replace("''", "'"), m.group("c") + m.group("r")))
    return dict(out)


def esle(kitaplar: dict[int, dict], dosya_sayfalari: dict[str, set[str]], bag: dict,
         haric: set[str] = frozenset()) -> dict[int, str]:
    """n → girdi dosyası: bağlantının okuduğu bütün sayfalar dosyada olmalı; tek aday şart.

    `haric`: aday sayılmayacak dosyalar (koşulan modelin kendisi – model kendi eski sürümüne bağlıysa
    o bağlantı girdi değildir, eşlenmez ve önbellek değeriyle kalır).
    """
    out = {}
    for n, items in bag.items():
        gerek = {s for _, _, s, _ in items}
        aday = [d for d, ss in dosya_sayfalari.items() if gerek <= ss and d not in haric]
        if len(aday) == 1:
            out[n] = aday[0]
    return out


def sabitler(bag: dict, eslesme: dict[int, str], degerler: dict[str, dict]) -> dict:
    """{(model sayfası, hücre): girdi değeri} – Hesapci(sabitle=…) için."""
    out = {}
    for n, dosya in eslesme.items():
        d = degerler[dosya]
        for sh, ref, ssh, sref in bag[n]:
            v = d.get(ssh, {}).get(sref)
            out[(sh, ref)] = float(v) if isinstance(v, int) and not isinstance(v, bool) else v   # Excel sayısı ondalıktır
    return out

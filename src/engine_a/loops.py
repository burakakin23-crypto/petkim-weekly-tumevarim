"""Modelin döngü kırma alanları: kopya alanı ↔ yapıştırma alanı çiftleri.

Modeldeki makro, hesaplanan değeri (kopya) elle değer tutan alana (yapıştırma) fark kalmayana
kadar yazar. Çiftler modelin kendi adlandırılmış alanlarından bulunur; adres ezberlenmez.
"""
from __future__ import annotations

import html
import re
import zipfile

_PAIR = re.compile(r"^(?P<stem>.+)_copy(?P<area>_area)?_(?P<scope>[a-z])$")


def defined_names(xlsx) -> dict[str, str]:
    with zipfile.ZipFile(xlsx) as z:
        xml = z.read("xl/workbook.xml").decode("utf-8")
    return {html.unescape(n): html.unescape(v)
            for n, v in re.findall(r'<definedName [^>]*?name="([^"]+)"[^>]*>([^<]*)</definedName>', xml)}


def loop_pairs(names, scope: str = "m") -> list[tuple[str, str]]:
    """(kopya adı, yapıştırma adı) çiftleri; yapıştırma adı olmayan kopya adı hatadır."""
    pairs = []
    for name in sorted(names):
        m = _PAIR.match(name)
        if not m or m.group("scope") != scope:
            continue
        paste = f"{m.group('stem')}_paste{m.group('area') or ''}_{scope}"
        if paste not in names:
            raise KeyError(f"kopya alanının yapıştırma karşılığı yok: {name}")
        pairs.append((name, paste))
    return pairs

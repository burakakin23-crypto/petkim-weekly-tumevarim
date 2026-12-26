"""Açık soruları (ACIK_SORULAR.md) koşu paketine Excel olarak yazar. Sorular rakamsızdır; cevap kolonu boş gelir."""
from __future__ import annotations

import re
from pathlib import Path

BASLIK = ("#", "Soru", "Kime", "İlgili input", "Açılış tarihi", "Cevap")


def oku(md_yolu) -> list[list[str]]:
    satirlar = []
    for l in Path(md_yolu).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|(.*)\|\s*$", l)
        if not m:
            continue
        h = [x.strip() for x in m.group(2).split("|")]
        if len(h) < 4:
            continue
        soru = " | ".join(h[:-3]) if len(h) > 4 else h[0]          # soru metninde dikey çizgi olabilir
        satirlar.append([int(m.group(1)), soru, h[-3], h[-2], h[-1]])
    return satirlar


def yaz(md_yolu, hedef) -> int:
    """Dönüş: yazılan soru sayısı. En yeni soru en üstte."""
    import openpyxl
    from openpyxl.styles import Alignment, Font
    satirlar = sorted(oku(md_yolu), key=lambda s: -s[0])
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Açık sorular"
    ws.append(list(BASLIK))
    for c in ws[1]:
        c.font = Font(bold=True)
    for s in satirlar:
        ws.append(s + [None])
    for col, w in zip("ABCDEF", (6, 110, 34, 30, 14, 50)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.save(hedef)
    return len(satirlar)

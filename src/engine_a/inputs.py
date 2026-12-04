"""Motor A girdi yazımı: modelin dış dosyadan okuduğu hücrelere o dosyanın güncel değerlerini yazar.

Model, girdi sayfalarında başka dosyalara bağlantı tutar. Hangi hücrenin hangi kaynak hücreyi
okuduğu modelin kendi bağlantı formüllerinden çıkarılır; adres ezberlenmez. Kaynak dosya adından
değil içeriğinden eşlenir: bağlantının gösterdiği sayfalar kaynak dosyada olmalıdır.
"""
from __future__ import annotations

import re
from collections import defaultdict

from ..common import BLOCKER, INFO, WARNING, Issue

# LibreOffice'in dış bağlantı yazımı: ='file:///…/kaynak.xlsx'#$'Sayfa adı'.A1  (tek hücre)
_LINK = re.compile(r"^=\+?'(?P<url>[^']+)'#\$?(?:'(?P<q>(?:[^']|'')+)'|(?P<u>[^'.]+))\.\$?(?P<col>[A-Z]+)\$?(?P<row>\d+)$")


def parse_link(formula: str):
    m = _LINK.match(formula or "")
    if not m:
        return None
    sheet = (m.group("q") or m.group("u")).replace("''", "'")
    return m.group("url"), sheet, f"{m.group('col')}{m.group('row')}"


def links_by_source(session, sheets) -> dict[str, list[tuple[str, int, int, str, str]]]:
    """Kaynak adresi → [(model sayfası, satır, sütun, kaynak sayfa, kaynak hücre)]."""
    out = defaultdict(list)
    for sheet in sheets:
        for r, row in enumerate(session.sheet_formulas(sheet)):
            for c, f in enumerate(row):
                if isinstance(f, str) and f.startswith("=") and "#" in f:
                    link = parse_link(f)
                    if link:
                        out[link[0]].append((sheet, r, c, link[1], link[2]))
    return dict(out)


def bind(session, source_values: dict, sheets) -> tuple[int, list[Issue]]:
    """source_values: {kaynak sayfa: {hücre: değer}}. Yazılan hücre sayısını ve bulguları döndürür."""
    issues: list[Issue] = []
    groups = links_by_source(session, sheets)
    matches = [url for url, items in groups.items() if {i[3] for i in items} <= set(source_values)]
    if not matches:
        return 0, [Issue(BLOCKER, "kaynak_eslesmedi", "modelin bağlantılarından hiçbiri bu kaynağın sayfalarını göstermiyor")]
    if len(matches) > 1:
        return 0, [Issue(BLOCKER, "kaynak_belirsiz", f"{len(matches)} ayrı bağlantı bu kaynağın sayfalarını gösteriyor; hangisi olduğu sorulur")]
    written = missing = 0
    by_sheet = defaultdict(list)
    for sheet, r, c, s_sheet, s_cell in groups[matches[0]]:
        v = source_values[s_sheet].get(s_cell)
        if v is None:
            v = 0.0                      # boş kaynak hücre bağlantıda sıfır okunur
            missing += 1
        by_sheet[sheet].append((r, c, v))
    for sheet, cells in by_sheet.items():
        session.set_cells(sheet, cells)
        written += len(cells)
    issues.append(Issue(INFO, "girdi_yazildi", f"{written} bağlantı hücresine kaynak dosyanın değeri yazıldı"))
    if missing:
        issues.append(Issue(INFO, "kaynak_bos", f"{missing} bağlantı boş kaynak hücreyi gösteriyor; sıfır yazıldı"))
    return written, issues


def read_values(xlsx) -> dict:
    """Kaynak dosyanın kayıtlı değerleri: {sayfa: {hücre: değer}} (sayı ve metin)."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    try:
        out = {}
        for ws in wb.worksheets:
            d = {}
            for row in ws.iter_rows():
                for cell in row:
                    v = cell.value
                    if v is not None and not isinstance(v, bool):
                        d[cell.coordinate] = float(v) if isinstance(v, (int, float)) else v
            out[ws.title] = d
        return out
    finally:
        wb.close()

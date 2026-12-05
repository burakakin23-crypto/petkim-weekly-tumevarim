"""Financial Results okuyucusu: gelir tablosu sayfasının formülleri, kayıtlı değerleri ve
dış bağlantı önbellekleri. Rakam basmaz.

Dış bağlantı önbelleği, result dosyasının kaydedildiği anda bağlı dosyalarda okuduğu değerdir.
"""
from __future__ import annotations

import datetime as dt
import html
import re
import urllib.parse
import zipfile
from dataclasses import dataclass, field

_REL = re.compile(r"<Relationship\b[^>]*>")


def _attr(tag: str, name: str) -> str | None:
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return html.unescape(m.group(1)) if m else None


@dataclass
class ResultFile:
    sheets: dict = field(default_factory=dict)        # {sayfa: {hücre: (formül | None, değer)}}
    externals: dict = field(default_factory=dict)     # {no: bağlı dosyanın adı}
    ext_values: dict = field(default_factory=dict)    # {(no, sayfa, hücre): değer}
    ext_sheets: dict = field(default_factory=dict)    # {no: [bağlı dosyanın sayfa adları]}


def _sheet_cells(xml: str, shared: list[str]) -> dict:
    """{hücre: (formül | None, değer)}. Paylaşılan formüller her hücre için açılır."""
    from openpyxl.formula.translate import Translator

    cells, masters, children = {}, {}, []
    for m in re.finditer(r'<c r="([A-Z]+\d+)"([^>]*?)(?:/>|>(.*?)</c>)', xml, re.S):
        ref, body = m.group(1), m.group(3) or ""
        ftag = re.search(r"<f\b([^>]*?)(?:/>|>([^<]*)</f>)", body)
        v = re.search(r"<v>([^<]*)</v>", body)
        t = _attr("<c " + m.group(2) + ">", "t") or "n"
        val = None
        if v:
            raw = html.unescape(v.group(1))
            if t == "s":
                val = shared[int(raw)]
            elif t in ("str", "e", "inlineStr"):
                val = raw
            elif t == "b":
                val = raw == "1"
            else:
                try:
                    val = float(raw)
                except ValueError:
                    val = raw
        if not v and t == "inlineStr":            # satır içi metin (<is><t>…</t></is>), <v> yok
            val = html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", body))) or None
        formula = None
        if ftag:
            attrs, text = ftag.group(1), html.unescape(ftag.group(2) or "")
            si = _attr("<f " + attrs + ">", "si")
            if _attr("<f " + attrs + ">", "t") == "shared" and si is not None:
                if text:
                    masters[si] = ("=" + text, ref)
                    formula = "=" + text
                else:
                    children.append((ref, si))
            elif text:
                formula = "=" + text
        cells[ref] = (formula, val)
    for ref, si in children:
        if si in masters:
            f, origin = masters[si]
            cells[ref] = (Translator(f, origin=origin).translate_formula(ref), cells[ref][1])
    return cells


def read(path, sheets: list[str]) -> ResultFile:
    out = ResultFile()
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        wbx = z.read("xl/workbook.xml").decode("utf-8")
        rels = {(_attr(t, "Id")): _attr(t, "Target") for t in _REL.findall(z.read("xl/_rels/workbook.xml.rels").decode("utf-8"))}
        shared = []
        if "xl/sharedStrings.xml" in names:
            sx = z.read("xl/sharedStrings.xml").decode("utf-8")
            shared = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", si)))
                      for si in re.findall(r"<si>(.*?)</si>", sx, re.S)]
        for tag in re.findall(r"<sheet\b[^>]*/>", wbx):
            name, rid = _attr(tag, "name"), _attr(tag, "r:id")
            if name in sheets:
                out.sheets[name] = _sheet_cells(z.read("xl/" + rels[rid].lstrip("/").removeprefix("xl/")).decode("utf-8"), shared)
        for n, rid in enumerate(re.findall(r'<externalReference r:id="([^"]+)"', wbx), 1):
            part = "xl/" + rels[rid].lstrip("/").removeprefix("xl/")
            rel_name = part.rsplit("/", 1)[0] + "/_rels/" + part.rsplit("/", 1)[1] + ".rels"
            target = ""
            if rel_name in names:
                t = _REL.findall(z.read(rel_name).decode("utf-8"))
                target = urllib.parse.unquote(_attr(t[0], "Target") or "") if t else ""
            out.externals[n] = target.replace("\\", "/").rsplit("/", 1)[-1]
            x = z.read(part).decode("utf-8")
            snames = [html.unescape(s) for s in re.findall(r'<sheetName val="([^"]*)"', x)]
            out.ext_sheets[n] = snames
            for sid, body in re.findall(r'<sheetData sheetId="(\d+)"(?:\s[^>]*?)?(?<!/)>(.*?)</sheetData>', x, re.S):
                for ref, v in re.findall(r'<cell r="([A-Z]+\d+)"[^>]*>\s*<v>([^<]*)</v>', body):
                    try:
                        out.ext_values[(n, snames[int(sid)], ref)] = float(v)
                    except ValueError:
                        pass
    return out


_EPOCH = dt.date(1900, 1, 1) - dt.timedelta(days=2)


def month_columns(cells: dict, year: int, month: int) -> list[str]:
    """Koşu ayının ilk gününü (tarih seri sayısı) taşıyan sütunlar."""
    target = float((dt.date(year, month, 1) - _EPOCH).days)
    return sorted({re.match(r"[A-Z]+", ref).group(0) for ref, (_, v) in cells.items() if v == target},
                  key=lambda c: (len(c), c))

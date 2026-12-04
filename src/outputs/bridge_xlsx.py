"""Köprünün rakamlı Excel çıktısı. Yalnız _runs/ altına yazılır; repoya girmez."""
from __future__ import annotations

from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

_B = Font(bold=True)
_H = PatternFill("solid", fgColor="DDDDDD")


def write(path, out: dict, run_name: str, notes: list[str] = ()) -> Path:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    def sheet(name, header, widths):
        ws = wb.create_sheet(name)
        ws.append(header)
        for c in ws[1]:
            c.font, c.fill = _B, _H
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
        ws.freeze_panes = "A2"
        return ws

    oz = sheet("Özet", ["Konu", "Değer"], [52, 22])
    st = out.get("steps", {})
    for label, key in [("1. Model EBITDA", "model_ebitda"), ("2. Motor A farkı", "motor_a_farki"),
                       ("3. Result satırlarına giren model tutarı", "result_satirlarindaki_model_tutari"),
                       ("   Result satırlarına taşınmayan model tutarı", "result_satirlarina_tasinmayan_model")]:
        oz.append([label, st.get(key)])
    for src, v in sorted(st.get("duzeltmeler", {}).items()):
        oz.append([f"4. Düzeltme – {src}", v])
    oz.append(["5. Result EBITDA", st.get("result_ebitda")])
    oz.append(["6. Açıklanamayan kalan", st.get("aciklanamayan_kalan")])
    for row in oz.iter_rows(min_row=2, min_col=2, max_col=2):
        for c in row:
            c.number_format = "#,##0.000"
    oz.append([])
    oz.append(["Koşu", run_name])
    for n in notes:
        oz.append(["Not", n])
        oz.cell(oz.max_row, 2).alignment = Alignment(wrap_text=True)

    ks = sheet("Köprü satırları", ["Result hücresi", "Satır", "Kaynak", "Formüldeki terim", "Değer"], [12, 34, 48, 64, 16])
    for l in out.get("lines", []):
        ks.append([l["ref"], l["label"], "", "satırın kayıtlı değeri", l["value"]])
        for c in ks[ks.max_row]:
            c.font = _B
        for t in l["terms"]:
            ks.append(["", "", t["source"], t["text"], t["value"]])
        ks.append(["", "", "", "satırda açıklanamayan", l["remainder"]])
    for row in ks.iter_rows(min_row=2, min_col=5, max_col=5):
        for c in row:
            c.number_format = "#,##0.000"

    bl = sheet("Bulgular", ["Sınıf", "Kod", "Açıklama", "Yer"], [10, 28, 80, 16])
    for i in out.get("issues", []):
        bl.append([i.severity, i.code, i.message, i.location or ""])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path

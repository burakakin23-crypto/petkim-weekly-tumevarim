"""Modelin .xlsb'sinden Motor A'nın okuyabileceği .xlsx kopyasını hazırlar: çeviri, ad geri yazımı, çeviride
kaybolan adların formüllere geri yazılması (xlsb.adlari_onar). Sonuç (yol, bulgular)."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from ..common import INFO, WARNING, Issue
from ..engine_a import xlsb


def hazirla(model_xlsb, hedef_klasor) -> tuple[Path, list[Issue]]:
    hedef_klasor = Path(hedef_klasor)
    hedef_klasor.mkdir(parents=True, exist_ok=True)
    yol, adlar = xlsb.to_xlsx(model_xlsb, hedef_klasor)
    onar, kalan = xlsb.adlari_onar(yol, model_xlsb)
    bul = [Issue(INFO, "model_hazir", f".xlsb çevrildi; {adlar} ad geri yazıldı; {onar} formülde kaybolan ad onarıldı")]
    if kalan:
        bul.append(Issue(WARNING, "model_ad_kaldi", f"{kalan} formülde ad onarılamadı (çoğu başlık metni)"))
    return yol, bul


if __name__ == "__main__":
    y, b = hazirla(sys.argv[1], sys.argv[2])
    for i in b:
        print(i.severity, i.code, i.message)
    print(y)


def dis_onbellek_degerleri(sayfalar: dict, model_xlsb) -> dict:
    """Formülünde dış başvuru olan hücrelerin özgün .xlsb'deki kayıtlı değerleri: {(sayfa, hücre): değer}.

    LibreOffice çevirisi bazı kopyalarda bu hücrelerin kayıtlı değerini sıfırlıyor; motor bu hücrelerde
    (girdisi pakette olmayan dış kitap) modelin kayıtlı değerini kullandığı için değer .xlsb'den okunur.
    """
    import re
    from openpyxl.utils import column_index_from_string
    from pyxlsb import open_workbook
    gerek = {}
    for sh, cells in sayfalar.items():
        for ref, (f, _v) in cells.items():
            if isinstance(f, str) and "[" in f:
                m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
                gerek.setdefault(sh, {})[(int(m.group(2)) - 1, column_index_from_string(m.group(1)) - 1)] = ref
    out = {}
    with open_workbook(str(model_xlsb)) as wb:
        for sh, hucreler in gerek.items():
            if sh not in wb.sheets:
                continue
            with wb.get_sheet(sh) as ws:
                for row in ws.rows(sparse=True):
                    for c in row:
                        ref = hucreler.get((c.r, c.c))
                        if ref is not None:
                            v = c.v
                            out[(sh, ref)] = float(v) if isinstance(v, int) and not isinstance(v, bool) else v
    return out


def onbellek_yaz(sayfalar: dict, model_xlsb) -> list[Issue]:
    d = dis_onbellek_degerleri(sayfalar, model_xlsb)
    n = 0
    for (sh, ref), v in d.items():
        f, eski = sayfalar[sh][ref]
        if eski != v:
            n += 1
        sayfalar[sh][ref] = (f, v)
    return [Issue(INFO, "model_dis_onbellek", f"dış başvurulu {len(d)} hücrenin kayıtlı değeri .xlsb'den alındı ({n} farklıydı)")]

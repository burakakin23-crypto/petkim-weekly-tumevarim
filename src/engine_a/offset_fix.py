"""Hesap motoru uyumu: negatif genişlikli OFFSET'i eşdeğeriyle yazar.

Excel, OFFSET(başv; satır; sütun; yükseklik; -G) biçimini sola doğru G sütunluk aralık olarak
okur; LibreOffice bunu hesaplamaz. Eşdeğeri: OFFSET(başv; satır; (sütun)-(G)+1; yükseklik; (G)).
Modelin kendisine dokunulmaz; yalnız hesap kopyası yazılır.
"""
from __future__ import annotations

import re
import zipfile


def _split_args(s: str) -> list[str]:
    out, depth, quote, cur = [], 0, False, ""
    for ch in s:
        if ch == '"':
            quote = not quote
        if not quote:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                out.append(cur)
                cur = ""
                continue
        cur += ch
    out.append(cur)
    return out


def rewrite_formula(f: str) -> tuple[str, int]:
    """Formüldeki (iç içe dahil) negatif genişlikli OFFSET'leri yeniden yazar; (yeni formül, adet)."""
    n, i, res = 0, 0, ""
    while True:
        j = f.find("OFFSET(", i)
        if j < 0:
            return res + f[i:], n
        k, depth, quote = j + 7, 1, False
        while k < len(f) and depth > 0:
            ch = f[k]
            if ch == '"':
                quote = not quote
            elif not quote and ch == "(":
                depth += 1
            elif not quote and ch == ")":
                depth -= 1
            k += 1
        if depth:                      # kapanmayan parantez: dokunma
            return res + f[i:], n
        inner, m = rewrite_formula(f[j + 7:k - 1])
        n += m
        args = _split_args(inner)
        if len(args) == 5 and args[4].strip().startswith("-"):
            width = args[4].strip()[1:]
            col = args[2].strip() or "0"
            args[2], args[4] = f"({col})-({width})+1", f"({width})"
            n += 1
        res += f[i:j] + "OFFSET(" + ",".join(args) + ")"
        i = k


_F = re.compile(r"(<f[^>/]*>)([^<]*OFFSET\([^<]*)</f>")


def patch_workbook(src, dst) -> int:
    """src (.xlsx) dosyasının hesap kopyasını dst'ye yazar; yeniden yazılan OFFSET sayısını döndürür."""
    total = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("xl/worksheets/sheet"):
                count = [0]

                def rep(m):
                    g, n = rewrite_formula(m.group(2))
                    count[0] += n
                    return m.group(1) + g + "</f>"

                data = _F.sub(rep, data.decode("utf-8")).encode("utf-8")
                total += count[0]
            zout.writestr(item, data)
    return total

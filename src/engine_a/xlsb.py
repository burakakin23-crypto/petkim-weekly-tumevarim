"""Ana modelin .xlsb dosyasını Motor A'nın hesaplayabileceği .xlsx kopyasına çevirir.

Hesap motoru .xlsb'yi çevirirken adlandırılmış alanların tanımını boş bırakıyor; Motor A bu adlarla
(tolerans, döngü kopya/yapıştırma alanları, kontrol hücreleri) çalışır. Adlar özgün dosyanın ham
kayıtlarından (workbook.bin) okunur ve kopyaya geri yazılır. Modelin kendisine dokunulmaz.
"""
from __future__ import annotations

import html
import re
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from openpyxl.utils import get_column_letter


def _records(b: bytes):
    i = 0
    while i < len(b):
        t = b[i]
        i += 1
        if t & 0x80:
            t = (t & 0x7F) | ((b[i] & 0x7F) << 7)
            i += 1
        ln, sh = 0, 0
        while True:
            x = b[i]
            i += 1
            ln |= (x & 0x7F) << sh
            sh += 7
            if not x & 0x80:
                break
        yield t, b[i:i + ln]
        i += ln


def _wstr(d: bytes, o: int) -> tuple[str, int]:
    n = struct.unpack_from("<I", d, o)[0]
    return d[o + 4:o + 4 + 2 * n].decode("utf-16le"), o + 4 + 2 * n


def _quote(sheet: str) -> str:
    return "'" + sheet.replace("'", "''") + "'"


def _formula(f: bytes, sheets: list[str], xti: list[tuple]) -> str | None:
    """Ad tanımının tek parçalı biçimlerini metne çevirir; tanınmayan biçim için None."""
    if not f:
        return None
    ptg = f[0]
    if ptg in (0x3A, 0x5A, 0x7A) and len(f) >= 9:            # ptgRef3d
        ix, r, c = struct.unpack_from("<HIH", f, 1)
        s = xti[ix][1]
        if s < 0:
            return None
        return f"{_quote(sheets[s])}!${get_column_letter((c & 0x3FFF) + 1)}${r + 1}"
    if ptg in (0x3B, 0x5B, 0x7B) and len(f) >= 15:           # ptgArea3d
        ix, r1, r2, c1, c2 = struct.unpack_from("<HIIHH", f, 1)
        s = xti[ix][1]
        if s < 0:
            return None
        a = f"${get_column_letter((c1 & 0x3FFF) + 1)}${r1 + 1}"
        b = f"${get_column_letter((c2 & 0x3FFF) + 1)}${r2 + 1}"
        return f"{_quote(sheets[s])}!{a}:{b}"
    if ptg == 0x1F and len(f) >= 9:                           # ptgNum
        v = struct.unpack_from("<d", f, 1)[0]
        return repr(int(v)) if v == int(v) else repr(v)
    if ptg == 0x1E and len(f) >= 3:                           # ptgInt
        return str(struct.unpack_from("<H", f, 1)[0])
    return None


def binary_names(xlsb) -> dict[str, str]:
    """Özgün .xlsb'deki çalışma kitabı düzeyi adlar ve metin tanımları (çözülebilenler)."""
    with zipfile.ZipFile(xlsb) as z:
        w = z.read("xl/workbook.bin")
    sheets, xti, raw = [], [], []
    for t, d in _records(w):
        if t == 156:                                          # BrtBundleSh
            o = 8
            if struct.unpack_from("<I", d, o)[0] == 0xFFFFFFFF:
                o += 4
            else:
                _, o = _wstr(d, o)
            name, _ = _wstr(d, o)
            sheets.append(name)
        elif t == 362:                                        # BrtExternSheet
            n = struct.unpack_from("<I", d, 0)[0]
            xti = [struct.unpack_from("<Iii", d, 4 + 12 * k) for k in range(n)]
        elif t == 39:                                         # BrtName
            itab = struct.unpack_from("<I", d, 5)[0]
            name, o = _wstr(d, 9)
            cce = struct.unpack_from("<I", d, o)[0]
            raw.append((name, itab, d[o + 4:o + 4 + cce]))
    out = {}
    for name, itab, f in raw:
        if itab != 0xFFFFFFFF:                               # sayfa düzeyi ad: alınmaz
            continue
        text = _formula(f, sheets, xti)
        if text is not None:
            out[name] = text
    return out


_DN = re.compile(r'(<definedName\b[^>]*?\bname="([^"]+)"[^>]*?)(?:/>|>([^<]*)</definedName>)')


def restore_names(xlsx, names: dict[str, str]) -> int:
    """Kopyadaki boş ad tanımlarını doldurur; doldurulan ad sayısını döndürür."""
    xlsx = Path(xlsx)
    tmp = xlsx.with_suffix(".tmp.xlsx")
    count = [0]
    with zipfile.ZipFile(xlsx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "xl/workbook.xml":
                def rep(m):
                    head, name, body = m.group(1), html.unescape(m.group(2)), m.group(3)
                    if (body or "").strip() or name not in names or "localSheetId" in head:
                        return m.group(0)       # dolu ya da sayfa düzeyi ad: dokunulmaz
                    count[0] += 1
                    return f"{head}>{html.escape(names[name], quote=False)}</definedName>"
                data = _DN.sub(rep, data.decode("utf-8")).encode("utf-8")
            zout.writestr(item, data)
    tmp.replace(xlsx)
    return count[0]


def to_xlsx(xlsb, out_dir) -> tuple[Path, int]:
    """.xlsb → .xlsx (yeniden hesaplamadan) ve adların geri yazılması. (kopya yolu, ad sayısı)."""
    if shutil.which("soffice") is None:
        raise RuntimeError("hesap motoru (soffice) bulunamadı")
    xlsb, out_dir = Path(xlsb), Path(out_dir)
    profile = tempfile.mkdtemp(prefix="lo_cevirme_")
    try:
        subprocess.run(["soffice", "--headless", "--norestore", f"-env:UserInstallation=file://{profile}",
                        "--convert-to", "xlsx", "--outdir", str(out_dir), str(xlsb)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3600)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    out = out_dir / (xlsb.stem + ".xlsx")
    if not out.exists():
        raise RuntimeError("çeviri dosya üretmedi")
    return out, restore_names(out, binary_names(xlsb))


def broken_formulas(xlsx) -> int:
    """Çeviride adı kaybolmuş (#NAME? yazılmış) formül sayısı."""
    n = 0
    with zipfile.ZipFile(xlsx) as z:
        for name in z.namelist():
            if name.startswith("xl/worksheets/sheet"):
                n += len(re.findall(r"<f[^>]*>[^<]*#NAME\?[^<]*</f>", z.read(name).decode("utf-8")))
    return n

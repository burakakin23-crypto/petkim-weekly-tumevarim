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


# --- Çeviride kaybolan adların onarımı -------------------------------------------------------------------
# LibreOffice çevirisi bazı kitap düzeyi adları formülde "#NAME?" olarak yazıyor. Özgün .xlsb'deki formül
# kaydında ad, ptgName belirteciyle (ad tablosundaki sıra) durur. Belirteçler RPN sırasında olduğundan
# işlenenler soldan sağa sırayı korur: hücredeki k'ıncı "#NAME?", k'ıncı ptgName'dir. Ad, tanımının
# başvurusuyla (ör. 'Controls'!$F$27) yazılır. Ad sayısı "#NAME?" sayısını tutmayan hücreye dokunulmaz.

_PTG_BOYUT = {0x01: 5, 0x02: 7, 0x15: 1, 0x16: 1, 0x1C: 2, 0x1D: 2, 0x1E: 3, 0x1F: 9}
for _b in range(0x03, 0x15):
    _PTG_BOYUT[_b] = 1
for _taban, _boyut in ((0x20, 15), (0x21, 3), (0x22, 4), (0x23, 5), (0x24, 7), (0x25, 13), (0x26, 7), (0x27, 7),
                       (0x28, 7), (0x29, 3), (0x2A, 7), (0x2B, 13), (0x2C, 7), (0x2D, 13), (0x39, 7), (0x3A, 9),
                       (0x3B, 15), (0x3C, 9), (0x3D, 15)):
    for _s in (0, 0x20, 0x40):
        _PTG_BOYUT[_taban + _s] = _boyut


def _ad_belirtecleri(rgce: bytes) -> list[int] | None:
    """rgce'deki ptgName sıra numaraları (1 tabanlı); çözülemeyen belirteçte None."""
    out, i = [], 0
    while i < len(rgce):
        p = rgce[i]
        if p == 0x17:                                         # ptgStr
            n = struct.unpack_from("<H", rgce, i + 1)[0]
            i += 3 + 2 * n
            continue
        if p == 0x19:                                         # ptgAttr
            tip = rgce[i + 1]
            if tip & 0x04:                                    # attrChoose
                n = struct.unpack_from("<H", rgce, i + 2)[0]
                i += 4 + 2 * (n + 1)
            else:
                i += 4
            continue
        if p in (0x23, 0x43, 0x63):
            out.append(struct.unpack_from("<I", rgce, i + 1)[0])
        b = _PTG_BOYUT.get(p)
        if b is None:
            return None
        i += b
    return out


def _sayfa_kayitlari(z, wb_bin):
    sheets, xti, adlar, rid = [], [], [], {}
    for t, d in _records(wb_bin):
        if t == 156:
            o = 8
            if struct.unpack_from("<I", d, o)[0] == 0xFFFFFFFF:
                o += 4
                r = None
            else:
                r, o = _wstr(d, o)
            name, _ = _wstr(d, o)
            sheets.append(name)
            rid[name] = r
        elif t == 362:
            n = struct.unpack_from("<I", d, 0)[0]
            xti = [struct.unpack_from("<Iii", d, 4 + 12 * k) for k in range(n)]
        elif t == 39:
            itab = struct.unpack_from("<I", d, 5)[0]
            name, o = _wstr(d, 9)
            cce = struct.unpack_from("<I", d, o)[0]
            adlar.append((name, itab, d[o + 4:o + 4 + cce]))
    return sheets, xti, adlar, rid


def ad_haritasi(xlsb) -> dict[tuple[str, str], list[str]]:
    """{(sayfa, hücre): [adın başvuru metni, ...]} – yalnız ad kullanan formül hücreleri."""
    out = {}
    with zipfile.ZipFile(xlsb) as z:
        sheets, xti, adlar, rid = _sayfa_kayitlari(z, z.read("xl/workbook.bin"))
        rels = z.read("xl/_rels/workbook.bin.rels").decode("utf-8", "ignore")
        hedef = {}
        for t in re.findall(r"<Relationship [^>]*>", rels):
            i, g = re.search(r'Id="([^"]+)"', t), re.search(r'Target="([^"]+)"', t)
            if i and g:
                hedef[i.group(1)] = g.group(1)
        # sayfa düzeyi adlar da başvuru olarak yazılabilir (tanımı tek hücre ya da aralık)
        metin = [_formula(f, sheets, xti) for _n, _itab, f in adlar]
        for sh in sheets:
            t_ = hedef.get(rid.get(sh))
            if not t_:
                continue
            b = z.read("xl/" + t_.lstrip("/").removeprefix("xl/"))
            row = None
            for t, d in _records(b):
                if t == 0:
                    row = struct.unpack_from("<I", d, 0)[0]
                    continue
                if t in (8, 9, 10, 11):
                    col = struct.unpack_from("<I", d, 0)[0]
                    o = 18 if t == 9 else (8 + 4 + 2 * struct.unpack_from("<I", d, 8)[0] + 2 if t == 8 else 11)
                    r0, c0 = row, col
                elif t == 426:                                # BrtArrFmla: rfx + flags + formül
                    r0, _r1, c0, _c1 = struct.unpack_from("<IIII", d, 0)
                    o = 17
                elif t == 427:                                # BrtShrFmla: rfx + formül (aralığın bütün hücreleri)
                    r0, r1, c0, c1 = struct.unpack_from("<IIII", d, 0)
                    cce = struct.unpack_from("<I", d, 16)[0]
                    rgce = d[20:20 + cce]
                    idx = _ad_belirtecleri(rgce) if any(x in rgce for x in (b"\x23", b"\x43", b"\x63")) else None
                    if idx:
                        adl = [(metin[k - 1] if 0 < k <= len(metin) else None) for k in idx]
                        for rr in range(r0, r1 + 1):
                            for cc in range(c0, c1 + 1):
                                out.setdefault((sh, f"{get_column_letter(cc + 1)}{rr + 1}"), adl)
                    continue
                else:
                    continue
                cce = struct.unpack_from("<I", d, o)[0]
                rgce = d[o + 4:o + 4 + cce]
                if not any(x in rgce for x in (b"\x23", b"\x43", b"\x63")):
                    continue
                idx = _ad_belirtecleri(rgce)
                if not idx:
                    continue
                out[(sh, f"{get_column_letter(c0 + 1)}{r0 + 1}")] = [
                    (metin[k - 1] if 0 < k <= len(metin) else None) for k in idx]
    return out


def adlari_onar(xlsx, xlsb) -> tuple[int, int]:
    """xlsx'teki '#NAME?' formüllerini özgün .xlsb'deki adlarla onarır (dosya yerinde yazılır).
    (onarılan hücre, onarılamayan hücre)."""
    harita = ad_haritasi(xlsb)
    xlsx = Path(xlsx)
    tmp = xlsx.with_suffix(".onarim.xlsx")
    onar = kalan = 0
    with zipfile.ZipFile(xlsx) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        wb = zin.read("xl/workbook.xml").decode("utf-8")
        rels = zin.read("xl/_rels/workbook.xml.rels").decode("utf-8")
        hedef = {}
        for t in re.findall(r"<Relationship [^>]*>", rels):
            i, g = re.search(r'Id="([^"]+)"', t), re.search(r'Target="([^"]+)"', t)
            if i and g:
                hedef[i.group(1)] = g.group(1)
        dosya_sayfa = {"xl/" + hedef[r].lstrip("/").removeprefix("xl/"): html.unescape(a)
                       for a, r in re.findall(r'<sheet\b[^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wb)}
        for item in zin.infolist():
            data = zin.read(item.filename)
            sh = dosya_sayfa.get(item.filename)
            if sh is not None and b"#NAME?" in data:
                x = data.decode("utf-8")

                def degis(m):
                    nonlocal onar, kalan
                    f = m.group(3)
                    if "#NAME?" not in f:
                        return m.group(0)
                    adl = harita.get((sh, m.group(1)))
                    n = f.count("#NAME?")
                    if adl and len(adl) != n:
                        # yeni işlevler (_xlfn.MAXIFS gibi) .xlsb'de ad olarak durur ve metinde zaten yazılıdır;
                        # tanımı başvuru olmayan bu adlar düşülünce sayı tutuyorsa onlar kullanılır
                        adl = [a for a in adl if a is not None]
                    if not adl or len(adl) != n or any(a is None for a in adl):
                        kalan += 1
                        return m.group(0)
                    parca = f.split("#NAME?")
                    yeni = parca[0] + "".join(html.escape(a, quote=False) + p for a, p in zip(adl, parca[1:]))
                    onar += 1
                    return m.group(0).replace(m.group(2) + f + "</f>", m.group(2) + yeni + "</f>", 1)
                x = re.sub(r'<c r="([A-Z]+\d+)"[^>]*?>(<f\b[^>]*>)([^<]*)</f>', degis, x)
                data = x.encode("utf-8")
            zout.writestr(item, data)
    tmp.replace(xlsx)
    return onar, kalan

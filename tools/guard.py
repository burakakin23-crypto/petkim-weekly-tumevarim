#!/usr/bin/env python3
"""Commit öncesi veri koruması: gerçek dosya ve gerçek rakam repoya girmesin.

Komutlar
  python3 tools/guard.py index [KLASÖR ...]  gerçek dosyalardan yerel rakam indeksi kurar
  python3 tools/guard.py check [--all] [YOL ...]  staged (ya da verilen) dosyaları tarar
  python3 tools/guard.py check-msg DOSYA     commit mesajını tarar
  python3 tools/guard.py install             pre-commit ve commit-msg kancalarını kurar

Engellenenler (hepsi Blocker)
  1. Veri klasörlerinin (_inputs, _runs, _staging) altındaki her dosya.
  2. Excel, arşiv ve veri dosyaları; uzantıdan ve dosya imzasından tanınır.
  3. Metin olarak okunamayan (taranamayan) ikili dosyalar.
  4. İndeksteki gerçek bir değerle aynı olan, onun yuvarlanmışı ya da ölçeklenmişi
     (bin, milyon, milyar, yüzde) olan rakamlar.
  5. Veri klasöründe dosya varken indeksin eksik, eski ya da okunamayan dosyalı olması.

İndeks yalnız yerelde, gitignore altındaki _staging/guard_index.json dosyasında durur.

Bilinen sınırlar
  - Anlamlı hane sayısı eşiğin altındaki rakamlar taranmaz (varsayılan: aynı ölçekte 4,
    ölçekli eşleşmede 5). Bu kadar kısa bir rakam, gerçek değerden ayırt edilemez.
  - Yıl gibi görünen tam sayılar (1900-2100) ve tarih/saat kalıpları taranmaz.
  - Boşlukla gruplanmış binlikler (1 234 567) tek rakam olarak okunmaz.
  - Görsel içindeki rakam okunamaz; bu yüzden ikili dosyalar toptan engellenir.
  - Kancalar `git commit --no-verify` ile atlanabilir; bu kullanılmaz.
"""
from __future__ import annotations

import argparse
import bisect
import json
import math
import re
import subprocess
import sys
import zipfile
from decimal import Decimal, InvalidOperation
from io import BytesIO
from pathlib import Path

DATA_DIRS = ("_inputs", "_runs", "_staging")
INDEX_REL = "_staging/guard_index.json"
ALLOW_REL = "tools/guard_allow.txt"

FORBIDDEN_EXT = {
    ".xlsx", ".xlsm", ".xlsb", ".xls", ".xltx", ".xltm", ".ods", ".csv", ".tsv",
    ".parquet", ".feather", ".pkl", ".zip", ".7z", ".rar", ".gz", ".tgz", ".tar",
    ".pbix", ".accdb", ".mdb", ".docx", ".pptx", ".pdf", ".msg",
}
MAGIC = [
    (b"PK\x03\x04", "zip / Office dosyası"),
    (b"\xd0\xcf\x11\xe0", "eski Office dosyası (xls/doc) ya da şifreli Office dosyası"),
    (b"PAR1", "parquet"),
    (b"Rar!", "rar arşivi"),
    (b"7z\xbc\xaf\x27\x1c", "7z arşivi"),
    (b"\x1f\x8b", "gzip arşivi"),
    (b"%PDF", "pdf"),
]
# Gerçek değer / ölçek = metindeki rakam. 1e-2 yüzde gösterimi içindir.
SCALES = (1.0, 1e3, 1e6, 1e9, 1e-2, 1e-3, 1e-6)
# Arşiv içinde hücre verisi taşımayan üyeler; indekslenmeden atlanır.
SKIP_MEMBER_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".emf", ".wmf", ".tif", ".tiff",
                   ".ttf", ".otf", ".ico", ".svg"}
SKIP_MEMBER_NAME = re.compile(r"(vbaProject\.bin|printerSettings\d*\.bin|customProperty\d*\.bin)$")

DATE_RE = re.compile(
    r"\b\d{4}-\d{2}(?:-\d{2})?\b|\b\d{1,2}[./]\d{1,2}[./]\d{4}\b|\b\d{1,2}:\d{2}(?::\d{2})?\b"
)
NUM_RE = re.compile(
    r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(?:[eE]([-+]?\d{1,3}))?(?!\w)"
)
FORMULA_NUM_RE = re.compile(r"(?<![\w.$:!'\]])(\d+(?:\.\d+)?(?:[eE][-+]?\d{1,3})?)(?![\w.:!$(\[])")
CELL_RE = re.compile(r"<(c|cell)((?:\s[^>]*?)?)(?<!/)>(.*?)</\1>", re.S)
V_RE = re.compile(r"<v>([^<]*)</v>")
F_RE = re.compile(r"<f[^>]*>([^<]*)</f>")
T_ATTR_RE = re.compile(r'\bt="([^"]*)"')
TAG_RE = re.compile(r"<[^>]+>")
PIVOT_N_RE = re.compile(r'<n\b[^>]*\bv="([^"]+)"')


# ---------------------------------------------------------------- rakam okuma

def interpretations(token: str, exp: str | None) -> list[Decimal]:
    """Bir rakam metninin olası değerleri (TR ve EN yazımı ayırt edilemiyorsa ikisi de)."""
    seps = [ch for ch in token if ch in ".,"]
    forms: list[str] = []
    if not seps:
        forms.append(token)
    elif "." in seps and "," in seps:
        dec = seps[-1]
        other = "," if dec == "." else "."
        forms.append(token.replace(other, "").replace(dec, "."))
    elif len(seps) > 1:
        forms.append(token.replace(seps[0], ""))
    else:
        left, right = token.split(seps[0])
        forms.append(f"{left}.{right}")
        if len(right) == 3 and 1 <= len(left) <= 3 and left != "0":
            forms.append(left + right)
    out = []
    for form in forms:
        try:
            out.append(Decimal(form + (f"e{exp}" if exp else "")))
        except InvalidOperation:
            pass
    return out


def precision(d: Decimal) -> tuple[int, int]:
    """(anlamlı hane sayısı, son anlamlı hanenin 10 üssü)."""
    _, digits, exp = d.as_tuple()
    digits = list(digits)
    if exp >= 0:
        while len(digits) > 1 and digits[-1] == 0:
            digits.pop()
            exp += 1
    if not any(digits):
        return 0, exp
    return len(digits), exp


def tokens(text: str):
    """(satır no, ham metin, olası değerler) üretir; tarih ve saat kalıpları atlanır."""
    for line_no, line in enumerate(text.splitlines(), 1):
        line = DATE_RE.sub(lambda m: " " * len(m.group()), line)
        for m in NUM_RE.finditer(line):
            vals = interpretations(m.group(1), m.group(2))
            if vals:
                yield line_no, m.group(0), vals


def worth_indexing(x: float) -> bool:
    """Parmak izi taşımayan değerleri (0, kısa sabitler, yıllar) indeks dışında tutar."""
    x = abs(x)
    if not math.isfinite(x) or x == 0:
        return False
    if x == int(x) and 1900 <= x <= 2100:
        return False
    return precision(Decimal(f"{x:.12g}"))[0] >= 3


# ---------------------------------------------------------------- indeks kurma

def add_text(text: str, out: list[float]) -> None:
    for _, _, vals in tokens(text):
        out.extend(float(v) for v in vals)


def add_cells(xml: str, out: list[float]) -> None:
    """Çalışma sayfası ve dış bağlantı önbelleği XML'inden sayısal hücreler ve formül sabitleri."""
    for m in CELL_RE.finditer(xml):
        t = T_ATTR_RE.search(m.group(2) or "")
        kind = t.group(1) if t else "n"
        body = m.group(3)
        if kind == "n":
            for v in V_RE.findall(body):
                try:
                    out.append(float(v))
                except ValueError:
                    pass
        elif kind in ("str", "inlineStr"):
            add_text(TAG_RE.sub(" ", body), out)
        for formula in F_RE.findall(body):
            for lit in FORMULA_NUM_RE.findall(formula):
                out.append(float(lit))


def decode(data: bytes) -> str | None:
    if b"\x00" in data[:4000] and not data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return None
    for enc in ("utf-8-sig", "utf-16", "cp1254"):
        try:
            return data.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return None


def extract(name: str, data: bytes, out: list[float], bad: list[str], skipped: list[str]) -> None:
    """Bir dosyanın (ya da arşiv üyesinin) içindeki rakamları toplar; okunamayanı bad'e yazar."""
    suffix = Path(name).suffix.lower()
    if suffix in SKIP_MEMBER_EXT or SKIP_MEMBER_NAME.search(name):
        skipped.append(name)
        return
    if data[:4] == b"PK\x03\x04" and suffix == ".xlsb":
        extract_xlsb(name, data, out, bad)
        return
    if data[:4] == b"PK\x03\x04":
        try:
            with zipfile.ZipFile(BytesIO(data)) as zf:
                for info in zf.infolist():
                    if info.is_dir():
                        continue
                    member = f"{name}!{info.filename}"
                    try:
                        mdata = zf.read(info)
                    except RuntimeError:  # şifreli üye
                        bad.append(member + " (şifreli)")
                        continue
                    low = info.filename.lower()
                    if low.endswith(".xml") and ("/worksheets/" in low or "/externallinks/" in low):
                        add_cells(mdata.decode("utf-8", "replace"), out)
                    elif low.endswith((".xml", ".rels", ".vml")):
                        xml = mdata.decode("utf-8", "replace")
                        for v in PIVOT_N_RE.findall(xml):
                            try:
                                out.append(float(v))
                            except ValueError:
                                pass
                        add_text(TAG_RE.sub(" ", xml), out)
                    else:
                        extract(member, mdata, out, bad, skipped)
        except zipfile.BadZipFile:
            bad.append(name + " (bozuk arşiv)")
        return
    if data[:4] == b"\xd0\xcf\x11\xe0":
        try:
            import xlrd  # yalnız eski .xls için gerekir
            book = xlrd.open_workbook(file_contents=data)
            for sheet in book.sheets():
                for row in range(sheet.nrows):
                    for cell in sheet.row(row):
                        if cell.ctype == xlrd.XL_CELL_NUMBER:
                            out.append(float(cell.value))
                        elif cell.ctype == xlrd.XL_CELL_TEXT:
                            add_text(str(cell.value), out)
        except Exception as exc:  # xlrd yok, şifreli ya da xls değil
            bad.append(f"{name} (eski Office biçimi okunamadı: {type(exc).__name__})")
        return
    if data[:4] == b"%PDF":
        try:
            res = subprocess.run(["pdftotext", "-layout", "-", "-"], input=data,
                                 capture_output=True, check=True)
            add_text(res.stdout.decode("utf-8", "replace"), out)
        except (OSError, subprocess.CalledProcessError):
            bad.append(name + " (pdf okunamadı)")
        return
    text = decode(data)
    if text is None:
        bad.append(name + " (ikili biçim okunamadı)")
        return
    add_text(text, out)


def extract_xlsb(name: str, data: bytes, out: list[float], bad: list[str]) -> None:
    """İkili Excel: hücre değerleri pyxlsb ile okunur. Formül içi sabitler ve dış bağlantı
    önbelleği bu biçimde okunamaz; onlar için xlsx'e çevrilmiş kopya _staging/ altına konur."""
    import tempfile
    try:
        from pyxlsb import open_workbook
    except ImportError:
        bad.append(name + " (xlsb için pyxlsb kurulu değil)")
        return
    with tempfile.NamedTemporaryFile(suffix=".xlsb") as tmp:
        tmp.write(data)
        tmp.flush()
        try:
            with open_workbook(tmp.name) as wb:
                for sheet in wb.sheets:
                    with wb.get_sheet(sheet) as sh:
                        for row in sh.rows(sparse=True):
                            for cell in row:
                                if isinstance(cell.v, bool) or cell.v is None:
                                    continue
                                if isinstance(cell.v, (int, float)):
                                    out.append(float(cell.v))
                                elif isinstance(cell.v, str) and any(ch.isdigit() for ch in cell.v):
                                    add_text(cell.v, out)
        except Exception as exc:
            bad.append(f"{name} (xlsb okunamadı: {type(exc).__name__})")


def data_files(root: Path, dirs: list[str]) -> list[Path]:
    index_path = (root / INDEX_REL).resolve()
    files = []
    for d in dirs:
        base = (root / d) if not Path(d).is_absolute() else Path(d)
        if base.is_dir():
            files += [p for p in sorted(base.rglob("*"))
                      if p.is_file() and p.resolve() != index_path and not p.name.startswith("~$")]
    return files


def manifest(files: list[Path]) -> list[list]:
    return [[str(p), p.stat().st_size, p.stat().st_mtime_ns] for p in files]


def cmd_index(args, root: Path) -> int:
    dirs = list(DATA_DIRS) + [str(Path(d).resolve()) for d in args.dirs]
    files = data_files(root, dirs)
    values: list[float] = []
    bad: list[str] = []
    skipped: list[str] = []
    for p in files:
        before = len(values)
        extract(p.name, p.read_bytes(), values, bad, skipped)
        print(f"  {p.name}: {len(values) - before} rakam")
    kept = sorted({float(f"{abs(v):.12g}") for v in values if worth_indexing(v)})
    index_path = root / INDEX_REL
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps({
        "dirs": dirs, "manifest": manifest(files), "unreadable": bad,
        "accepted_unreadable": bool(args.accept_unreadable), "values": kept,
    }))
    print(f"İndeks: {len(files)} dosya, {len(kept)} ayrı değer, {len(skipped)} üye atlandı (görsel/makro).")
    if bad:
        print(f"BLOCKER: {len(bad)} içerik okunamadı; rakamları indekste yok:")
        for b in bad:
            print(f"  - {b}")
        if not args.accept_unreadable:
            print("Okunabilir hale getir ya da bilerek kabul için --accept-unreadable ile yeniden kur.")
            return 2
    return 0


# ---------------------------------------------------------------- tarama

def load_index(root: Path) -> tuple[list[float] | None, list[str]]:
    """(değerler ya da None, Blocker mesajları)."""
    index_path = root / INDEX_REL
    if not index_path.exists():
        if data_files(root, list(DATA_DIRS)):
            return None, ["Veri klasöründe dosya var ama rakam indeksi yok. Önce: python3 tools/guard.py index"]
        return None, []
    idx = json.loads(index_path.read_text())
    problems = []
    if manifest(data_files(root, idx["dirs"])) != idx["manifest"]:
        problems.append("Rakam indeksi eski (veri klasörü değişmiş). Önce: python3 tools/guard.py index")
    if idx["unreadable"] and not idx.get("accepted_unreadable"):
        problems.append(f"İndekste okunamayan {len(idx['unreadable'])} içerik var; rakamları taranamıyor.")
    return idx["values"], problems


def load_allow(root: Path) -> set[Decimal]:
    allowed: set[Decimal] = set()
    path = root / ALLOW_REL
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            for _, _, vals in tokens(line.split("#", 1)[0]):
                allowed.update(v.normalize() for v in vals)
    return allowed


def match(c: Decimal, values: list[float], min_sig: int, min_sig_scaled: int) -> float | None:
    """Rakam, indeksteki bir değerin kendisi ya da yuvarlanmışıysa eşleşen ölçeği döndürür."""
    sig, p = precision(c)
    if sig < min(min_sig, min_sig_scaled):
        return None
    if c == c.to_integral_value() and c.as_tuple().exponent >= 0 and 1900 <= c <= 2100:
        return None  # yıl gibi görünen tam sayı (belgelenmiş sınır)
    cf, half = float(abs(c)), 0.5 * 10.0 ** p
    for scale in SCALES:
        if sig < (min_sig if scale == 1.0 else min_sig_scaled):
            continue
        lo, hi = (cf - half) * scale, (cf + half) * scale
        eps = cf * scale * 1e-12
        i = bisect.bisect_left(values, lo - eps)
        if i < len(values) and values[i] <= hi + eps:
            return scale
    return None


def mask(raw: str) -> str:
    return raw[0] + re.sub(r"\d", "#", raw[1:])


def scan_text(label: str, text: str, values, allowed, args, findings: list[str]) -> None:
    hits = 0
    for line_no, raw, vals in tokens(text):
        if any(v.normalize() in allowed for v in vals):
            continue
        scale = next((s for v in vals if (s := match(v, values, args.min_sig, args.min_sig_scaled))), None)
        if scale is None:
            continue
        hits += 1
        if hits <= 20:
            shown = raw if args.show else mask(raw)
            how = "aynı ölçek" if scale == 1.0 else f"ölçek {scale:g}"
            findings.append(f"{label}:{line_no}: gerçek değerle eşleşen rakam {shown} ({how})")
    if hits > 20:
        findings.append(f"{label}: {hits - 20} eşleşme daha var")


def check_file(rel: str, data: bytes, values, allowed, args, findings: list[str]) -> None:
    parts = Path(rel).parts
    if parts and parts[0] in DATA_DIRS:
        findings.append(f"{rel}: veri klasörü ({parts[0]}/) repoya giremez")
        return
    if Path(rel).suffix.lower() in FORBIDDEN_EXT:
        findings.append(f"{rel}: yasak dosya türü ({Path(rel).suffix.lower()})")
        return
    for sig, label in MAGIC:
        if data.startswith(sig):
            findings.append(f"{rel}: içerik {label} (uzantı değiştirilmiş olabilir)")
            return
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(f"{rel}: ikili dosya, içindeki rakamlar taranamıyor")
        return
    if values:
        scan_text(rel, text, values, allowed, args, findings)


def git(root: Path, *cmd: str) -> bytes:
    return subprocess.run(["git", *cmd], cwd=root, capture_output=True, check=True).stdout


def report(findings: list[str], scanned: int, number_scan: bool) -> int:
    for f in findings:
        print(f"BLOCKER  {f}")
    note = "" if number_scan else " (INFO: gerçek dosya yok, rakam taraması yapılmadı)"
    if findings:
        print(f"guard: {len(findings)} Blocker, commit engellendi.{note}")
        return 1
    print(f"guard: temiz, {scanned} dosya tarandı.{note}")
    return 0


def cmd_check(args, root: Path) -> int:
    values, findings = load_index(root)
    allowed = load_allow(root)
    if args.paths:
        items = [(str(Path(p).resolve().relative_to(root)), Path(p).read_bytes()) for p in args.paths]
    elif args.all:
        names = git(root, "ls-files", "-z").decode().split("\0")
        items = [(n, (root / n).read_bytes()) for n in names if n and (root / n).is_file()]
    else:
        names = git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").decode().split("\0")
        items = [(n, git(root, "show", f":{n}")) for n in names if n]
    for rel, data in items:
        check_file(rel, data, values, allowed, args, findings)
    return report(findings, len(items), bool(values))


def cmd_check_msg(args, root: Path) -> int:
    values, findings = load_index(root)
    if values:
        text = "\n".join(l for l in Path(args.file).read_text(encoding="utf-8", errors="replace").splitlines()
                         if not l.startswith("#"))
        scan_text("commit mesajı", text, values, load_allow(root), args, findings)
    return report(findings, 1, bool(values))


def cmd_install(args, root: Path) -> int:
    hooks = Path(git(root, "rev-parse", "--git-path", "hooks").decode().strip())
    hooks = hooks if hooks.is_absolute() else root / hooks
    hooks.mkdir(parents=True, exist_ok=True)
    guard = 'python3 "$(git rev-parse --show-toplevel)/tools/guard.py"'
    for name, body in (("pre-commit", f"exec {guard} check\n"), ("commit-msg", f'exec {guard} check-msg "$1"\n')):
        path = hooks / name
        content = "#!/bin/sh\n# guard.py tarafından kuruldu\n" + body
        if path.exists() and path.read_text() != content and not args.force:
            print(f"BLOCKER: {path} zaten var ve farklı; üzerine yazmak için --force")
            return 1
        path.write_text(content)
        path.chmod(0o755)
        print(f"kuruldu: {path}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Commit öncesi veri koruması")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("index", help="gerçek dosyalardan yerel rakam indeksi kur")
    p.add_argument("dirs", nargs="*", help="veri klasörlerine ek olarak taranacak klasörler")
    p.add_argument("--accept-unreadable", action="store_true",
                   help="okunamayan içerikleri bilerek kabul et (rakamları taranamaz)")
    for name in ("check", "check-msg"):
        p = sub.add_parser(name)
        if name == "check":
            p.add_argument("paths", nargs="*")
            p.add_argument("--all", action="store_true", help="izlenen tüm dosyaları tara")
        else:
            p.add_argument("file")
        p.add_argument("--min-sig", type=int, default=4, help="aynı ölçekte en az anlamlı hane")
        p.add_argument("--min-sig-scaled", type=int, default=5, help="ölçekli eşleşmede en az anlamlı hane")
        p.add_argument("--show", action="store_true", help="eşleşen rakamı maskesiz göster")
    p = sub.add_parser("install", help="git kancalarını kur")
    p.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
                               text=True, check=True).stdout.strip())
    return {"index": cmd_index, "check": cmd_check, "check-msg": cmd_check_msg,
            "install": cmd_install}[args.cmd](args, root)


if __name__ == "__main__":
    sys.exit(main())

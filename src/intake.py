"""Intake: dosyayı içeriğinden tanır, rolünü verir, paketi denetler (Faz 2 adım 2.1).

Dosya ve klasör adına anlam yüklenmez; rol içerikten okunur (CLAUDE.md "Dönem tanımları").
Tanıma kuralları config/intake.yaml'dadır. Bu modül rakam okumaz ve ekrana rakam basmaz.

Kullanım:  python -m src.intake <klasör>
"""
from __future__ import annotations

import html
import re
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .common import BLOCKER, INFO, WARNING, Issue

CONFIG = Path(__file__).resolve().parent.parent / "config" / "intake.yaml"
EXCEL = {".xlsx", ".xlsm", ".xlsb"}


@dataclass
class FileCard:
    path: Path
    sheets: list[str]
    roles: list[str] = field(default_factory=list)   # imzası tutan roller


def load_config(path: Path = CONFIG) -> dict:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cfg.setdefault("roles", {})
    cfg.setdefault("required_roles", [])
    return cfg


def sheet_names(path: Path) -> list[str]:
    """Sayfa adları; dosyanın geri kalanı açılmaz."""
    if path.suffix.lower() == ".xlsb":
        from pyxlsb import open_workbook
        with open_workbook(str(path)) as wb:
            return list(wb.sheets)
    with zipfile.ZipFile(path) as z:
        xml = z.read("xl/workbook.xml").decode("utf-8")
    return [html.unescape(n) for n in re.findall(r'<sheet\b[^>]*?\bname="([^"]*)"', xml)]


def first_sheet_texts(path: Path, cells: list[str]) -> dict[str, str]:
    """İlk sayfadaki istenen hücrelerin metni (yalnız metin; sayı okunmaz)."""
    if path.suffix.lower() == ".xlsb":
        return {}
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        ws = wb.worksheets[0]
        out = {}
        for c in cells:
            v = ws[c].value
            out[c] = v.strip() if isinstance(v, str) else ""
        return out
    finally:
        wb.close()


def matches(path: Path, sheets: list[str], sig: dict) -> bool:
    have = set(sheets)
    if any(s not in have for s in sig.get("sheets_all", [])):
        return False
    if any(s in have for s in sig.get("sheets_none", [])):
        return False
    pref = sig.get("sheet_prefix_any")
    if pref and not any(s.startswith(tuple(pref)) for s in sheets):
        return False
    cells = sig.get("first_sheet_cells")
    if cells:
        got = first_sheet_texts(path, list(cells))
        if any(got.get(c, "") != str(t) for c, t in cells.items()):
            return False
    return bool(sig.get("sheets_all") or pref or cells)


ONCEKI_PANO = "onceki_pano"
PANO_IMZASI = '<meta name="petkim-pano"'


def onceki_pano_mu(path: Path) -> bool:
    """Önceki koşunun pano.html'i mi? İçerikten (pano şablonunun imza etiketi); dosya adına bakılmaz."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            bas = f.read(1 << 12)
        # imza etiketi; ondan önceki STAR iskeletli panolar başlık + kıyas seçicisiyle tanınır
        return PANO_IMZASI in bas or ("<title>Petkim Weekly Forecast</title>" in bas and 'id="selBase"' in bas)
    except OSError:
        return False


def identify(folder, config: dict | None = None) -> tuple[list[FileCard], list[Issue]]:
    """Klasördeki Excel dosyalarının rol tablosunu ve paket bulgularını çıkarır."""
    cfg = config or load_config()
    cards: list[FileCard] = []
    issues: list[Issue] = []
    for p in sorted(Path(folder).iterdir()):
        if p.suffix.lower() in (".html", ".htm"):
            if onceki_pano_mu(p):       # önceki koşunun panosu: yalnız kıyas için (zorunlu değil, motorlara girmez)
                cards.append(FileCard(p, [], roles=[ONCEKI_PANO]))
                issues.append(Issue(INFO, "onceki_pano", "önceki koşunun panosu tanındı; kıyas için kullanılır", p.name))
            else:
                issues.append(Issue(INFO, "rol_yok", "HTML dosyası Petkim panosu değil; kullanılmadı", p.name))
            continue
        if p.suffix.lower() not in EXCEL or p.name.startswith("~$"):
            continue
        try:
            sheets = sheet_names(p)
        except Exception as e:  # okunamayan dosya tahminle geçilmez
            issues.append(Issue(BLOCKER, "okunamadi", f"dosya açılamadı ({type(e).__name__})", p.name))
            continue
        card = FileCard(p, sheets)
        card.roles = [r for r, sig in cfg["roles"].items() if matches(p, sheets, sig)]
        cards.append(card)
        if not card.roles:
            issues.append(Issue(INFO, "rol_yok", "hiçbir rolün imzası tutmadı; kullanıcıya sorulur", p.name))
        elif len(card.roles) > 1:
            issues.append(Issue(BLOCKER, "rol_belirsiz", "birden çok rolün imzası tuttu: " + ", ".join(card.roles), p.name))
    by_role: dict[str, list[str]] = {}
    for c in cards:
        if len(c.roles) == 1:
            by_role.setdefault(c.roles[0], []).append(c.path.name)
    for role, names in by_role.items():
        if len(names) > 1 and role != ONCEKI_PANO:   # birden çok önceki pano olabilir; hepsi kıyas listesine girer
            issues.append(Issue(WARNING, "rol_tekrari", f"{role} rolünde {len(names)} dosya var; hangisinin kullanılacağı sorulur", "; ".join(names)))
    for role in cfg["required_roles"]:
        if role not in by_role:
            issues.append(Issue(BLOCKER, "rol_eksik", f"zorunlu rol için dosya gelmedi: {role}"))
    if not cfg["required_roles"]:
        issues.append(Issue(INFO, "zorunlu_rol_tanimsiz", "zorunlu rol listesi tanımlı değil; eksik dosya kontrolü yapılmadı"))
    return cards, issues


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip().splitlines()[-1])
        return 2
    cfg = load_config()
    cards, issues = identify(argv[0], cfg)
    for c in cards:
        role = c.roles[0] if len(c.roles) == 1 else ("?" if not c.roles else "belirsiz")
        title = cfg["roles"].get(role, {}).get("title", "")
        print(f"{role:20s} {c.path.name}  ({len(c.sheets)} sayfa){'  – ' + title if title else ''}")
    for i in issues:
        print(i)
    return 1 if any(i.severity == BLOCKER for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())

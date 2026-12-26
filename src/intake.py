"""Intake: dosyayı içeriğinden tanır, rolünü verir, paketi denetler (Faz 2 adım 2.1).

Dosya ve klasör adına anlam yüklenmez; rol içerikten okunur (CLAUDE.md "Dönem tanımları").
Tanıma kuralları config/intake.yaml'dadır. Bu modül rakam okumaz ve ekrana rakam basmaz.

Kullanım:  python -m src.intake <klasör> [--year Y --month M [--approve [--periyot P] [--versiyon V]]]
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


def kontroller(cards, year: int, month: int) -> tuple[dict, list[Issue]]:
    """Periyot önerisi (dosya adlarından), modelin n+m'si ve koşu ayı türü, koşu ayı kolonundaki hata hücreleri."""
    from . import intake_kontrol as ik
    from . import tasima
    issues: list[Issue] = []
    tasinan = {k: tasima.tasinanlar(k) for k in {c.path.parent for c in cards}}
    # önceki haftadan taşınan dosyanın adı önceki periyodu taşır; periyot önerisine katılmaz
    paket = [c.path for c in cards if c.roles != [ONCEKI_PANO] and c.path.name not in tasinan[c.path.parent]]
    oneri, f = ik.periyot_onerisi(paket, year, month)
    issues += f
    model = next((c.path for c in cards if c.roles == ["ana_model"] and c.path.suffix.lower() == ".xlsx"), None)
    bilgi = {}
    if model is not None:
        bilgi, f = ik.model_donemi(model, year, month)
        issues += f + ik.nm_kontrolu(bilgi, oneri)
    hata = {}
    for c in cards:
        if c.roles in (["ana_model"], ["model_alt"]) and c.path.suffix.lower() == ".xlsx":
            liste = ik.hata_hucreleri(c.path, year, month)
            if liste:
                hata[c.path.name] = liste
    issues += ik.hata_bulgulari(hata)
    return {"oneri": oneri, "model": bilgi, "hata_hucreleri": hata, "surum": ik.surum_metni(oneri)}, issues


def main(argv=None) -> int:
    import argparse
    from . import intake_kontrol as ik
    from . import tasima
    ap = argparse.ArgumentParser(prog="python -m src.intake")
    ap.add_argument("folder")
    ap.add_argument("--year", type=int)
    ap.add_argument("--month", type=int)
    ap.add_argument("--approve", action="store_true",
                    help="onayı kaydet – yalnız kullanıcı bu koşu için açıkça 'onaylıyorum' dedikten sonra")
    ap.add_argument("--periyot", help="kullanıcının teyit ettiği periyot (öneriden farklıysa)")
    ap.add_argument("--versiyon", help="kullanıcının teyit ettiği versiyon (öneriden farklıysa)")
    ap.add_argument("--onceki-zip", help="önceki haftanın teslim zip'i; bu hafta gelmeyen dosyalar _girdiler/ altından alınır")
    ap.add_argument("--eski-kabul", action="append", default=[], metavar="ROL",
                    help="her hafta değişmesi gereken rol için eski dosyayı kullan – yalnız kullanıcı açıkça söylediyse")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    cfg = load_config()
    if a.eski_kabul and not a.onceki_zip:
        ap.error("--eski-kabul yalnız --onceki-zip ile verilir")
    if set(a.eski_kabul) - set(cfg.get("haftalik_roller", [])):
        ap.error("--eski-kabul: bilinen haftalık rol değil")
    tasima_bulgu = tasima.tasi(a.folder, a.onceki_zip, cfg, a.eski_kabul) if a.onceki_zip else []
    cards, issues = identify(a.folder, cfg)
    issues = tasima_bulgu + issues + tasima.haftalik_kontrol(cards, cfg)
    tasinan = tasima.tasinanlar(a.folder)
    print("ROL TABLOSU")
    for c in cards:
        role = c.roles[0] if len(c.roles) == 1 else ("?" if not c.roles else "belirsiz")
        title = cfg["roles"].get(role, {}).get("title", "")
        print(f"  {role:20s} {c.path.name}  ({len(c.sheets)} sayfa){'  – ' + title if title else ''}"
              + (f"  [ÖNCEKİ HAFTADAN: {tasinan[c.path.name]['zip']}]" if c.path.name in tasinan else ""))
    bilgi = None
    if a.year and a.month:
        bilgi, f = kontroller(cards, a.year, a.month)
        issues += f
        o = bilgi["oneri"]
        periyot = a.periyot or o.get("periyot")
        versiyon = a.versiyon or o.get("versiyon")
        surum = "_".join(x for x in (periyot, versiyon) if x)
        print("ONAY TABLOSU")
        print(f"  Koşu ayı:            {a.year}-{a.month:02d} (modelde: {bilgi['model'].get('kosu_ayi_turu') or '?'})")
        print(f"  n+m:                 model {bilgi['model'].get('nm') or '?'} · dosya adları {o.get('nm') or '?'}")
        print(f"  Periyot (öneri):     {o.get('periyot') or '?'}" + (f" → teyit: {a.periyot}" if a.periyot else ""))
        print(f"  Versiyon (öneri):    {o.get('versiyon') or '?'}" + (f" → teyit: {a.versiyon}" if a.versiyon else ""))
        print(f"  Koşu adı:            PETKIM_{a.year}-{a.month:02d}_{surum or '?'}_run<n>")
        say = {s: sum(1 for i in issues if i.severity == s) for s in (BLOCKER, WARNING, INFO)}
        print("  Önceki haftadan:     " + ("; ".join(sorted(tasinan)) or "yok"))
        print(f"  Bulgular:            Blocker {say[BLOCKER]} · Warning {say[WARNING]} · Info {say[INFO]}")
    print("BULGULAR")
    for i in issues:
        print(f"  {i}")
    blocker = any(i.severity == BLOCKER for i in issues)
    if a.approve:
        if not (a.year and a.month):
            print("onay için --year ve --month gerekli")
            return 2
        if blocker:
            print("ONAYLANMADI: Blocker var.")
            return 1
        if not surum:
            print("ONAYLANMADI: periyot yok (--periyot ile kullanıcının söylediği periyot verilir).")
            return 1
        roller = {c.path.name: (c.roles[0] if len(c.roles) == 1 else "?") for c in cards}
        yol = ik.onay_yaz([c.path for c in cards], roller, a.year, a.month, surum, ek=bilgi)
        print(f"ONAYLANDI: {yol}  (koşu: python -m src.run {a.folder} --year {a.year} --month {a.month} --version \"{surum}\" --motor-a)")
    return 1 if blocker else 0


if __name__ == "__main__":
    raise SystemExit(main())

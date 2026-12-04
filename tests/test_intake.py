"""Intake testleri. Dosyalar testte üretilir; yalnız sayfa adı ve sentetik metin taşır."""
import openpyxl
import pytest

from src import intake
from src.common import BLOCKER, INFO, WARNING

CFG = {
    "roles": {
        "alfa": {"sheets_all": ["A1", "A2"], "sheets_none": ["Z"]},
        "beta": {"sheets_all": ["B"], "sheet_prefix_any": ["Hafta "]},
        "gama": {"first_sheet_cells": {"B2": "Birim", "C2": "Miktar"}},
    },
    "required_roles": [],
}


def book(path, sheets, cells=None):
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for s in sheets:
        wb.create_sheet(s)
    for c, t in (cells or {}).items():
        wb.worksheets[0][c] = t
    wb.save(path)


def roles(tmp_path, cfg=CFG):
    cards, issues = intake.identify(tmp_path, cfg)
    return {c.path.name: c.roles for c in cards}, issues


def test_role_by_sheets_not_by_name(tmp_path):
    book(tmp_path / "yaniltici_beta_adi.xlsx", ["A1", "A2", "ek"])
    r, _ = roles(tmp_path)
    assert r == {"yaniltici_beta_adi.xlsx": ["alfa"]}


def test_excluded_sheet_and_prefix(tmp_path):
    book(tmp_path / "x.xlsx", ["A1", "A2", "Z"])
    book(tmp_path / "y.xlsx", ["B", "Hafta 3"])
    book(tmp_path / "w.xlsx", ["B", "Ay 3"])
    r, issues = roles(tmp_path)
    assert r == {"x.xlsx": [], "y.xlsx": ["beta"], "w.xlsx": []}
    assert sorted(i.location for i in issues if i.code == "rol_yok") == ["w.xlsx", "x.xlsx"]


def test_first_sheet_cells(tmp_path):
    book(tmp_path / "g.xlsx", ["2030"], {"B2": "Birim", "C2": "Miktar"})
    book(tmp_path / "h.xlsx", ["2030"], {"B2": "Birim", "C2": "Tutar"})
    r, _ = roles(tmp_path)
    assert r == {"g.xlsx": ["gama"], "h.xlsx": []}


def test_ambiguous_is_blocker_and_duplicate_is_warning(tmp_path):
    book(tmp_path / "iki.xlsx", ["A1", "A2", "B", "Hafta 1"])
    book(tmp_path / "b1.xlsx", ["B", "Hafta 1"])
    book(tmp_path / "b2.xlsx", ["B", "Hafta 2"])
    _, issues = roles(tmp_path)
    assert [i.severity for i in issues if i.code == "rol_belirsiz"] == [BLOCKER]
    assert [i.severity for i in issues if i.code == "rol_tekrari"] == [WARNING]


def test_required_roles(tmp_path):
    book(tmp_path / "y.xlsx", ["B", "Hafta 3"])
    cfg = dict(CFG, required_roles=["alfa", "beta"])
    _, issues = roles(tmp_path, cfg)
    assert [i.message for i in issues if i.code == "rol_eksik"] == ["zorunlu rol için dosya gelmedi: alfa"]
    _, issues = roles(tmp_path)
    assert [i.severity for i in issues if i.code == "zorunlu_rol_tanimsiz"] == [INFO]


def test_unreadable_file_is_blocker(tmp_path):
    (tmp_path / "bozuk.xlsx").write_text("excel değil", encoding="utf-8")
    cards, issues = intake.identify(tmp_path, CFG)
    assert cards == [] and [i.code for i in issues if i.severity == BLOCKER] == ["okunamadi"]


def test_repo_config_loads_and_has_no_figures():
    cfg = intake.load_config()
    assert "ana_model" in cfg["roles"]
    assert cfg["required_roles"] and set(cfg["required_roles"]) <= set(cfg["roles"])
    for sig in cfg["roles"].values():
        assert set(sig) <= {"title", "sheets_all", "sheets_none", "sheet_prefix_any", "first_sheet_cells"}

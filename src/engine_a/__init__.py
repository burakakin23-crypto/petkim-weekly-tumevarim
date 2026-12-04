"""Motor A: model aynası (Faz 2 adım 2.2).

İlk aşama: ekibin modelinin kendi formülleri bağımsız bir hesap motorunda baştan hesaplanır,
döngü kırma alanları yakınsatılır ve forecast ayının P&L'i okunur. Model doğru cevap sayılmaz;
kayıtlı modelle fark F3 adayıdır, düzeltilmez, bildirilir (CLAUDE.md İlke 4).

Sınır: model dosyası şablon olarak gerekir ve .xlsx / .xlsm kopyası olmalıdır.
"""
from __future__ import annotations

import datetime as dt
import tempfile
from pathlib import Path

import yaml

from ..common import BLOCKER, INFO, WARNING, Issue
from . import loops, offset_fix, recalc

CONFIG = Path(__file__).resolve().parent.parent.parent / "config" / "engine_a.yaml"
_EPOCH = dt.date(1900, 1, 1) - dt.timedelta(days=2)   # Excel seri tarihinin başlangıcı


def load_config(path: Path = CONFIG) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def month_column(rows, period_label: str, year: int, month: int) -> tuple[int, int] | None:
    """Ay başlangıcı satırını ve koşu ayının sütununu bulur (etiketle; sabit adres yok)."""
    target = float((dt.date(year, month, 1) - _EPOCH).days)
    for r, row in enumerate(rows):
        if any(isinstance(c, str) and c.strip() == period_label for c in row):
            for i, c in enumerate(row):
                if isinstance(c, float) and c == target:
                    return r, i
    return None


def pl_lines(rows, col: int, after_row: int = -1) -> list[dict]:
    """Dönem satırının altındaki P&L satırları: satır numarası, etiket ve koşu ayının değeri."""
    out = []
    for r, row in enumerate(rows, 1):
        if r - 1 <= after_row:
            continue
        v = row[col] if col < len(row) else None
        if not isinstance(v, float):
            continue
        label = next((c.strip() for c in row[:col] if isinstance(c, str) and len(c.strip()) > 3), "")
        if label:
            out.append({"row": r, "label": label, "value": v})
    return out


def run(model_xlsx, year: int, month: int, config: dict | None = None) -> dict:
    cfg = config or load_config()
    issues: list[Issue] = []
    model = Path(model_xlsx)
    if model.suffix.lower() not in (".xlsx", ".xlsm"):
        issues.append(Issue(BLOCKER, "model_bicimi", "Motor A modelin .xlsx ya da .xlsm kopyasını ister", model.name))
        return {"issues": issues, "lines": []}
    names = loops.defined_names(model)
    pairs = loops.loop_pairs(names, cfg["scope"])
    if cfg["tolerance_name"] not in names:
        issues.append(Issue(BLOCKER, "tolerans_yok", "modelde tolerans adı bulunamadı; tolerans tahmin edilmez", cfg["tolerance_name"]))
        return {"issues": issues, "lines": []}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "hesap_kopyasi.xlsx"
        rewritten = offset_fix.patch_workbook(model, work)
        if rewritten:
            issues.append(Issue(INFO, "offset_yeniden_yazildi", f"{rewritten} formül hesap kopyasında eşdeğeriyle yazıldı"))
        with recalc.Session(work) as s:
            tol = s.number(cfg["tolerance_name"])
            first = s.gap(pairs, tol)
            rounds, state = s.converge(pairs, tol, cfg["max_rounds"], cfg.get("stall_rounds", 3))
            if first and rounds:
                issues.append(Issue(WARNING, "model_yakinsamamis", f"hesap motorunda döngü açık görünüyordu; {rounds} tur çalıştırıldı"))
            for name, n in state.items():
                if n:
                    sev = BLOCKER if name in cfg.get("blocking_pairs", []) else WARNING
                    issues.append(Issue(sev, "dongu_kapanmadi", f"{n} hücrede kopya ile yapıştırma alanı farklı kaldı", name))
            rows = s.sheet_values(cfg["pl_sheet"])
    found = month_column(rows, cfg["period_label"], year, month)
    if found is None:
        issues.append(Issue(BLOCKER, "ay_bulunamadi", "koşu ayı P&L sayfasının dönem satırında yok", cfg["pl_sheet"]))
        return {"issues": issues, "lines": []}
    return {"issues": issues, "lines": pl_lines(rows, found[1], found[0]), "rounds": rounds, "pairs": len(pairs)}

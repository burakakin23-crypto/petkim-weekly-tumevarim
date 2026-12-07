"""Result katmanı ve bridge (Faz 2 adım 2.3).

Model EBITDA'sından result EBITDA'sına basamaklar: result dosyasının EBITDA satırı kendi formülleri
izlenerek satırlara, her satır da toplanan terimlerine ayrılır. Her terimin kaynağı (ana model, bağlı
düzeltme dosyası, result dosyasının kendi hücresi) ayrı görünür. Açıklanamayan kalan hedefi sıfırdır.

Terimlerin "hesaplanan" / "yönetim" düzeltmesi ayrımı kararlaştırılmadı; terimler kaynağıyla gösterilir.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml
from openpyxl.utils import column_index_from_string, get_column_letter

from .common import BLOCKER, INFO, WARNING, Issue

CONFIG = Path(__file__).resolve().parent.parent / "config" / "bridge.yaml"

STEPS = (
    "model_ebitda",
    "motor_a_farki",
    "hesaplanan_duzeltmeler",
    "yonetim_duzeltmeleri",
    "result_ebitda",
    "aciklanamayan_kalan",
)

MODEL = "Ana model"
TOL = 1e-9

_REF = re.compile(
    r"(?:(?P<ext>'?\[(?P<n>\d+)\](?P<xs>[^'!]+)'?!)|(?P<int>'(?P<qs>(?:[^']|'')+)'!|(?P<us>[A-Za-z_][\w.]*)!))?"
    r"(?P<a>\$?[A-Z]{1,3}\$?\d+)(?::(?P<b>\$?[A-Z]{1,3}\$?\d+))?")


def load_config(path: Path = CONFIG) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class BridgeError(Exception):
    pass


def split_terms(formula: str) -> list[tuple[int, str]]:
    """Formülü en üst düzeydeki + / - işaretlerinden terimlere ayırır: [(işaret, terim)]."""
    f = formula.lstrip("=")
    while f.startswith("+"):
        f = f[1:]
    out, depth, quote, cur, sign = [], 0, False, "", 1
    for ch in f:
        if ch == "'":
            quote = not quote
        elif not quote and ch == "(":
            depth += 1
        elif not quote and ch == ")":
            depth -= 1
        if ch in "+-" and depth == 0 and not quote:
            if cur.strip():
                out.append((sign, cur.strip()))
                cur, sign = "", (1 if ch == "+" else -1)
            else:
                sign *= 1 if ch == "+" else -1
            continue
        cur += ch
    if cur.strip():
        out.append((sign, cur.strip()))
    return out


def _cells(a: str, b: str | None) -> list[str]:
    a = a.replace("$", "")
    if not b:
        return [a]
    b = b.replace("$", "")
    ca, ra = re.match(r"([A-Z]+)(\d+)", a).groups()
    cb, rb = re.match(r"([A-Z]+)(\d+)", b).groups()
    return [f"{get_column_letter(c)}{r}"
            for c in range(column_index_from_string(ca), column_index_from_string(cb) + 1)
            for r in range(int(ra), int(rb) + 1)]


class Evaluator:
    """Result dosyasındaki formülleri, bağlı dosyaların önbelleği ve dosyanın kendi değerleriyle hesaplar."""

    def __init__(self, rf, sheet: str, model_no: int | None, model_value=None):
        self.rf, self.sheet, self.model_no = rf, sheet, model_no
        self.model_value = model_value          # isteğe bağlı: (sayfa, hücre) → değer (Motor A)

    def source(self, n: int | None, sheet: str | None) -> str:
        if n is None:
            return f"Result dosyası ({sheet or self.sheet})"
        if n == self.model_no:
            return MODEL
        return self.rf.externals.get(n) or f"dış bağlantı {n}"

    def _value(self, n, sheet, cell) -> float:
        if n is None:
            v = self.rf.sheets.get(sheet, {}).get(cell, (None, None))[1]
            if sheet not in self.rf.sheets:
                raise BridgeError(f"result dosyasında okunmayan sayfa: {sheet}")
        elif n == self.model_no and self.model_value is not None:
            v = self.model_value(sheet, cell)
        else:
            v = self.rf.ext_values.get((n, sheet, cell))
        return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0

    def term(self, text: str) -> tuple[float, set[str]]:
        sources: set[str] = set()

        def rep(m):
            if m.group("ext"):
                n, sheet = int(m.group("n")), m.group("xs")
            elif m.group("int"):
                n, sheet = None, (m.group("qs") or "").replace("''", "'") or m.group("us")
            else:
                n, sheet = None, self.sheet
            sources.add(self.source(n, sheet))
            vals = [self._value(n, sheet, c) for c in _cells(m.group("a"), m.group("b"))]
            return "[" + ",".join(repr(v) for v in vals) + "]" if m.group("b") else repr(vals[0])

        expr = _REF.sub(rep, text)

        def SUM(*args):
            return sum(sum(a) if isinstance(a, list) else a for a in args)

        try:
            value = float(eval(expr, {"__builtins__": {}, "SUM": SUM}))
        except Exception as e:
            raise BridgeError(f"terim hesaplanamadı: {text[:60]} ({type(e).__name__})")
        return value, sources


def _internal_refs(formula: str) -> list[str] | None:
    """Formül yalnız toplama ise (SUM, +, -; aynı sayfa) toplanan hücreleri; değilse None."""
    f = formula.lstrip("=+")
    if re.search(r"[*/!\[]", f):
        return None
    if not re.fullmatch(r"(?:SUM\(|[\s+,:()$A-Z0-9-])*", f):
        return None
    cells = []
    for m in re.finditer(r"(\$?[A-Z]{1,3}\$?\d+)(?::(\$?[A-Z]{1,3}\$?\d+))?", f):
        cells += _cells(m.group(1), m.group(2))
    return cells


def lines(sheet_cells: dict, start: str) -> list[str]:
    """EBITDA hücresinden geriye doğru, yalnız toplama yapan hücreleri açarak satır hücrelerini bulur."""
    out, seen = [], set()

    def walk(ref):
        if ref in seen:
            return
        seen.add(ref)
        f, _ = sheet_cells.get(ref, (None, None))
        if not f:
            return                                  # boş ya da sabit: köprüye girmez
        inner = _internal_refs(f)
        if inner is None:
            out.append(ref)
        else:
            for r in inner:
                walk(r)

    f, _ = sheet_cells.get(start, (None, None))
    if not f or _internal_refs(f) is None:
        raise BridgeError("EBITDA satırı satırların toplamı değil")
    walk(start)
    return out


def build(rf, year: int, month: int, model_ebitda: float | None = None, motor_a_ebitda: float | None = None,
          model_value=None, config: dict | None = None) -> dict:
    cfg = config or load_config()
    issues: list[Issue] = []
    sheet = cfg["pl_sheet"]
    cells = rf.sheets.get(sheet)
    if cells is None:
        return {"issues": [Issue(BLOCKER, "pl_sayfasi_yok", "result dosyasında gelir tablosu sayfası yok", sheet)]}
    from .readers.result_file import month_columns
    lab = cfg["label_column"]
    rows = [int(r[len(lab):]) for r, (_, v) in cells.items()
            if r.startswith(lab) and r[len(lab):].isdigit() and isinstance(v, str) and v.strip() == cfg["ebitda_label"]]
    if len(rows) != 1:
        return {"issues": [Issue(BLOCKER, "ebitda_satiri", f"'{cfg['ebitda_label']}' etiketli satır {len(rows)} kez bulundu", sheet)]}
    # Koşu ayının tarihini taşıyan sütunlardan EBITDA satırında formülü olan (dolu blok) seçilir.
    cols = [c for c in month_columns(cells, year, month) if cells.get(f"{c}{rows[0]}", (None, None))[0]]
    if len(cols) != 1:
        return {"issues": [Issue(BLOCKER, "ay_bulunamadi", f"koşu ayı için EBITDA formülü taşıyan {len(cols)} sütun var; tek olmalı", sheet)]}
    col = cols[0]
    ebitda_ref = f"{col}{rows[0]}"
    try:
        refs = lines(cells, ebitda_ref)
    except BridgeError as e:
        return {"issues": [Issue(BLOCKER, "kopru_kurulamadi", str(e), ebitda_ref)]}
    used = {int(n) for ref in refs for n in re.findall(r"\[(\d+)\]", cells[ref][0])}
    model_nos = [n for n in sorted(used) if cfg["model_sheet"] in rf.ext_sheets.get(n, [])]
    ev = Evaluator(rf, sheet, model_nos[0] if len(model_nos) == 1 else None, model_value)
    out_lines, model_total, adjustments = [], 0.0, {}
    for ref in refs:
        f, v = cells[ref]
        label = cells.get(f"{lab}{ref[len(col):]}", (None, ""))[1] or ref
        terms = []
        try:
            for sign, text in split_terms(f):
                val, sources = ev.term(text)
                src = " + ".join(sorted(sources)) or "sabit"
                terms.append({"source": src, "text": text, "value": sign * val, "sign": sign})
        except BridgeError as e:
            issues.append(Issue(BLOCKER, "terim_hesaplanamadi", str(e), ref))
            continue
        total = sum(t["value"] for t in terms)
        stored = float(v) if isinstance(v, (int, float)) else 0.0
        if abs(total - stored) > TOL * max(1.0, abs(stored)):
            issues.append(Issue(WARNING, "satir_tutmuyor", "terimlerin toplamı satırın kayıtlı değerine eşit değil", ref))
        for t in terms:
            if t["source"] == MODEL:
                model_total += t["value"]
            else:
                adjustments.setdefault(t["source"], 0.0)
                adjustments[t["source"]] += t["value"]
            if MODEL in t["source"] and t["source"] != MODEL:
                issues.append(Issue(WARNING, "karma_terim", "bir terim modeli başka kaynakla birlikte kullanıyor", ref))
        out_lines.append({"ref": ref, "label": label, "value": stored, "terms": terms, "remainder": stored - total})
    if ev.model_no is None:
        issues.append(Issue(BLOCKER, "model_baglantisi", f"EBITDA satırlarında ana modele giden bağlantı {len(model_nos)} tane; tek olmalı"))
    result_ebitda = float(cells[ebitda_ref][1] or 0.0)
    unexplained = result_ebitda - model_total - sum(adjustments.values())
    steps = {
        "model_ebitda": model_ebitda,
        "motor_a_farki": None if motor_a_ebitda is None or model_ebitda is None else motor_a_ebitda - model_ebitda,
        "result_satirlarindaki_model_tutari": model_total,
        "result_satirlarina_tasinmayan_model": None if model_ebitda is None else model_total - model_ebitda,
        "duzeltmeler": adjustments,
        "result_ebitda": result_ebitda,
        "aciklanamayan_kalan": unexplained,
    }
    if abs(unexplained) > TOL * max(1.0, abs(result_ebitda)):
        issues.append(Issue(BLOCKER, "aciklanamayan_fark", "result EBITDA'sı terimlerle açıklanamıyor"))
    else:
        issues.append(Issue(INFO, "kopru_kapandi", "açıklanamayan kalan sıfır"))
    if steps["result_satirlarina_tasinmayan_model"] not in (None,) and abs(steps["result_satirlarina_tasinmayan_model"]) > TOL * max(1.0, abs(model_ebitda or 0)):
        issues.append(Issue(WARNING, "model_ebitda_farki", "result satırlarına giren model tutarı modelin EBITDA'sına eşit değil"))
    return {"issues": issues, "lines": out_lines, "steps": steps, "column": col, "ebitda_ref": ebitda_ref}


def model_column(out: dict) -> str | None:
    """Result satırlarındaki model terimlerinin gösterdiği model sütunu (tek olmalı)."""
    cols = {m.group(1) for l in out.get("lines", []) for t in l["terms"] if t["source"] == MODEL
            for m in re.finditer(r"!\$?([A-Z]{1,3})\$?\d+", t["text"])}
    return cols.pop() if len(cols) == 1 else None


def motor_a_check(rf, out: dict, motor_a_rows: dict, model_sheet: str, year=None, month=None) -> list[Issue]:
    """Model terimlerini Motor A'nın değerleriyle yeniden hesaplar; result'ın gördüğü model değerinden farkı
    F3 adayı olarak bildirir (model doğru cevap sayılmaz, düzeltilmez)."""
    col = model_column(out)
    if col is None:
        return [Issue(WARNING, "model_sutunu", "result satırlarının gösterdiği model sütunu tek değil; Motor A karşılaştırması yapılmadı")]
    used = {int(n) for l in out["lines"] for t in l["terms"] if t["source"] == MODEL for n in re.findall(r"\[(\d+)\]", t["text"])}
    if len(used) != 1:
        return [Issue(WARNING, "model_baglantisi", "model terimleri tek bir bağlantıya gitmiyor; Motor A karşılaştırması yapılmadı")]
    n = used.pop()

    def value(sheet, cell):
        m = re.match(r"([A-Z]+)(\d+)", cell)
        if sheet == model_sheet and m.group(1) == col and int(m.group(2)) in motor_a_rows:
            return motor_a_rows[int(m.group(2))]
        return rf.ext_values.get((n, sheet, cell), 0.0)

    ev = Evaluator(rf, "", n, value)
    issues, differ = [], 0
    for l in out["lines"]:
        for t in l["terms"]:
            if t["source"] != MODEL:
                continue
            sign = 1 if t["value"] >= 0 else -1
            mine, _ = ev.term(t["text"])
            seen, _ = Evaluator(rf, "", n).term(t["text"])
            if abs(mine - seen) > 1e-9 * max(1.0, abs(seen)):
                differ += 1
                issues.append(Issue(WARNING, "F3_model_baglantisi", "result'ın gördüğü model değeri Motor A'dan farklı", l["ref"]))
    if not differ:
        issues.append(Issue(INFO, "motor_a_ile_ayni", "result'taki bütün model terimleri Motor A ile aynı"))
    return issues


def main(argv=None) -> int:
    """python -m src.bridge <result dosyası> --year Y --month M [--out _runs/<koşu>/kopru.xlsx]"""
    import argparse
    from .outputs import bridge_xlsx
    from .readers import result_file

    ap = argparse.ArgumentParser(prog="python -m src.bridge")
    ap.add_argument("result")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    cfg = load_config()
    rf = result_file.read(a.result, [cfg["pl_sheet"]] + cfg.get("extra_sheets", []))
    out = build(rf, a.year, a.month, config=cfg)
    for i in out["issues"]:
        print(i)
    if out.get("lines"):
        print(f"satır: {len(out['lines'])}; kaynak: {len(out['steps']['duzeltmeler']) + 1}")
    if a.out:
        bridge_xlsx.write(a.out, out, Path(a.out).parent.name)
        print(f"yazıldı: {a.out}")
    return 1 if any(i.severity == BLOCKER for i in out["issues"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())

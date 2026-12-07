"""Tek komutla koşu: intake → Motor A → bridge → Excel (Motor B ve hakem henüz yok).

Kullanım:
  python -m src.run <girdi klasörü> --year Y --month M --version "0+31 v2" [--motor-a]

Koşu adı: PETKIM_<YYYY-MM>_<versiyon>_run<n>. Rakamlı çıktı yalnız _runs/ altına yazılır.
Bir adım Blocker verirse sonraki adım çalışmaz. Model ve result dosyası öğrenme döneminde zorunludur.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .common import BLOCKER, INFO, PIPELINE, WARNING, Issue

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "_runs"
MODEL_USD_PER_RESULT_UNIT = 1_000_000          # model USD, Financial Results USD mn (CLAUDE.md "Birimler")


def run_name(year: int, month: int, version: str, n: int) -> str:
    if not (1 <= month <= 12) or n < 1 or not version.strip():
        raise ValueError("geçersiz koşu adı bileşeni")
    return f"PETKIM_{year:04d}-{month:02d}_{version.strip().replace(' ', '_')}_run{n}"


def next_run_dir(year: int, month: int, version: str, runs: Path = RUNS) -> Path:
    n = 1
    while (runs / run_name(year, month, version, n)).exists():
        n += 1
    return runs / run_name(year, month, version, n)


def main(argv=None) -> int:
    from . import bridge, engine_a, intake
    from .outputs import bridge_xlsx
    from .readers import result_file

    ap = argparse.ArgumentParser(prog="python -m src.run")
    ap.add_argument("folder")
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--motor-a", action="store_true", help="Motor A'yı da çalıştır")
    ap.add_argument("--motor-a-yol", choices=["python", "libreoffice"], default="python",
                    help="Motor A yolu (#90): python = koşu yolu; libreoffice = kontrol yolu")
    a = ap.parse_args(argv)

    issues: list[Issue] = []
    pano_ma = None
    cards, found = intake.identify(a.folder)
    issues += found
    a.girdiler = [{"rol": " / ".join(c.roles) or "?", "dosya": c.path.name} for c in cards]
    a.onceki_panolar = [c.path for c in cards if c.roles == [intake.ONCEKI_PANO]]
    by_role = {c.roles[0]: c.path for c in cards if len(c.roles) == 1}
    from . import intake_kontrol as ik
    issues += ik.onay_kontrol([c.path for c in cards], a.year, a.month, a.version)   # kullanıcı onayı olmadan koşu yok
    onay = ik.onay_kaydi(a.year, a.month, a.version)
    if any(i.severity == BLOCKER for i in issues):
        return _finish(a, issues, None)
    if "financial_results" not in by_role:
        issues.append(Issue(BLOCKER, "result_yok", "Financial Results bu koşuda zorunlu"))
        return _finish(a, issues, None)

    cfg = bridge.load_config()
    rf = result_file.read(by_role["financial_results"], [cfg["pl_sheet"]] + cfg.get("extra_sheets", []))
    out = bridge.build(rf, a.year, a.month, config=cfg)
    issues += out["issues"]

    if a.motor_a and out.get("lines"):
        models = [c.path for c in cards if c.roles == ["ana_model"]]
        model = next((p for p in models if p.suffix.lower() == ".xlsx"), models[0] if models else None)
        sources = [by_role["model_alt"]] if "model_alt" in by_role else []
        if model is None:
            issues.append(Issue(BLOCKER, "model_yok", "Motor A için ana model gerekli"))
        else:
            if a.motor_a_yol == "python":
                from .engine_a import py_motor
                ma = py_motor.calistir(model, a.year, a.month, sources=sources)
            else:
                ma = engine_a.run(model, a.year, a.month, sources=sources)
            issues.append(Issue(INFO, "motor_a_yolu", f"Motor A yolu: {a.motor_a_yol} ({model.name})"))
            if a.motor_a_yol == "python":
                pano_ma = ma
            issues += ma["issues"]
            hata = {k: [tuple(x) for x in v] for k, v in (onay.get("kontrol", {}).get("hata_hucreleri") or {}).items()}
            if hata and a.motor_a_yol == "python" and ma.get("hesapci") is not None:
                from .engine_a import etki
                zincir, hz = py_motor.buyuk_yiginda(lambda: etki.ebitda_zinciri(ma))
                if zincir is None:
                    issues.append(Issue(WARNING, "ebitda_zinciri_yok",
                                        f"EBITDA zinciri çıkarılamadı ({hz}); hata hücreleri sınıflanmadı"))
                    issues += ik.hata_bulgulari(hata)
                else:
                    issues += ik.hata_bulgulari(hata, zincir)
            elif hata:
                issues += ik.hata_bulgulari(hata)
            rows = {l["row"]: l["value"] for l in ma["lines"]}
            ebitda = [l for l in ma["lines"] if l["label"] == "EBITDA"]
            col = bridge.model_column(out)
            used = {n for l in out["lines"] for t in l["terms"] if t["source"] == bridge.MODEL
                    for n in __import__("re").findall(r"\[(\d+)\]", t["text"])}
            if len(ebitda) == 1 and col and len(used) == 1:
                stored = rf.ext_values.get((int(used.pop()), cfg["model_sheet"], f"{col}{ebitda[0]['row']}"))
                st = out["steps"]
                if stored is not None:
                    st["model_ebitda"] = stored / MODEL_USD_PER_RESULT_UNIT
                    st["result_satirlarina_tasinmayan_model"] = st["result_satirlarindaki_model_tutari"] - st["model_ebitda"]
                st["motor_a_farki"] = ebitda[0]["value"] / MODEL_USD_PER_RESULT_UNIT - (st["model_ebitda"] or 0.0)
            if rows:
                issues += bridge.motor_a_check(rf, out, rows, cfg["model_sheet"])
            else:
                issues.append(Issue(WARNING, "motor_a_karsilastirilamadi", "Motor A satır vermedi; model terimleri karşılaştırılmadı"))
    elif not a.motor_a:
        issues.append(Issue(INFO, "motor_a_calismadi", "Motor A bu koşuda çalıştırılmadı (--motor-a)"))
    return _finish(a, issues, out, pano_ma)


def _finish(a, issues, out, pano_ma=None) -> int:
    from .outputs import bridge_xlsx
    d = next_run_dir(a.year, a.month, a.version)
    if pano_ma is not None:                      # pano: Motor A (Python yolu) sonucundan, Financial Results'sız
        from .outputs import pano_motor
        yol, hata = pano_motor.uret(pano_ma, a.year, a.month, a.version, d, issues=issues, kopru=out,
                                    girdiler=getattr(a, "girdiler", None), birim=MODEL_USD_PER_RESULT_UNIT,
                                    onceki_panolar=getattr(a, "onceki_panolar", None))
        if yol is not None:
            print(f"yazıldı: {yol}")
        else:
            issues.append(Issue(WARNING, "pano_uretilmedi", f"Pano üretilmedi: {hata}"))
    if out is not None:
        out = dict(out, issues=issues)
        bridge_xlsx.write(d / f"{d.name}.xlsx", out, d.name,
                          notes=["Motor B ve hakem henüz kurulmadı (Faz 2 adım 2.4, 2.5).",
                                 "Düzeltmelerin hesaplanan / yönetim ayrımı kararlaştırılmadı; kaynağıyla gösterildi."])
        print(f"yazıldı: {d / (d.name + '.xlsx')}")
    for i in issues:
        print(i)
    return 1 if any(i.severity == BLOCKER for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())

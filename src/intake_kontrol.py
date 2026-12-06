"""Intake kontrolleri (Faz 2 adım 2.1'in kalanı): periyot önerisi, n+m ve koşu ayı kontrolü, hata hücreleri, onay.

Kararlar (KARAR_GUNLUGU 06.12.2026):
- Haftalık periyot ve versiyon dosya içeriğinde yazmıyor; dosya adlarından ÖNERİLİR, kullanıcı onay tablosunda teyit eder.
  Teyitsiz koşu yoktur. Dosya adları birbirini tutmazsa Blocker.
- Modelin Actual ay sayısı (n+m'deki n) dosya adlarındaki n+m ile tutmazsa Blocker.
- Koşu ayı kolonundaki Excel hata hücresi: EBITDA zincirindeyse Blocker, değilse Warning. Zincir koşuda Motor A'dan
  bulunur (`src/engine_a/etki.py`); intake tek başına çalışırken hücreler "koşuda sınıflanacak" diye Warning'dir.
Rakam içermez; dosya ve hücre değerleri yalnız okunur, girdi dosyası değiştirilmez.
"""
from __future__ import annotations

import calendar
import datetime as dt
import hashlib
import json
import re
from pathlib import Path

from .common import BLOCKER, INFO, WARNING, Issue

HATALAR = {"#VALUE!", "#REF!", "#DIV/0!", "#N/A", "#NAME?", "#NUM!", "#NULL!", "#SPILL!", "#CALC!", "#GETTING_DATA"}
ONAY_KLASORU = Path("_staging") / "onay"
_UUID = re.compile(r"^[0-9a-f]{8}-")
_CIFT = re.compile(r"(?<![0-9])(\d{1,2})[_+](\d{1,2})(?![0-9])")
_SURUM = re.compile(r"(?:^|[_ .-])v(\d{1,2})(?![0-9a-z])", re.I)


# ---------------------------------------------------------------- periyot önerisi (dosya adlarından)
def ad_belirtecleri(ad: str) -> dict:
    """Dosya adındaki n+m (toplamı 12), haftalık periyot (toplamı 28–31 ya da 'Planned') ve versiyon belirteçleri.
    Ad yalnız öneri içindir; anlam içerikten ve kullanıcı teyidinden gelir."""
    kok = _UUID.sub("", Path(ad).stem)
    out: dict = {}
    for a, b in _CIFT.findall(kok):
        a, b = int(a), int(b)
        if a + b == 12:
            out.setdefault("nm", f"{a}+{b}")
        elif 28 <= a + b <= 31:
            out.setdefault("periyot", f"{a}+{b}")
    if re.search(r"planned", kok, re.I) and "periyot" not in out:
        out["periyot"] = "Planned"
    m = _SURUM.search(kok)
    if m:
        out["versiyon"] = f"v{int(m.group(1))}"
    return out


def periyot_onerisi(dosyalar, year: int, month: int) -> tuple[dict, list[Issue]]:
    """Dosya adlarından tek bir n+m / periyot / versiyon önerisi; adlar çelişirse Blocker. Belirteci olmayan dosya
    (ör. RAW dosyaları) öneriye katılmaz."""
    issues: list[Issue] = []
    gorulen: dict[str, dict[str, list[str]]] = {"nm": {}, "periyot": {}, "versiyon": {}}
    for p in dosyalar:
        for k, v in ad_belirtecleri(Path(p).name).items():
            gorulen[k].setdefault(v, []).append(Path(p).name)
    oneri: dict = {}
    for k, degerler in gorulen.items():
        if len(degerler) == 1:
            oneri[k] = next(iter(degerler))
        elif len(degerler) > 1:
            issues.append(Issue(BLOCKER, f"ad_{k}_celiskili",
                                f"dosya adları farklı {k} gösteriyor: " + "; ".join(f"{v} ({len(n)} dosya)" for v, n in degerler.items()),
                                "; ".join(sorted({x for n in degerler.values() for x in n}))))
    p = oneri.get("periyot")
    if p and p != "Planned":
        a, b = (int(x) for x in p.split("+"))
        gun = calendar.monthrange(year, month)[1]
        if a + b != gun:
            issues.append(Issue(BLOCKER, "periyot_gun_sayisi",
                                f"önerilen periyot {p} koşu ayının gün sayısını ({gun}) tutmuyor"))
    if not p:
        issues.append(Issue(WARNING, "periyot_onerisi_yok", "dosya adlarından haftalık periyot önerilemedi; kullanıcı söyler"))
    if oneri.get("periyot") and "versiyon" not in oneri:
        issues.append(Issue(INFO, "versiyon_yok", "dosya adlarında versiyon yok; onayda kullanıcı söyler ya da boş kalır"))
    return oneri, issues


def surum_metni(oneri: dict) -> str:
    """Koşu adındaki versiyon metni: <periyot>[_<versiyon>] (ör. 0+31_v2)."""
    return "_".join(x for x in (oneri.get("periyot"), oneri.get("versiyon")) if x)


# ---------------------------------------------------------------- model başlıkları (içerikten)
def _baslik_satirlari(ws, en_cok: int = 10):
    """Sayfanın ilk satırları; 'Period type', 'Start of period' ve 'End of period' satırlarını içerikten bulur."""
    rows = list(ws.iter_rows(min_row=1, max_row=en_cok, values_only=True))
    def bul(etiket):
        return next((r for r in rows if r and any(isinstance(v, str) and v.strip() == etiket for v in r)), None)
    return bul("Period type"), bul("End of period"), bul("Start of period")


def _ay_kolonlari(son, bas, year: int, month: int) -> list[int]:
    """Koşu ayının AYLIK kolonu: başlangıcı ve sonu aynı ayda olan dönem (yıllık sayfaların yıl kolonu sayılmaz)."""
    if not son:
        return []
    out = []
    for i, v in enumerate(son):
        b = bas[i] if bas and i < len(bas) else None
        if (isinstance(v, (dt.datetime, dt.date)) and v.year == year and v.month == month
                and isinstance(b, (dt.datetime, dt.date)) and b.year == year and b.month == month):
            out.append(i)
    return out


def model_donemi(model, year: int, month: int, pl_sheet: str = "M-PL") -> tuple[dict, list[Issue]]:
    """Modelin P&L sayfasından: koşu yılının Actual ay sayısı (n) ve koşu ayının dönem türü."""
    import openpyxl
    issues: list[Issue] = []
    model = Path(model)
    if model.suffix.lower() != ".xlsx":
        return {}, [Issue(WARNING, "model_donemi_okunmadi", "model .xlsx değil; dönem başlıkları okunmadı", model.name)]
    wb = openpyxl.load_workbook(model, read_only=True, data_only=True)
    try:
        if pl_sheet not in wb.sheetnames:
            return {}, [Issue(BLOCKER, "model_pl_yok", f"{pl_sheet} sayfası yok", model.name)]
        tip, son, bas = _baslik_satirlari(wb[pl_sheet])
    finally:
        wb.close()
    if not tip or not son:
        return {}, [Issue(BLOCKER, "model_donem_basligi_yok", f"{pl_sheet}: 'Period type' / 'End of period' satırı bulunamadı",
                          model.name)]
    yil = [i for i, v in enumerate(son) if isinstance(v, (dt.datetime, dt.date)) and v.year == year]
    n = sum(1 for i in yil if isinstance(tip[i], str) and tip[i].strip() == "Actual")
    kol = _ay_kolonlari(son, bas, year, month)
    tur = tip[kol[0]].strip() if kol and isinstance(tip[kol[0]], str) else None
    if not kol:
        issues.append(Issue(BLOCKER, "kosu_ayi_kolonu_yok", f"{pl_sheet}: {year}-{month:02d} kolonu yok", model.name))
    elif tur != "Forecast":
        issues.append(Issue(BLOCKER, "kosu_ayi_forecast_degil",
                            f"{pl_sheet}: koşu ayının dönem türü '{tur}'; yalnız forecast ayı çalışılır", model.name))
    return {"n": n, "nm": f"{n}+{12 - n}", "kosu_ayi_turu": tur}, issues


def nm_kontrolu(model_bilgi: dict, oneri: dict) -> list[Issue]:
    """Modelin n+m'si ile dosya adlarının n+m'si (kullanıcı kararı 06.12.2026: tutmazsa Blocker)."""
    if not model_bilgi.get("nm") or not oneri.get("nm"):
        return []
    if model_bilgi["nm"] != oneri["nm"]:
        return [Issue(BLOCKER, "nm_uyumsuz",
                      f"modelin Actual ay sayısı {model_bilgi['nm']} gösteriyor, dosya adları {oneri['nm']}")]
    return []


# ---------------------------------------------------------------- hata hücreleri
def hata_hucreleri(dosya, year: int, month: int) -> list[tuple[str, str, str]]:
    """Koşu ayı kolonunda önbellek değeri Excel hatası olan hücreler: (sayfa, hücre, hata). Yalnız dönem başlığı
    ('Period type' + 'End of period') olan sayfalara bakılır."""
    import openpyxl
    from openpyxl.utils import get_column_letter
    dosya = Path(dosya)
    if dosya.suffix.lower() != ".xlsx":
        return []
    out = []
    wb = openpyxl.load_workbook(dosya, read_only=True, data_only=True)
    try:
        for ws in wb.worksheets:
            tip, son, bas = _baslik_satirlari(ws)
            if not tip:
                continue
            for i in _ay_kolonlari(son, bas, year, month):
                harf = get_column_letter(i + 1)
                for r, (v,) in enumerate(ws.iter_rows(min_row=1, min_col=i + 1, max_col=i + 1, values_only=True), 1):
                    if isinstance(v, str) and v.strip() in HATALAR:
                        out.append((ws.title, f"{harf}{r}", v.strip()))
    finally:
        wb.close()
    return out


def hata_bulgulari(hucreler: dict[str, list[tuple[str, str, str]]], zincir=None) -> list[Issue]:
    """hucreler: dosya adı → hata hücreleri. zincir: EBITDA zincirindeki (dosya adı, sayfa, hücre) kümesi
    (None: koşu öncesi, sınıflama koşuda yapılır). Bulgu sayfa başına tektir; hücreler yer alanında listelenir."""
    gruplar: dict[tuple, list[str]] = {}
    for ad, liste in hucreler.items():
        for sh, ref, hata in liste:
            if zincir is None:
                sinif = "?"
            else:
                sinif = "ebitda" if (ad, sh, ref) in zincir else "disi"
            gruplar.setdefault((ad, sh, sinif), []).append(f"{ref} {hata}")
    out = []
    for (ad, sh, sinif), refs in sorted(gruplar.items()):
        yer = f"{ad}!{sh}: " + ", ".join(refs)
        n = len(refs)
        if sinif == "?":
            out.append(Issue(WARNING, "hata_hucresi", f"{sh}: koşu ayı kolonunda {n} hata hücresi; EBITDA'ya gidip gitmediği koşuda belirlenir", yer))
        elif sinif == "ebitda":
            out.append(Issue(BLOCKER, "hata_hucresi_ebitda", f"{sh}: koşu ayı kolonunda {n} hata hücresi EBITDA zincirinde", yer))
        else:
            out.append(Issue(WARNING, "hata_hucresi", f"{sh}: koşu ayı kolonunda {n} hata hücresi; EBITDA zincirinde değil", yer))
    return out


# ---------------------------------------------------------------- onay
def parmak_izi(dosyalar) -> dict[str, str]:
    out = {}
    for p in sorted(dosyalar, key=lambda x: Path(x).name):
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for parca in iter(lambda: f.read(1 << 20), b""):
                h.update(parca)
        out[Path(p).name] = h.hexdigest()
    return out


def onay_yolu(year: int, month: int, surum: str, kok: Path = ONAY_KLASORU) -> Path:
    return Path(kok) / f"{year}-{month:02d}_{surum}.json"


def onay_yaz(dosyalar, roller: dict, year: int, month: int, surum: str, kok: Path = ONAY_KLASORU, ek: dict | None = None) -> Path:
    """Kullanıcının onayını kaydeder (yalnız `--approve` ile, kullanıcının açık onayından sonra). Repo dışı (_staging)."""
    yol = onay_yolu(year, month, surum, kok)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps({"yil": year, "ay": month, "surum": surum, "roller": roller,
                               "dosyalar": parmak_izi(dosyalar), "zaman": dt.datetime.now().isoformat(timespec="seconds"),
                               "kontrol": ek or {}},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    return yol


def onay_kontrol(dosyalar, year: int, month: int, surum: str, kok: Path = ONAY_KLASORU) -> list[Issue]:
    """Koşunun girdileri onaylanan girdilerle aynı mı (dosya adı ve içerik parmak izi)."""
    yol = onay_yolu(year, month, surum, kok)
    if not yol.exists():
        return [Issue(BLOCKER, "intake_onayi_yok",
                      f"{year}-{month:02d} {surum} için intake onayı yok; önce `python -m src.intake <klasör> --year Y --month M` "
                      "tablosu kullanıcıya gösterilir, kullanıcı açıkça onaylarsa `--approve` çalıştırılır")]
    kayit = json.loads(yol.read_text(encoding="utf-8"))
    simdi = parmak_izi(dosyalar)
    if simdi != kayit.get("dosyalar"):
        fark = sorted(set(simdi.items()) ^ set(kayit.get("dosyalar", {}).items()))
        return [Issue(BLOCKER, "intake_onayi_farkli",
                      "girdiler onaylanan girdilerle aynı değil (dosya eklendi, çıkarıldı ya da değişti)",
                      "; ".join(sorted({a for a, _ in fark})))]
    return [Issue(INFO, "intake_onayi", f"girdiler {kayit.get('zaman', '')} tarihli onayla aynı")]


def onay_kaydi(year: int, month: int, surum: str, kok: Path = ONAY_KLASORU) -> dict:
    yol = onay_yolu(year, month, surum, kok)
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}

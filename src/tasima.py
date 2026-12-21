"""Haftadan haftaya girdi taşıma (kullanıcı kararı, KARAR_GUNLUGU 17.12.2026 "Taşıma paketi").

- Teslim zip'indeki `_girdiler/` klasörü o haftanın bütün girdilerini taşır (`pakete_ekle`).
- Bu hafta gelmeyen dosya önceki haftanın zip'inden girdi klasörüne alınır (`tasi`), onay tablosunda
  "önceki haftadan" diye işaretlenir ve ancak kullanıcı onayıyla kullanılır.
- Her hafta değişmesi gereken roller (config/intake.yaml › haftalik_roller) gelmezse taşınmaz; Blocker olur ve sorulur.
  Kullanıcı o dosya için açıkça "eskisini kullan" derse `kabul` ile taşınır.
Eşleştirme içerikten yapılır: rol; rolü tanınmayan dosyada sayfa adları. Dosya seçilmez, belirsizlik sorulur.
Girdi klasöründeki `_tasima.json` hangi dosyanın taşındığını tutar. Rakam okunmaz ve basılmaz.
"""
from __future__ import annotations

import hashlib
import json
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from .common import BLOCKER, INFO, WARNING, Issue

KLASOR = "_girdiler"
KAYIT = "_tasima.json"            # girdi klasöründe: taşınan dosyalar
LISTE = "girdiler.json"           # zip'te _girdiler/ altında: dosya → kaç haftadır taşınıyor


def _iz(yol) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def tasinanlar(klasor) -> dict[str, dict]:
    """Klasördeki taşınmış dosyalar (ad → kayıt). İçeriği sonradan değişen dosya taşınmış sayılmaz."""
    yol = Path(klasor) / KAYIT
    if not yol.exists():
        return {}
    kayit = json.loads(yol.read_text(encoding="utf-8"))
    return {ad: k for ad, k in kayit.items() if (Path(klasor) / ad).is_file() and _iz(Path(klasor) / ad) == k["iz"]}


def _anahtar(card) -> tuple:
    return ("rol", card.roles[0]) if len(card.roles) == 1 else ("sayfa", *sorted(card.sheets))


def _grupla(cards) -> dict[tuple, list]:
    out: dict[tuple, list] = {}
    for c in cards:
        out.setdefault(_anahtar(c), []).append(c)
    return out


def tasi(klasor, onceki_zip, cfg: dict, kabul=()) -> list[Issue]:
    """Bu hafta gelmeyen dosyaları önceki teslim zip'inden klasöre alır. Yinelenebilir: önceki taşıma geri alınıp
    yeniden hesaplanır (dosya sonradan geldiyse eski kopya kalmaz)."""
    from . import intake
    klasor = Path(klasor)
    for ad in tasinanlar(klasor):
        (klasor / ad).unlink()
    (klasor / KAYIT).unlink(missing_ok=True)
    haftalik = cfg.get("haftalik_roller", [])
    issues: list[Issue] = []
    kayit: dict[str, dict] = {}
    zip_adi = Path(onceki_zip).name
    with tempfile.TemporaryDirectory() as gecici:
        gecici = Path(gecici)
        yas: dict = {}
        try:
            with zipfile.ZipFile(onceki_zip) as z:
                for n in z.infolist():
                    p = PurePosixPath(n.filename)
                    if n.is_dir() or len(p.parts) < 2 or p.parts[-2] != KLASOR:
                        continue
                    if p.name == LISTE:
                        yas = json.loads(z.read(n).decode("utf-8"))
                    else:
                        (gecici / p.name).write_bytes(z.read(n))        # yalnız dosya adı: klasör dışına yazılamaz
                panolar = [n for n in z.namelist() if PurePosixPath(n).name == "pano.html"]
                pano = z.read(panolar[0]) if len(panolar) == 1 else None
        except (OSError, ValueError, zipfile.BadZipFile) as e:
            return [Issue(BLOCKER, "onceki_zip_okunamadi", f"önceki haftanın zip'i okunamadı ({type(e).__name__})", zip_adi)]
        if not any(gecici.iterdir()):
            return [Issue(BLOCKER, "onceki_zip_girdisiz", f"zip'te {KLASOR}/ klasörü yok ya da boş", zip_adi)]

        sade = dict(cfg, required_roles=[])
        simdi = _grupla(intake.identify(klasor, sade)[0])
        eski_cards, eski_bulgu = intake.identify(gecici, sade)
        issues += [i for i in eski_bulgu if i.code == "okunamadi"]
        for anahtar, eski in _grupla(eski_cards).items():
            rol = anahtar[1] if anahtar[0] == "rol" else None
            adlar = "; ".join(c.path.name for c in eski)
            if anahtar in simdi:
                yeni = simdi[anahtar]
                if len(yeni) < len(eski):
                    issues.append(Issue(WARNING, "tasima_eksik_olabilir",
                                        f"{rol or 'rolü tanınmayan dosya'}: geçen hafta {len(eski)}, bu hafta {len(yeni)} dosya; "
                                        "taşınmadı, eksik olup olmadığı sorulur", adlar))
                if rol in haftalik and {_iz(c.path) for c in yeni} & {_iz(c.path) for c in eski}:
                    issues.append(Issue(WARNING, "haftalik_dosya_ayni",
                                        f"{rol}: her hafta değişmesi gereken dosya geçen haftakiyle aynı; sorulur",
                                        "; ".join(c.path.name for c in yeni)))
                continue
            if rol in haftalik and rol not in kabul:
                continue                                     # Blocker'ı haftalik_kontrol verir
            for c in eski:
                ad = c.path.name
                while (klasor / ad).exists():
                    ad = "onceki_" + ad
                veri = c.path.read_bytes()
                (klasor / ad).write_bytes(veri)
                hafta = 1 + int((yas.get(c.path.name) or {}).get("onceki_haftadan", 0))
                kayit[ad] = {"rol": rol, "zip": zip_adi, "iz": hashlib.sha256(veri).hexdigest(), "onceki_haftadan": hafta}
                sorulur = rol is None or rol in haftalik
                issues.append(Issue(WARNING if sorulur else INFO, "onceki_haftadan",
                                    (f"{rol}: " if rol else "rolü tanınmayan dosya: ")
                                    + "bu hafta gelmedi, önceki haftadan alındı"
                                    + (f" ({hafta} haftadır taşınıyor)" if hafta > 1 else ""), ad))
        if pano is not None and ("rol", intake.ONCEKI_PANO) not in simdi:
            ad = "onceki_pano.html"
            while (klasor / ad).exists():
                ad = "onceki_" + ad
            (klasor / ad).write_bytes(pano)
            kayit[ad] = {"rol": intake.ONCEKI_PANO, "zip": zip_adi, "iz": hashlib.sha256(pano).hexdigest(), "onceki_haftadan": 1}
    (klasor / KAYIT).write_text(json.dumps(kayit, ensure_ascii=False, indent=1), encoding="utf-8")
    return issues


def haftalik_kontrol(cards, cfg: dict) -> list[Issue]:
    """Her hafta değişmesi gereken rollerden gelmeyen varsa koşu durur ve sorulur."""
    var = {c.roles[0] for c in cards if len(c.roles) == 1}
    return [Issue(BLOCKER, "haftalik_dosya_gelmedi",
                  f"{cfg['roles'].get(r, {}).get('title', r)} bu hafta gelmedi; her hafta değişmesi gerekir, "
                  "önceki haftadan kendiliğinden alınmaz, sorulur", r)
            for r in cfg.get("haftalik_roller", []) if r not in var]


def pakete_ekle(zip_yolu, dosyalar=(), klasor=None) -> list[str]:
    """Haftanın girdilerini teslim zip'ine `_girdiler/` altında koyar. `klasor` verilirse içindeki bütün Excel
    dosyaları da eklenir. Aynı içerik bir kez yazılır; aynı adlı farklı dosya numaralanır."""
    from . import intake
    tasinan = tasinanlar(klasor) if klasor else {}
    adaylar = [Path(p) for p in dosyalar if p]
    if klasor:
        adaylar += [p for p in sorted(Path(klasor).iterdir())
                    if p.suffix.lower() in intake.EXCEL and not p.name.startswith("~$")]
    liste: dict[str, dict] = {}
    izler: set[str] = set()
    with zipfile.ZipFile(zip_yolu, "a", zipfile.ZIP_DEFLATED) as z:
        if any(n.startswith(KLASOR + "/") for n in z.namelist()):
            raise ValueError(f"zip'te {KLASOR}/ zaten var")
        for p in adaylar:
            iz = _iz(p)
            if iz in izler:
                continue
            izler.add(iz)
            ad, n = p.name, 2
            while ad in liste:
                ad, n = f"{p.stem} ({n}){p.suffix}", n + 1
            z.write(p, f"{KLASOR}/{ad}")
            t = next((k for k in tasinan.values() if k["iz"] == iz), None)
            liste[ad] = {"onceki_haftadan": t["onceki_haftadan"] if t else 0}
        z.writestr(f"{KLASOR}/{LISTE}", json.dumps(liste, ensure_ascii=False, indent=1))
    return list(liste)

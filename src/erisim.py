"""Dosya erişim kaydı: koşunun gerçekten açtığı dosyalar (K-G7 temiz koşu için; STAR Tur 3 madde 3).

Kapı, yasak dosyanın açılmadığını çağıranın verdiği listeye değil bu kayda bakarak söyler. Kayıt süreç düzeyinde tutulur:
`izle(klasorler)` bağlamında `open` / `io.open` / `os.open` ile açılan ve verilen klasörlerin altındaki her dosya yazılır
(openpyxl ve zipfile dahil, Python içinden açılan her şey). Alt süreçte (LibreOffice) ya da derlenmiş kütüphanenin doğrudan
açtığı dosyayı YAKALAMAZ; asıl kanıt referans dosyalarının klasörde fiziksel olarak bulunmamasıdır (K-G3), bu kayıt ikinci
savunma hattıdır. Rolü intake'in kimlik kartlarından gelir.
"""
from __future__ import annotations

import builtins
import contextlib
import io
import os
from pathlib import Path


@contextlib.contextmanager
def izle(klasorler):
    """Bağlam boyunca verilen klasörlerin altında açılan dosyaların (çözümlenmiş) yollarını kümeye yazar."""
    koklar = [Path(k).resolve() for k in klasorler]
    acilan: set[Path] = set()
    eski_open, eski_io, eski_os = builtins.open, io.open, os.open

    def kaydet(yol):
        try:
            p = Path(os.fsdecode(yol)).resolve()
        except (TypeError, ValueError, OSError):
            return
        if any(p == k or k in p.parents for k in koklar):
            acilan.add(p)

    def yeni_open(file, *a, **k):
        if isinstance(file, (str, bytes, os.PathLike)):
            kaydet(file)
        return eski_open(file, *a, **k)

    def yeni_os_open(path, *a, **k):
        kaydet(path)
        return eski_os(path, *a, **k)

    builtins.open = io.open = yeni_open
    os.open = yeni_os_open
    try:
        yield acilan
    finally:
        builtins.open, io.open, os.open = eski_open, eski_io, eski_os


def roller(acilan: set, kartlar) -> list[tuple[str, str]]:
    """Açılan yollar → (rol, dosya adı); kimlik kartında olmayan dosya rolü '?' (kapıda bilinmeyen sayılır)."""
    harita = {}
    for c in kartlar:
        rol = c.roles[0] if len(c.roles) == 1 else "?"
        harita[Path(c.path).resolve()] = rol
        try:
            harita[Path(os.path.realpath(c.path))] = rol          # sembolik bağın hedefi
        except OSError:
            pass
    return sorted((harita.get(p, "?"), p.name) for p in acilan)

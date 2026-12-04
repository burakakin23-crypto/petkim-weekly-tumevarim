"""Tek komutla koşu: intake onayı → okuyucular → Motor A → Motor B → bridge → hakem → çıktılar.

Koşu adı: PETKIM_<YYYY-MM>_<versiyon>_run<n>. Bir adım Blocker verirse sonraki adım çalışmaz.
"""
from __future__ import annotations

from .common import PIPELINE, NotBuiltYet


def run_name(year: int, month: int, version: str, n: int) -> str:
    if not (1 <= month <= 12) or n < 1 or not version.strip():
        raise ValueError("geçersiz koşu adı bileşeni")
    return f"PETKIM_{year:04d}-{month:02d}_{version.strip().replace(' ', '_')}_run{n}"


def main(argv=None) -> int:
    raise NotBuiltYet("koşu (" + " → ".join(PIPELINE) + ")", "2.1 – 2.5")


if __name__ == "__main__":
    raise SystemExit(main())

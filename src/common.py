"""Bütün parçaların ortak sözleşmesi: bulgu sınıfları, hakem sınıfları, okuyucu sonucu.

Kural: her değer kaynağını taşır (dosya, sayfa, hücre, etiket). Motorlar ham Excel okumaz;
yalnız okuyucuların verdiği satırları kullanır. Eşik ve eşleme bu dosyada tutulmaz.
"""
from __future__ import annotations

from dataclasses import dataclass, field

BLOCKER, WARNING, INFO = "Blocker", "Warning", "Info"
SEVERITIES = (BLOCKER, WARNING, INFO)

# Hakem sınıfları (docs/mimari.md)
F1_YONTEM, F2_KAPSAM, F3_MODEL_GIRDI = "F1", "F2", "F3"
REFEREE_CLASSES = (F1_YONTEM, F2_KAPSAM, F3_MODEL_GIRDI)

# Koşunun sabit sırası (src/run.py bu sırayı uygular)
PIPELINE = ("intake", "readers", "engine_a", "engine_b", "bridge", "referee", "outputs")


@dataclass
class Issue:
    """Rakamsız bulgu. `data` yalnız _runs/ altındaki raporlara yazılır, ekrana basılmaz."""

    severity: str
    code: str
    message: str
    location: str | None = None
    data: dict | None = None

    def __post_init__(self) -> None:
        if self.severity not in SEVERITIES:
            raise ValueError(f"bilinmeyen bulgu sınıfı: {self.severity}")

    def __str__(self) -> str:
        loc = f" [{self.location}]" if self.location else ""
        return f"{self.severity}: {self.code}: {self.message}{loc}"


@dataclass
class Row:
    """Okuyucunun verdiği tek değer ve kaynağı."""

    role: str
    sheet: str
    label: str
    measure: str
    unit: str | None
    period: str | None
    value: float | str | None
    source_cell: str


@dataclass
class ReadResult:
    rows: list[Row] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    def by_severity(self, severity: str) -> list[Issue]:
        return [i for i in self.issues if i.severity == severity]

    @property
    def blockers(self) -> list[Issue]:
        return self.by_severity(BLOCKER)


class NotBuiltYet(NotImplementedError):
    """Parça henüz kurulmadı; hangi adımda kurulacağını söyler (docs/faz2_plan.md)."""

    def __init__(self, part: str, step: str) -> None:
        super().__init__(f"{part} henüz kurulmadı (Faz 2 adım {step}).")
        self.part, self.step = part, step

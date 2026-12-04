"""Result katmanı ve bridge (Faz 2 adım 2.3).

Result = Motor A + hesaplanan düzeltmeler + yönetim düzeltmeleri. Bridge, model EBITDA'sından
result EBITDA'sına basamakları kalem kalem verir; açıklanamayan kalan hedefi sıfırdır.
"""
from __future__ import annotations

from .common import NotBuiltYet

# Basamakların sırası (docs/faz2_plan.md "Bridge'in basamakları")
STEPS = (
    "model_ebitda",
    "motor_a_farki",
    "hesaplanan_duzeltmeler",
    "yonetim_duzeltmeleri",
    "result_ebitda",
    "aciklanamayan_kalan",
)


def build(model, engine_a, adjustments, result):
    raise NotBuiltYet("bridge", "2.3")

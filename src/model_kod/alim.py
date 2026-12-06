"""Blok 3 – alımlar (model sayfası M-Purchases).

Her satırın miktarı / birim maliyeti beş kaynaktan birinden gelir:
  ihtiyac  : max(tüketim + satış − üretim [− açılış], 0) – stok bloğundan (M-Inv)
  tuketim  : işletme tüketimi toplamı ('<ad> Consumption' etiketli satırlar, M- OC)
  dis      : Model Alt dosyasından bağlantı (girdi)
  devir    : önceki ayın değeri
  sabit    : formülde elle yazılmış sayı – kaynağı sorulur, Claude değiştirmez
Fonksiyonlar yalnız modelin kuralını yeniden üretir; hangi satırın hangi kaynağa
bağlı olduğu modelden okunur (siniflandir) ve kayıt olarak raporlanır.
"""
from __future__ import annotations

import re


def ihtiyac(tuketim: float, satis: float, uretim: float, acilis: float = 0.0) -> float:
    x = tuketim + satis - uretim - acilis
    return x if x > 0 else 0.0


def siniflandir(formul, deger=None) -> str:
    f = str(formul or "")
    if not f.startswith("="):
        return "sabit" if isinstance(deger, (int, float)) and deger else "bos"
    if re.fullmatch(r"=[\d.+\-*/ ()]+", f):
        return "sabit"
    if re.match(r"=IF\(SUM\('M-Inv'", f):
        return "ihtiyac"
    if "Consumption" in f and "M- OC" in f:
        return "tuketim"
    if re.match(r"='?\[\d+\]", f):
        return "dis"
    if re.fullmatch(r"=[A-Z]{1,2}\d+", f):
        return "devir"
    return "diger"

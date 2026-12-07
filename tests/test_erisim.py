"""Dosya erişim kaydı – yasak dosya gerçekten açılınca kayıt gösterir."""
from types import SimpleNamespace

import openpyxl

from src import erisim, kapi


def test_yasak_dosya_acilinca_kayitta(tmp_path):
    m = tmp_path / "model.xlsx"
    openpyxl.Workbook().save(m)
    g = tmp_path / "girdi.txt"
    g.write_text("x", encoding="utf-8")
    kartlar = [SimpleNamespace(path=m, roles=["ana_model"]), SimpleNamespace(path=g, roles=["model_alt"])]
    with erisim.izle([tmp_path]) as acilan:
        g.read_text(encoding="utf-8")
    t = kapi.temiz_kosu(erisim.roller(acilan, kartlar), {"girdi": 1}, izinli={"model_alt"})
    assert t["blok_temiz"]
    with erisim.izle([tmp_path]) as acilan:
        openpyxl.load_workbook(m, read_only=True).close()           # yasak dosya gerçekten açıldı
    t = kapi.temiz_kosu(erisim.roller(acilan, kartlar), {"girdi": 1}, izinli={"model_alt"})
    assert not t["modelsiz"] and t["yasak_dosyalar"] == ["ana_model: model.xlsx"]

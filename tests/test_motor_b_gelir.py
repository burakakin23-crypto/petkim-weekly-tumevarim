"""Motor B gelir okuyucusu – sentetik. Bağımsızlık: modelin formüllerine bağlı paketleri içe almaz."""
import ast
from pathlib import Path

import openpyxl
import pytest

from src.engine_b import gelir as g

BASLIK = [
    [None] * 12,
    [None, None, None, "Purchase", None, "Sales-Production", None, None, None, "Sales-Trade", None, None, None],
    [None, "Code", "Description", "Purchase Price", "Purchase QTY", "Sales Price Domestic", "Sales QTY Domestic",
     "Sales Price Export", "Sales QTY Export", "Sales Price Domestic", "Sales QTY Domestic", "Sales Price Export",
     "Sales QTY Export"],
]


def _satirlar(*veri):
    return BASLIK + [list(v) for v in veri]


def test_basliklar_etiketle_bulunur_alim_bolumu_karismaz():
    b = g.basliklari_bul(_satirlar())
    assert b["urun_kolonu"] == 2 and b["ilk_veri"] == 3
    assert b["kolonlar"][("uretim", "miktar", "yurt_ici")] == 6 and b["kolonlar"][("ticari", "fiyat", "ihracat")] == 11
    assert all(c > 4 for c in b["kolonlar"].values())                 # alım kolonları satışa girmez


def test_gelir_miktar_carpi_fiyat_bolum_ve_kanal():
    s, bul = g.satislar(_satirlar(
        [None, "K1", "ÜRÜN A", 5.0, 9.0, 10.0, 3.0, 20.0, 2.0, None, None, None, None],
        [None, "K2", "ÜRÜN B", None, None, None, None, None, None, 7.0, 4.0, 8.0, 1.0],
    ), "Total Mart Düzenlenmiş")
    r = g.gelir(s)
    assert not bul
    assert r["bolum"] == {"uretim": 10 * 3 + 20 * 2, "ticari": 7 * 4 + 8 * 1}
    assert r["toplam"] == pytest.approx(106.0) and r["urun"][("ÜRÜN A", "uretim")] == 70.0
    assert s[0].kaynak == "Total Mart Düzenlenmiş!G4"


def test_hacmi_olup_fiyati_olmayan_satir_sifir_sayilmaz_bildirilir():
    s, bul = g.satislar(_satirlar([None, "K1", "ÜRÜN A", None, None, None, 3.0, None, None, None, None, None, None]), "S")
    assert s == [] and [b.code for b in bul] == ["motor_b_gelir_fiyatsiz_hacim"] and "ÜRÜN A" in bul[0].location


def test_baslik_yoksa_blocker():
    s, bul = g.satislar([[None, "x"], ["a", 1.0]], "S")
    assert s == [] and bul[0].code == "motor_b_gelir_baslik_yok" and bul[0].severity == "Blocker"


def test_kolon_sirasi_degisse_de_etiketle_okur():
    kaymis = [[None] + r for r in BASLIK] + [[None, None, "K1", "ÜRÜN A", None, None, 10.0, 3.0, None, None, None, None, None, None]]
    s, _ = g.satislar(kaymis, "S")
    assert g.gelir(s)["toplam"] == 30.0


def test_dosyadan_okuma_ve_ay_sayfasi(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Total Mart Düzenlenmiş"
    for satir in _satirlar([None, "K1", "ÜRÜN A", None, None, 10.0, 3.0, None, None, None, None, None, None]):
        ws.append(satir)
    yol = tmp_path / "f.xlsx"
    wb.save(yol)
    s, bul = g.oku(yol, 2031, 3)
    assert not bul and g.gelir(s)["toplam"] == 30.0
    s, bul = g.oku(yol, 2031, 4)                                        # başka ayın sayfası yok
    assert s == [] and bul[0].code == "motor_b_gelir_sayfa_yok"


def test_motor_b_modele_bagli_paketi_ice_almaz():
    yasak = ("model_kod", "kalip", "model_alt", "engine_a")
    for dosya in Path("src/engine_b").glob("*.py"):
        for dugum in ast.walk(ast.parse(dosya.read_text(encoding="utf-8"))):
            adlar = []
            if isinstance(dugum, ast.ImportFrom):
                adlar = [(dugum.module or "")] + [a.name for a in dugum.names]
            elif isinstance(dugum, ast.Import):
                adlar = [a.name for a in dugum.names]
            assert not any(y in ad.split(".") for ad in adlar for y in yasak), f"{dosya.name}: {adlar}"

"""Açılış stoğu gruplaması (kullanıcı kararı 17.12.2026): sentetik rapor; rakamlar uydurmadır."""
import pytest

from src.kalip import stok_grup as sg


def _cells(rows, formuller=None):
    from openpyxl.utils import get_column_letter as gl
    c = {}
    for r, row in enumerate(rows, 1):
        for j, v in enumerate(row, 1):
            if v is not None:
                c[f"{gl(j)}{r}"] = (None, v)
    for ref, f in (formuller or {}).items():
        c[ref] = (f, c.get(ref, (None, None))[1])
    return c


# A..F sol blok (grup, Malzeme, tanım, Mk, Tut, yer) · I ürün adı (aynı satır) · L grup · Q..U sağ blok
BAS = [None, "Malzeme", "Malzeme Tanımı", "DS Stok Mk", "DS Stok Tut", "Üretim yeri", None, None, "ÜRÜN ADI1",
       None, None, None, None, None, None, None, "ÜRÜN ADI1", "ÜRÜN ADI2", "DS Stok Mk", "DS Stok Tut", "DS Stok Birim"]


def _satir(kod, tanim, mk, tut, urun, grup, sag=None):
    r = [None, kod, tanim, mk, tut, None, None, None, urun, None, None, grup, None, None, None, None]
    return r + (sag or [None] * 5)


def _rapor():
    rows = [[None] * 20 + [2.0], BAS,
            _satir(101, "A1", 10.0, 40.0, "ÜRÜN A", "GRP", ["ÜRÜN A", "GRP", 10.0, 40.0, 2.0]),
            _satir(102, "A2", 5.0, 20.0, "ÜRÜN A", "GRP", ["ÜRÜN B", "GRP", 0.0, 0.0, 0.0]),
            _satir(103, "B1", 4.0, 8.0, "ÜRÜN B", "GRP"),
            _satir(104, "YENİ", 1.0, 2.0, None, None)]
    return _cells(rows, {"U3": "=IFERROR(T3/S3/$U$1,0)"})


def test_bloklar_ve_malzemeler():
    c = _rapor()
    k = sg.bloklar(c)
    assert k and k["esle"] == ("satir", 9) and k["kur"] == pytest.approx(2.0) and k["grup"] == 12
    m = sg.malzemeler(c, k)
    assert [x["urun"] for x in m] == ["ÜRÜN A", "ÜRÜN A", "ÜRÜN B", None]


def test_uygula_satir_araligi_yerine_malzemeden(monkeypatch):
    from src.model_kod import girdi
    c = _rapor()
    monkeypatch.setattr(girdi, "dis_kitaplar", lambda _m: {2: {"hedef": "Mamul Stok Envanter Raporu.xlsx",
                                                             "sayfalar": ["Özet"]}})
    inv = {"D10": (None, "Ürün A grubu"), "F10": ("='[2]Özet'!$S$3", None), "G10": ("='[2]Özet'!$U$3", None)}
    S = {"Inv Inputs": inv}
    bul = sg.uygula(S, "model.xlsx", {"Mamul Stok Envanter Raporu.xlsx": {"Özet": c}})
    # özet satırı (S3) yalnız ilk malzemeyi taşıyordu; malzemelerden ÜRÜN A = iki malzeme
    assert inv["F10"] == (None, pytest.approx(15.0))
    assert inv["G10"] == (None, pytest.approx(60.0 / 2.0 / 15.0))
    kodlar = {b.code for b in bul}
    assert {"stok_grup", "stok_grup_fark", "stok_grup_adsiz", "stok_grup_eksik_urun"} <= kodlar

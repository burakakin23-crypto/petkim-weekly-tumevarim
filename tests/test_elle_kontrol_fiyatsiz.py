"""Gece Tur 43 (Moderatör): fiyatsız kalem yardımcısı ve sayaç süzgeci; sentetik."""
from types import SimpleNamespace

from src.model_kod import blok4, elle_kontrol


def _g(stok):
    return SimpleNamespace(stok=stok)


def test_fiyat_kontrollu_listeler_ve_tekrarlamaz(monkeypatch):
    monkeypatch.setattr(blok4, "stok_fiyati", lambda a, g, pcu: {"A": 4.0}.get(a))
    kayit = []
    assert blok4.fiyat_kontrollu("A", 2.0, None, None, kayit) == 4.0
    assert blok4.fiyat_kontrollu("B", 2.0, None, None, kayit) == 0.0
    assert blok4.fiyat_kontrollu("B", 3.0, None, None, kayit) == 0.0
    assert blok4.fiyat_kontrollu("C", 0.0, None, None, kayit) == 0.0   # hacimsiz: listelenmez
    assert kayit == ["B"]
    assert blok4.fiyat_kontrollu("D", 1.0, None, None, None) == 0.0    # kayıt yoksa hata vermez


def test_kontrol_durus_fiyatsizlari_doner(monkeypatch):
    monkeypatch.setattr(blok4, "okuyucu_girdileri", lambda h, S, K: SimpleNamespace(bulgular=[], sayac={}))
    monkeypatch.setattr(blok4, "coz", lambda g: ({}, {}, 0, None))

    def sahte_durus(h, S, K, g, pcu, kayit=None):
        kayit.append("Kimyasal X")
        return [("durus_tuketimi", "t", 1.0, 1.0)]
    monkeypatch.setattr(elle_kontrol.durus, "duruslar", sahte_durus)
    S = {"M-CP": {}, "M- OC": {}, "M-PL": {}, "M-Idle T & Maintanance S": {}}
    out = elle_kontrol.kontrol(SimpleNamespace(cell=lambda *a: 0.0), S, "V")
    d = {o["blok"]: o for o in out}
    assert d["Duruş tüketimi"]["fiyatsiz"] == ["Kimyasal X"]
    assert d["Bakım duruş gideri"]["fiyatsiz"] == ["Kimyasal X"]
    assert d["Üretimden satış maliyeti (M-PL)"]["fiyatsiz"] == []


def test_model_hucresi_girdileri_alim_dahil_alt_kume_haric():
    s = {"model_hucresi_sabit_gider": 2, "alim_model_hucresi": 3, "sabit_taninmayan_formul": 1,
         "alim_girdiden": 9, "tuketim_miktari_girdiden": 9}
    assert elle_kontrol.model_hucresi_girdileri(s) == {"model_hucresi_sabit_gider": 2, "alim_model_hucresi": 3}

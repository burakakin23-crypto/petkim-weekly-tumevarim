"""Elle P&L zinciri – sentetik veri (rakamlar uydurma, gerçek veri yok)."""
import random

from src.common import BLOCKER, WARNING
from src.model_kod.elle_pl import (ELLE, GIRDI, MODEL_HUCRESI, Deger, PLSatiri, kiyas, pl_zincir,
                                   satis_maliyeti)


def _oyuncak():
    rnd = random.Random(7)
    satis = {u: rnd.uniform(1, 9) for u in "ABC"}
    fiyat = {u: rnd.uniform(1, 9) for u in "ABC"}
    stok_f = {u: rnd.uniform(1, 9) for u in "ABC"}
    return satis, fiyat, stok_f


def test_zincir_elle_hesapla_ayni_ve_modelsiz():
    satis, fiyat, stok_f = _oyuncak()
    smm, iss = satis_maliyeti(satis, stok_f)
    assert not iss
    satirlar = [PLSatiri(f"gelir {u}", Deger(satis[u] * fiyat[u], ELLE)) for u in satis]
    satirlar += [PLSatiri(f"smm {u}", smm[u], isaret=-1) for u in satis]
    satirlar.append(PLSatiri("genel gider", Deger(0.5, GIRDI, "paket"), isaret=-1))
    satirlar.append(PLSatiri("amortisman bilgi", Deger(9.0, ELLE), ebitdaya_girer=False))
    s = pl_zincir(satirlar)
    beklenen = sum(satis[u] * (fiyat[u] - stok_f[u]) for u in satis) - 0.5
    assert abs(s.ebitda - beklenen) < 1e-9
    assert s.sayac[MODEL_HUCRESI] == 0 and s.modelsiz
    ref = {x.ad: x.deger.deger for x in satirlar}
    assert kiyas(s, ref) == []


def test_model_hucresi_sayilir_ve_warning():
    s = pl_zincir([PLSatiri("x", Deger(1.0, ELLE)), PLSatiri("y", Deger(2.0, MODEL_HUCRESI, "M-TDP"))])
    assert s.sayac[MODEL_HUCRESI] == 1 and not s.modelsiz
    assert any(i.severity == WARNING and i.code == "elle_pl_model_hucresi" for i in s.issues)


def test_sessiz_varsayilan_yok():
    s = pl_zincir([PLSatiri("x", Deger(None, ELLE)), PLSatiri("y", Deger(1.0, "tahmin"))])
    kodlar = {i.code for i in s.issues if i.severity == BLOCKER}
    assert {"elle_pl_deger_yok", "elle_pl_bilinmeyen_kaynak"} <= kodlar
    assert s.ebitda is None


def test_fiyatsiz_urun_blocker_sifir_degil():
    smm, iss = satis_maliyeti({"A": 2.0, "B": 0.0}, {})
    assert smm["A"].deger is None and smm["B"].deger == 0.0
    assert [i.location for i in iss] == ["A"]


def test_kiyas_fark_ve_eksik_satir():
    s = pl_zincir([PLSatiri("x", Deger(1.0, ELLE)), PLSatiri("x", Deger(1.0, ELLE))])
    assert any(i.code == "elle_pl_tekrar_satir" for i in s.issues)
    s = pl_zincir([PLSatiri("x", Deger(1.0, ELLE))])
    kodlar = {i.code for i in kiyas(s, {"x": 1.5, "z": 1.0})}
    assert kodlar == {"elle_pl_fark", "elle_pl_eksik_satir"}

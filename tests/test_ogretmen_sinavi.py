"""Öğretmen sınavı (gece tartışması, Tur 13): modelin formül düzenini taşıyan sentetik mini kitapta
Python yolunun makro yinelemesi (`py_motor.yakinsat`) ile elle yazılan blok 4 (`maliyet_zincir.coz_zincir`)
aynı birim maliyeti ve aynı kapanışı vermeli. Sayılar sentetiktir."""
from src.engine_a import py_motor
from src.model_kod import maliyet_zincir

# iki ürün: x, y. x üretiminde y tüketilir, y üretiminde x tüketilir (karşılıklı iç tüketim)
G = {"dx": 73.0, "dy": 40.0, "px": 10.0, "py": 8.0, "qxy": 2.0, "qyx": 1.0,
     "bqx": 3.0, "bvx": 30.0, "bqy": 1.0, "bvy": 12.0, "aqx": 0.0, "avx": 0.0, "aqy": 2.0, "avy": 26.0,
     "sx": 5.0, "sy": 4.0}


def _kitap():
    c = {}
    for i, (k, v) in enumerate(G.items(), start=1):
        c[f"Z{i}"] = (None, v)
    z = {k: f"Z{i}" for i, k in enumerate(G, start=1)}
    # yapıştırma alanı A1:A2 (birim üretim maliyeti x, y), kopya alanı B1:B2
    c["A1"], c["A2"] = (None, 0.0), (None, 0.0)
    # stok ağırlıklı ortalama fiyat (M-Inv düzeni): (açılış değeri + üretim × birim maliyet + alım değeri) / (açılış + üretim + alım)
    c["C1"] = (f"=IFERROR(({z['bvx']}+A1*{z['px']}+{z['avx']})/({z['bqx']}+{z['px']}+{z['aqx']}),0)", None)
    c["C2"] = (f"=IFERROR(({z['bvy']}+A2*{z['py']}+{z['avy']})/({z['bqy']}+{z['py']}+{z['aqy']}),0)", None)
    # tesis birim maliyeti (M- OC düzeni): (doğrudan + iç tüketim × fiyat) / üretim
    c["B1"] = (f"=IFERROR(({z['dx']}+{z['qxy']}*C2)/{z['px']},0)", None)
    c["B2"] = (f"=IFERROR(({z['dy']}+{z['qyx']}*C1)/{z['py']},0)", None)
    return {"M": c}


def test_makro_yinelemesi_elle_blokla_ayni():
    adlar = {"pc_copy_area_m": "M!$B$1:$B$2", "pc_paste_area_m": "M!$A$1:$A$2"}
    h, acik, tur, neden = py_motor.yakinsat(_kitap(), set(), adlar, [("pc_copy_area_m", "pc_paste_area_m")],
                                            {}, 1e-12, 500, 3)
    assert neden == "kapandı"
    ay = maliyet_zincir.AyGirdi(
        dogrudan={"x": G["dx"], "y": G["dy"]}, ic_tuketim={("x", "y"): G["qxy"], ("y", "x"): G["qyx"]},
        uretim={"x": G["px"], "y": G["py"]}, alim={"y": (G["aqy"], G["avy"])},
        satis={"x": G["sx"], "y": G["sy"]})
    s = maliyet_zincir.coz_zincir(["x", "y"], {"x": (G["bqx"], G["bvx"]), "y": (G["bqy"], G["bvy"])}, [ay])[0]
    assert not s.blocker
    assert abs(s.birim_maliyet["x"] - h.cell("M", "B1")) < 1e-9
    assert abs(s.birim_maliyet["y"] - h.cell("M", "B2")) < 1e-9
    assert abs(s.fiyat["y"] - h.cell("M", "C2")) < 1e-9

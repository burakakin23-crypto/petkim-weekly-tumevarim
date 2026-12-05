"""Tesis bloğu (Tur 16) – sentetik sayılarla."""
from src.model_kod import maliyet_cozucu, maliyet_zincir
from src.model_kod.tesis import FiyatKaynagi, Tesis, tesis_ay

FK = FiyatKaynagi(kimyasal={"kat": 5.0}, ambalaj={"torba": 2.0}, ic_urunler={"et", "buhar_x"})


def _tesisler():
    return [
        Tesis("buhar_x", {"kat": 0.1}, sabit=20.0),
        Tesis("et", {"kat": 0.2, "buhar": 0.5}, verim={"pg": 0.1}, sabit=50.0, oranli={"buhar": ("buhar_x", 0.8)}),
        Tesis("pe", {"et": 1.0, "torba": 0.5, "buhar": 0.3, "bilinmez": 1.0}, sabit=30.0,
              oranli={"buhar": ("buhar_x", 0.8)}),
        Tesis("pg", {"et": 0.0}, oranli={}),
    ]


def _elle(x, stok):
    """Formülleri düz yazarak birim maliyet (karşılaştırma için; makronun bir turu)."""
    fet = (stok["et"][1] + x["et"] * 10 + 0) / (stok["et"][0] + 10)
    return {
        "buhar_x": (20 + 0.1 * 4 * 5) / 4,
        "et": (50 + 0.2 * 10 * 5 + 0.5 * 10 * 0.8 * x["buhar_x"] - 0.1 * 10 * x["pg"]) / 10,
        "pe": (30 + 8 * fet + 0.5 * 8 * 2 + 0.3 * 8 * 0.8 * x["buhar_x"]) / 8,
        "pg": 0.0,
    }


def test_tesis_katsayilari_elle_formulle_ayni():
    uretim = {"buhar_x": 4.0, "et": 10.0, "pe": 8.0, "pg": 0.0}
    t = tesis_ay(_tesisler(), uretim, FK)
    assert any("bilinmez" in b and b.startswith("Warning") for b in t.bulgular)
    urunler = ["buhar_x", "et", "pe", "pg"]
    stok = {"et": (2.0, 30.0, 0.0, 0.0), "buhar_x": (0.0, 0.0, 0.0, 0.0)}
    s = maliyet_cozucu.coz(urunler, t.dogrudan, t.ic_tuketim, t.uretim, stok, t.x_bag)
    assert not s.blocker
    x = {u: 0.0 for u in urunler}
    for _ in range(200):
        x = _elle(x, stok)
    for u in urunler:
        assert abs(s.birim_maliyet[u] - x[u]) < 1e-9
    j, _ = maliyet_cozucu.jacobi(urunler, t.dogrudan, t.ic_tuketim, t.uretim, stok, x_bag=t.x_bag)
    for u in urunler:
        assert abs(j[u] - s.birim_maliyet[u]) < 1e-9


def test_uretim_sifir_tuketim_ve_maliyet_sifir():
    t = tesis_ay(_tesisler(), {"buhar_x": 4.0, "et": 0.0, "pe": 0.0}, FK)
    assert t.dogrudan["et"] == 50.0 and t.uretim["et"] == 0.0
    assert not [k for k in t.ic_tuketim if k[0] in ("et", "pe")]
    s = maliyet_cozucu.coz(["buhar_x", "et", "pe", "pg"], t.dogrudan, t.ic_tuketim, t.uretim, {}, t.x_bag)
    assert s.birim_maliyet["et"] == 0.0 and s.birim_maliyet["pe"] == 0.0


def test_iraksayan_dongu_blocker():
    # a, b'yi; b, a'yı birim maliyetinin iki katıyla tüketiyor → yineleme kapanmaz
    t = tesis_ay([Tesis("a", {"x": 1.0}, sabit=1.0, oranli={"x": ("b", 2.0)}),
                  Tesis("b", {"y": 1.0}, sabit=1.0, oranli={"y": ("a", 2.0)})], {"a": 1.0, "b": 1.0}, FiyatKaynagi())
    s = maliyet_cozucu.coz(["a", "b"], t.dogrudan, t.ic_tuketim, t.uretim, {}, t.x_bag)
    assert s.blocker and "kapanmaz" in s.blocker[0]


def test_zincir_x_bag_ile_iki_ay():
    urunler = ["buhar_x", "et", "pe", "pg"]
    aylar = []
    for p in ({"buhar_x": 4.0, "et": 10.0, "pe": 8.0}, {"buhar_x": 5.0, "et": 9.0, "pe": 7.0}):
        t = tesis_ay(_tesisler(), p, FK)
        aylar.append(maliyet_zincir.AyGirdi(t.dogrudan, t.ic_tuketim, t.uretim, satis={"pe": 6.0}, x_bag=t.x_bag))
    out = maliyet_zincir.coz_zincir(urunler, {"et": (2.0, 30.0)}, aylar)
    assert len(out) == 2 and not out[0].blocker and not out[1].blocker
    # ikinci ayın açılışı birinci ayın kapanışı
    assert abs(out[1].stok["et"].bop_qty - out[0].stok["et"].eop_qty) < 1e-12
    assert abs(out[1].stok["et"].bop_value - out[0].stok["et"].eop_value) < 1e-12

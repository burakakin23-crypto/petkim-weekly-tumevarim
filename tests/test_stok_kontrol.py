"""Eksi stok kontrolü – testler kendi küçük verisini üretir (uydurma değerler)."""
from src.model_kod import stok_kontrol


class _H:
    def __init__(self, sayfalar):
        self.s = sayfalar

    def cell(self, sh, ref):
        f, v = self.s[sh].get(ref, (None, None))
        if isinstance(f, str) and f.startswith("=V") and f[2:].isdigit():
            return self.cell(sh, f[1:])
        return v


def _model(kapanis_a, kapanis_b):
    c = {
        "C2": (None, "Inventory EoP - Volume"),
        "D4": (None, "Ürün A EoP"), "V4": ("=V14", None),
        "D5": (None, "Ürün B EoP"), "V5": ("=V24", None),
        "D6": (None, "0 EoP"), "V6": (None, -5.0),                 # boş blok: sayılmaz
        "C8": (None, "Inventory EoP - Monetary Value"),
        "D9": (None, "Ürün A EoP"), "V9": (None, -99.0),           # tutar bölümü: bakılmaz
        "D10": (None, "Ürün A BoP"), "V10": (None, 10.0),
        "D11": (None, "Ürün A Production"), "V11": (None, 5.0),
        "D13": (None, "Ürün A Sales"), "V13": (None, 15.0 - kapanis_a),
        "D14": (None, "Ürün A EoP"), "V14": (None, kapanis_a),
        "D20": (None, "Ürün B BoP"), "V20": (None, 1.0),
        "D23": (None, "Ürün B Sales"), "V23": (None, 1.0 - kapanis_b),
        "D24": (None, "Ürün B EoP"), "V24": (None, kapanis_b),
    }
    return {"M-Inv": c}


def test_eksi_yok():
    s = _model(3.0, 0.0)
    b = stok_kontrol.negatif_stoklar(_H(s), s, "V")
    assert [i.code for i in b] == ["stok_eksi_yok"] and b[0].severity == "Info"


def test_eksi_kalem_bildirilir_hareketleriyle():
    s = _model(3.0, -2.0)
    b = stok_kontrol.negatif_stoklar(_H(s), s, "V")
    assert [i.code for i in b] == ["stok_eksi"] and b[0].severity == "Warning"
    assert b[0].data["kalem"] == "Ürün B" and b[0].data["kapanis"] == -2.0
    assert list(b[0].data["hareket"]) == ["Ürün B BoP", "Ürün B Sales", "Ürün B EoP"]
    assert "2" not in b[0].message                                  # rakam bulgu metnine yazılmaz


def test_kayan_nokta_artigi_eksi_sayilmaz():
    s = _model(-1e-9, 0.0)
    assert [i.code for i in stok_kontrol.negatif_stoklar(_H(s), s, "V")] == ["stok_eksi_yok"]


def test_sayfa_ya_da_bolum_yoksa_sessiz_gecmez():
    assert stok_kontrol.negatif_stoklar(_H({}), {}, "V")[0].code == "stok_kontrol_yapilamadi"
    s = {"M-Inv": {"D4": (None, "Ürün A EoP"), "V4": (None, 1.0)}}
    assert stok_kontrol.negatif_stoklar(_H(s), s, "V")[0].code == "stok_kontrol_yapilamadi"


def test_acilis_hucresi_bulunur():
    s = _model(3.0, -2.0)
    c = s["M-Inv"]
    c["V20"] = ("=IF(V$5='Controls'!$F$27,$F18,U24)", 1.0)
    c["F18"] = ("='Inv Inputs'!F72", 1.0)
    s["Inv Inputs"] = {"F72": (None, 1.0), "G72": (None, 0.0)}

    class H(_H):
        def cell(self, sh, ref):
            if sh == "M-Inv" and ref == "V20":
                return 1.0
            return super().cell(sh, ref)
    b = stok_kontrol.negatif_stoklar(H(s), s, "V")
    d = b[0].data
    assert (d["acilis_sayfa"], d["acilis_hucre"], d["acilis_birim_maliyeti_var"]) == ("Inv Inputs", "F72", False)


def test_alim_hucresi_bulunur():
    s = _model(3.0, -2.0)
    c = s["M-Inv"]
    c["E18"] = (None, 777.0)                                       # kalem kodu (blok başlığı)
    c["D21"] = (None, "Ürün B Purchase")
    c["V21"] = ("=INDEX('M-Purchases'!V$5:V$9,MATCH($E18,'M-Purchases'!$E$5:$E$9,0))", 0.0)
    c["D26"] = (None, "Ürün B Purchase Cost per Unit")
    c["V26"] = (None, 12.0)
    s["M-Purchases"] = {"E6": (None, 111.0), "E8": (None, 777.0)}

    class H(_H):
        def cell(self, sh, ref):
            f, v = self.s[sh].get(ref, (None, None))
            return v if (sh != "M-Inv" or not (isinstance(f, str) and f.startswith("=INDEX"))) and not (
                isinstance(f, str) and f.startswith("=V")) else (self.cell(sh, f[1:]) if f.startswith("=V") else 0.0)
    d = stok_kontrol.negatif_stoklar(H(s), s, "V")[0].data
    assert (d["alim_sayfa"], d["alim_hucre"], d["alim_fiyati_var"]) == ("M-Purchases", "V8", True)

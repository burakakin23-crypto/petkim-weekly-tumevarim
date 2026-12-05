from src.model_kod.hesapci import Hesapci
from src.model_kod.tesis_oku import oku


def test_tesis_toplami_satirlardan_kurulur():
    c = {
        "D1": (None, "Q Production"), "V1": (None, 10.0),
        # tüketim, fiyat, maliyet
        "D2": (None, "ham Consumption"), "V2": ("=V$1 * V9", None), "V9": (None, 2.0),
        "D3": (None, "ham Consumption & Sales Cost per Unit"), "V3": ("=IFERROR(INDEX('M-Inv'!V$1:V$2,1),0)", None),
        "V4": ("=V3 * V2", None),
        "D5": (None, "Raw Material Cost"), "V5": ("=V30", None),
        "D6": (None, "Fixed Costs"), "V6": ("=V31", None),
        "D7": (None, "By Product Cost"), "V7": ("=V32 * -1", None),
        "V30": ("=SUM(V4:V4)", None), "V31": (None, 7.0),
        "V32": ("=SUM(V12:V12)", None), "D12": (None, "yan"), "V12": ("=V13 * V14", None), "V13": (None, 0.5), "V14": (None, 4.0),
        "D20": (None, "Total Production Cost"), "V20": ("=SUM(V5:V7)", None),
        "D22": (None, "Production Cost per Unit"), "V22": ("=IFERROR(V20 / V1,)", None),
    }
    s = {"M- OC": c, "M-Inv": {"V1": (None, 3.0)}}
    h = Hesapci(s, list(s))
    t = oku(h, c, "V")
    assert len(t) == 1 and t[0].ad == "Q" and t[0].uretim == 10.0
    assert abs(t[0].yeniden_toplam() - t[0].toplam) < 1e-12
    st = t[0].satirlar[0]
    assert st.kalem == "ham" and st.katsayi == 2.0 and st.fiyat == 3.0 and t[0].sabit == 7.0 and t[0].yan == [("yan", 4.0, 0.5)]


def test_zincir_kaynagi():
    from src.model_kod.tesis_oku import zincir_kaynagi
    s = {"A": {"V1": ("='B'!V5", None), "V2": (None, 3.0), "V3": ("=V1*2", None)},
         "B": {"V5": ("='[33]G'!V5", 1.0)}}
    assert zincir_kaynagi(s, "A", "V1", girdi_kitaplari=("33",)) == "girdi"
    assert zincir_kaynagi(s, "A", "V2") == "model_hucresi"
    assert zincir_kaynagi(s, "A", "V3") == "model_formulu"
    s["B"]["V6"] = ("='[7]H'!V1", 1.0)
    s["A"]["V4"] = ("='B'!V6", None)
    assert zincir_kaynagi(s, "A", "V4", girdi_kitaplari=("33",)) == "dis_kitap"


def test_girdi_kitabi_icerikten():
    from src.model_kod.tesis_oku import girdi_kitaplari_bul
    s = {"M-Op Inputs": {"V1": ("='[4]X'!V1", 0), "V2": ("='[4]X'!V2", 0), "V3": ("='[9]Y'!V3", 0)}}
    assert girdi_kitaplari_bul(s) == ("4",)


def test_zincirli_fiyat_kaynagi_ad_listesinden():
    zincir = ("=IFERROR(INDEX('M-Purchases'!V$1:V$2,MATCH($D9,'M-Purchases'!$D$1:$D$2,0)),"
              "IFERROR(INDEX('M-Purchases'!V$3:V$4,MATCH($D9,'M-Purchases'!$D$3:$D$4,0)),"
              "IFERROR(INDEX('M-Inv'!V$1:V$2,MATCH($D3,'M-Inv'!$D$1:$D$2,0)),0)))").replace("$1:V$2,MATCH", "$1:V$2,MATCH")
    zincir = zincir.replace("'M-Purchases'!$D$1:$D$2", "'M-Purchases'!$D$380:$D$381").replace("'M-Purchases'!V$1:V$2", "'M-Purchases'!V$380:V$381")
    c = {
        "D1": (None, "Q Production"), "V1": (None, 4.0),
        "D2": (None, "kim Consumption"), "V2": ("=V$1 * V9", None), "V9": (None, 1.0), "D9": (None, "kim"),
        "D3": (None, "kim Consumption & Sales Cost per Unit"), "V3": (zincir, None),
        "V4": ("=V3 * V2", None),
        "D5": (None, "Auxiliaries and Chemcials Cost"), "V5": ("=V30", None), "V30": ("=SUM(V4:V4)", None),
        "D20": (None, "Total Production Cost"), "V20": ("=SUM(V5:V5)", None),
        "D22": (None, "Production Cost per Unit"), "V22": ("=IFERROR(V20 / V1,)", None),
    }
    pur = {"D380": (None, "kim"), "V380": (None, 6.0), "D3": (None, "amb"), "V3": (None, 1.0)}
    s = {"M- OC": c, "M-Purchases": pur, "M-Inv": {}}
    h = Hesapci(s, list(s))
    t = oku(h, c, "V", alim=pur)[0]
    assert t.satirlar[0].kaynak == "kimyasal" and t.satirlar[0].fiyat == 6.0 and t.toplam == 24.0

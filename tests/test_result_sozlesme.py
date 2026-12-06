"""Result satır sözleşmesi – sentetik."""
from src import result_sozlesme as rs
from src.bridge import MODEL


def test_sozlesme_rolleri_ve_kapi():
    kopru = {"lines": [{"label": "Revenue", "ref": "AE5", "terms": [
        {"source": MODEL, "text": "[1]M-PL!V10", "value": 5.0, "sign": 1},
        {"source": "Up.xlsx", "text": "[2]Ozet!C3", "value": -1.0, "sign": -1},
        {"source": "Kayip.xlsx", "text": "[3]X!A1", "value": 1.0, "sign": 1},
        {"source": "Result dosyası (PL)", "text": "AF5", "value": 1.0, "sign": 1}]}]}
    ext = {1: ["M-PL"], 2: ["Ozet", "Detay"], 3: ["X"]}
    paket = {"up_dosyasi.xlsx": {"Ozet", "Detay", "Ek"}}
    s = rs.sozlesme(kopru, ext, paket)
    roller = [t["rol"] for t in s[0]["terimler"]]
    assert roller == ["model", "kaynak_pakette", "kaynak_paket_disi", "elle_terim"]
    assert s[0]["terimler"][1]["paket_dosyasi"] == "up_dosyasi.xlsx" and s[0]["terimler"][1]["isaret"] == -1
    k = rs.kapi_yapraklari(s)
    assert [y["sinif"] for y in k["Result: Revenue"]] == ["model_hucresi", "girdi", "paket_disi", "elle"]
    o = rs.ozet(s)
    assert o["rol"]["model"] == 1 and o["paket_disi_kaynaklar"] == ["Kayip.xlsx"] and "metin" not in str(o)


def test_genel_sayfa_adi_eslenmez():
    kopru = {"lines": [{"label": "COGS", "ref": "AE6", "terms": [{"source": "P.xlsx", "text": "[4]Sheet1!B2", "value": 1.0, "sign": 1}]}]}
    s = rs.sozlesme(kopru, {4: ["Sheet1"]}, {"raw.xlsx": {"Sheet1", "Veri"}})
    assert s[0]["terimler"][0]["rol"] == "kaynak_belirsiz"


def test_kayit_yapisi_rakamsiz_ve_yapi_farki():
    soz = [{"satir": "Revenue", "hucre": "AE5", "terimler": [
        {"isaret": 1, "kaynak": MODEL, "rol": "model", "paket_dosyasi": "", "metin": "[1]M-PL!$V$10"},
        {"isaret": -1, "kaynak": "Up.xlsx", "rol": "kaynak_paket_disi", "paket_dosyasi": "", "metin": "'[2]Özet S'!C3"},
        {"isaret": 1, "kaynak": "Result dosyası (PL)", "rol": "elle_terim", "paket_dosyasi": "", "metin": "7.25"}]}]
    k = rs.kayit_yapisi(soz, lambda sh, r: "Sales" if (sh, r) == ("M-PL", 10) else None, {2: ["Özet S", "Detay"]})
    assert k[0]["terimler"][0] == {"isaret": 1, "rol": "model", "sayfa": "M-PL", "pl_satiri": "Sales"}
    assert k[0]["terimler"][1] == {"isaret": -1, "rol": "duzeltme_kaynagi", "sayfa": "Özet S",
                                   "kaynak_imzasi": rs.imza(["Özet S", "Detay"])}
    assert rs.imza(["Detay", "Özet S"]) == rs.imza(["Özet S", "Detay"]) and rs.imza(["x"]).isalpha()
    assert k[0]["terimler"][2]["sayfa"] == "" and "Up.xlsx" not in str(k)
    assert "7.25" not in str(k)
    assert rs.yapi_farki(k, k) == []
    k2 = [{"satir": "Revenue", "terimler": k[0]["terimler"][:2]}, {"satir": "COGS", "terimler": []}]
    f = rs.yapi_farki(k, k2)
    assert f[0] == "yeni satır: COGS" and f[1].startswith("terim kalktı: Revenue") and len(f) == 2

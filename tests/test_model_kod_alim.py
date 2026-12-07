from src.model_kod.alim import ihtiyac, siniflandir


def test_ihtiyac():
    assert ihtiyac(5, 2, 3) == 4
    assert ihtiyac(1, 0, 3) == 0
    assert ihtiyac(5, 2, 3, acilis=1) == 3


def test_siniflandir():
    assert siniflandir("=IF(SUM('M-Inv'!V9,-'M-Inv'!V8)>0,SUM('M-Inv'!V9,-'M-Inv'!V8),0)") == "ihtiyac"
    assert siniflandir("='[7]M-Purchases'!V9") == "dis"
    assert siniflandir("=U9") == "devir"
    assert siniflandir("=1+2") == "sabit"
    assert siniflandir(None, 3.5) == "sabit"
    assert siniflandir(None, None) == "bos"
    assert siniflandir("=IFERROR(SUMIF('M- OC'!$D$1:$D$9,$D9 & \" Consumption\",'M- OC'!V$1:V$9),0)") == "tuketim"

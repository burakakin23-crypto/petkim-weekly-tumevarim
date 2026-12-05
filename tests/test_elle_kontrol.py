from src.model_kod import elle_kontrol


def test_esit():
    assert elle_kontrol._esit(1.0, 1.0 + 1e-9) and not elle_kontrol._esit(1.0, 1.1)

"""Model Alt Çalışması'nın girdilerden (RAW) üretilmesi.

Akış: örnek bir Model Alt dosyasından tarif öğrenilir (`ogren.py`), tarif repoda rakamsız durur
(`config/model_alt_tarif.json`); haftalık koşuda tarif RAW dosyalarına uygulanır (`uret.py`).
RAW hücreleri adresle değil etiketle bulunur (`konum.py`). Tarifte rakam yoktur; yalnız etiket,
formül biçimi ve kaynak türü. Girdilerden gelmeyen değerler ("şablon") koşuda aylık modelden okunur.
"""

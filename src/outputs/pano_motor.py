"""Pano – Motor A (Python yolu) sonucundan; Financial Results gerekmez. Koşu her Python yolu koşusunda üretir.

Kaynak yalnız Motor A'nın hesapladığı model hücreleridir: P&L (S07) M-PL'nin ana satırları, üretimden satış
(S09) M-PL gelir ve satış maliyeti satırları + M- OC satış miktarları, ticari ürünler (S10) M-PL "Trade Goods"
bölümü + M-Traded G.Calc miktarları. Ürün gruplaması modelin kendi fabrika başlıklarıdır.
Bütçe kolonları ve yönetim sunumunun S07 düzeni (#99: Waterfall eşlemesi teyit edilince) henüz yok; pano bunu
açıkça yazar. Elle bloklarla doğrulama sekmesi, elle bloklar main'e girince görünür.
Rakamlı çıktı yalnız _runs/ altına yazılır; bu dosya rakam içermez.

Kullanım: python -m src.outputs.pano_motor --model MODEL.xlsx --source GIRDI.xlsx … --year Y --month M --version "…" --out _runs/<koşu>/pano.html
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
from collections import defaultdict
from pathlib import Path

import yaml

from ..model_kod.hesapci import XErr
from .pano import AYLAR, CONFIG

SABLON = Path(__file__).with_name("pano_motor_sablon.html")


def _sayi(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _etiketler(cells: dict, kolon: str = "D") -> list[tuple[int, str]]:
    return sorted((int(k[len(kolon):]), " ".join(v.split())) for k, (_, v) in cells.items()
                  if re.fullmatch(rf"{kolon}\d+", k) and isinstance(v, str) and v.strip())


def _hammadde(h, sayfalar, kolon, m):
    """M-Inv özetinin "Raw Materials" alt bölümündeki her hammadde → kendi stok bloğu (stok.OFS düzeni)."""
    from ..model_kod.stok import OFS
    inv = sayfalar.get(m.get("stok_sayfasi", "M-Inv"), {})
    sh = m.get("stok_sayfasi", "M-Inv")
    et = _etiketler(inv)
    bas = next((r for r, ad in et if ad == "Raw Materials"), None)
    if bas is None:
        return None
    son = next((r for r, ad in et if r > bas and ad in ("By Products", "Utilities", "Products")), None)
    out = []
    for r, ad in et:
        if not (bas < r < (son or bas)) or not ad.endswith(" EoP"):
            continue
        f = inv.get(f"{kolon}{r}", (None, None))[0] or ""
        mm = re.fullmatch(rf"={kolon}(\d+)", f)
        if not mm:
            continue
        b = int(mm.group(1)) - OFS["eop"]               # bloğun başlık satırı
        v = lambda k: _sayi(h.cell(sh, f"{kolon}{b + OFS[k]}"))
        out.append({"ad": " ".join(ad[:-4].split()), "tuketim": v("cons"), "birim": v("uc"), "tutar": v("v_cons"),
                    "alim": v("purch"), "alim_fiyat": v("uc_purch"),
                    "olcu": inv.get(f"H{b + OFS['cons']}", (None, None))[1]})
    return sorted(out, key=lambda x: -(x["tutar"] or 0.0))


# tesis bloklarında bölüm adları tesisten tesise yazımca farklı ("Fuels Cost" / "Fuels Costs"); anahtar sözcükle birleşir
_BOLUM = {"raw material": "Hammadde", "fuel": "Yakıt", "packaging": "Ambalaj", "auxiliar": "Kimyasal", "utilit": "Utility"}


def _tesisler(h, sayfalar, kolon):
    from ..model_kod.tesis_oku import oku
    if "M- OC" not in sayfalar:
        return None
    out = []
    for t in oku(h, sayfalar["M- OC"], kolon, alim=sayfalar.get("M-Purchases")):
        bol = {}
        for st in t.satirlar:
            ad = _BOLUM.get(next((k for k in _BOLUM if k in st.bolum.lower()), ""), st.bolum)
            bol[ad] = bol.get(ad, 0.0) + st.tutar
        kredi = sum(q * p for _, q, p in t.yan)
        out.append({"ad": t.ad, "uretim": t.uretim, "bolumler": bol, "sabit": t.sabit, "kredi": kredi,
                    "toplam": t.toplam, "birim": t.toplam / t.uretim if t.uretim else None,
                    "tutarli": abs(t.yeniden_toplam() - t.toplam) <= 1e-6 * max(1.0, abs(t.toplam))})
    return out


_ISKELE_AD = {
    "tuketim_miktari_girdiden": "Tüketim miktarı – girdiden (Model Alt)",
    "model_hucresi_tuketim_miktari": "Tüketim miktarı – model hücresi",
    "yan_urun_miktari_girdiden": "Yan ürün miktarı – girdiden",
    "model_hucresi_yan_urun_miktari": "Yan ürün miktarı – model hücresi",
    "uretim_girdiden": "Tesis üretimi – girdiden",
    "model_hucresi_uretim": "Tesis üretimi – model hücresi",
    "model_hucresi_sabit_fiyatli_tutar": "Kimyasal / ambalaj tüketim tutarı – model hücresi",
    "model_hucresi_sabit_gider": "Sabit gider – model hücresi",
    "model_hucresi_m_cp_sabit_fiyat": "Döngü dışı fiyatlı M-CP kalemi – model hücresi",
    "alim_girdiden": "Alım miktarı/fiyatı – girdiden",
    "alim_elle_kuralla": "Alım miktarı – elle kural (ihtiyaç)",
    "alim_model_hucresi": "Alım miktarı/fiyatı – model hücresi (devir, elle değer)",
    "alim_bos_ya_da_diger": "Alım – boş satır",
    "sabit_taninan": "M-CP sabit fiyat – tanınan biçim",
    "sabit_taninmayan_formul": "M-CP sabit fiyat – tanınmayan biçim",
    "stok_paydasi_sifir": "Hareketsiz stok bloğu",
    "m_cp_disi_yan_urun": "M-CP dışı yan ürün",
    "stok_blogu_olmayan_tuketim": "Stok bloğu olmayan tüketim",
}


def _iskele_etiketli(sayac):
    if not sayac:
        return None
    return {_ISKELE_AD.get(k, k): v for k, v in sayac.items()}


def _elle_dogrulama(h, sayfalar, kolon, cfg, m):
    """Elle bloklarla doğrulama ve EBITDA köprüsü. Elle bloklar main'de yoksa sekme gösterilmez (None, None);
    çalışıp hata verirse pano yine üretilir ama hata sekmede yazılır (sessiz değil)."""
    try:
        from ..model_kod.elle_kontrol import ebitda_koprusu, kontrol
    except ImportError:
        return None, None
    try:
        from ..engine_a.py_motor import ad_degeri
        from ..model_kod.hesapci import col2n, n2col
        tol = ad_degeri(h, cfg.get("tolerance_name", "Tolerance")) if isinstance(cfg, dict) else None
        dogrulama = kontrol(h, sayfalar, kolon, float(tol) if isinstance(tol, (int, float)) else 1e-3)
        onceki = [n2col(c) for c in range(1, col2n(kolon) + 1) if h.cell(m["pl_sheet"], f"{n2col(c)}4") == "Forecast"]
        return dogrulama, ebitda_koprusu(h, sayfalar, kolon, onceki)
    except Exception as e:
        return [{"blok": "Elle kontrol çalışmadı", "toplam": 0, "esit": 0, "not": f"{type(e).__name__}: {e}", "bulgular": []}], None


def kopru_bilesenleri(pl: list[dict], toplamlar: list[str], ebitda: str = "EBITDA") -> list[dict]:
    """EBITDA'yı veren P&L bileşenleri ve işaretleri (koşudan koşuya köprü için). Toplam satırları dışındakiler +1;
    toplamla tutmayan tek satır (amortisman gibi) için işaret EBITDA'yı kapatan işarettir. Hiçbir işaret kapatmazsa
    bileşenler yine verilir; panoda kalan "açıklanamadı" diye görünür (sessiz değil)."""
    v = {r["ad"]: r["lf"] for r in pl}
    if v.get(ebitda) is None:
        return []
    adaylar = [ad for ad in v if ad not in toplamlar and ad != ebitda and v[ad] is not None]
    tol = 1e-9 * max(1.0, abs(v[ebitda]))
    if abs(sum(v[a] for a in adaylar) - v[ebitda]) <= tol:
        return [{"ad": a, "isaret": 1} for a in adaylar]
    for tek in adaylar:
        geri = sum(v[a] for a in adaylar if a != tek)
        for isaret in (1, -1):
            if abs(geri + isaret * v[tek] - v[ebitda]) <= tol:
                return [{"ad": a, "isaret": isaret if a == tek else 1} for a in adaylar]
    return [{"ad": a, "isaret": 1} for a in adaylar]


def build_data(h, sayfalar: dict, kolon: str, year: int, month: int, issues, cfg: dict) -> dict:
    m = cfg["motor"]
    pl = m["pl_sheet"]
    et = _etiketler(sayfalar[pl])
    satir = {}
    for r, ad in et:
        satir.setdefault(ad, r)
    deger = lambda r: _sayi(h.cell(pl, f"{kolon}{r}"))

    pl_rows = [{"ad": ad, "lf": (None if ad not in satir or deger(satir[ad]) is None else deger(satir[ad]) / 1e6),
                "toplam": ad in m["toplam_satirlari"]} for ad in m["pl_rows"]]

    # miktarlar: "<ürün> Domestic/Export - Sales Quantity"
    miktar = defaultdict(float)
    for sh in m["miktar_sayfalari"]:
        for r, ad in _etiketler(sayfalar.get(sh, {})):
            mm = re.fullmatch(r"(.+?) (?:Domestic|Export) - Sales Quantity", ad)
            if mm:
                miktar[(sh, mm.group(1))] += _sayi(h.cell(sh, f"{kolon}{r}")) or 0.0

    # gelir ve maliyet bölümleri: fabrika başlığı → ürün satırları
    son_gelir, son_maliyet = satir[m["satis_bolumu_sonu"]], satir[m["maliyet_bolumu_sonu"]]
    def bolum(bas, son, ek):
        out, baslik = defaultdict(dict), None
        for r, ad in et:
            if not (bas < r < son):
                continue
            if ad.endswith(ek):
                out[baslik][ad[: -len(ek)]] = r
            elif not ad.startswith("USD"):
                baslik = ad
        return out
    gelir = bolum(0, son_gelir, " - Sales Revenue")
    maliyet = bolum(son_gelir, son_maliyet, " - Cost of Sales")

    def urun(fab, ad, ticari):
        ciro = deger(gelir[fab][ad]) or 0.0
        smm_r = maliyet.get(fab, {}).get(ad)
        smm = deger(smm_r) if smm_r else None
        sh = m["miktar_sayfalari"][1 if ticari else 0]
        hacim = miktar.get((sh, ad))
        brut = None if smm is None else ciro + smm            # modelde maliyet eksi işaretli
        return {"ad": ad, "hacim": hacim, "ciro": ciro, "smm": None if smm is None else -smm, "brut": brut,
                "fiyat": ciro / hacim if hacim else None,
                "maliyet": (-smm / hacim) if hacim and smm is not None else None}

    uretim, ticari = {}, []
    for fab, urunler in gelir.items():
        if fab is None:
            continue
        liste = [urun(fab, ad, fab == m["ticari_baslik"]) for ad in urunler]
        liste = [u for u in liste if u["ciro"] or u["smm"] or u["hacim"]]
        if fab == m["ticari_baslik"]:
            ticari = liste
        elif liste:
            uretim[fab] = liste
    hammadde = _hammadde(h, sayfalar, kolon, m)
    tesisler = _tesisler(h, sayfalar, kolon)
    dogrulama, kopru_elle = _elle_dogrulama(h, sayfalar, kolon, cfg, m)
    get = lambda ad: next((r["lf"] for r in pl_rows if r["ad"] == ad), None)
    toplam_ciro = sum(u["ciro"] for g in uretim.values() for u in g) + sum(u["ciro"] for u in ticari)
    toplam_smm = sum(u["smm"] or 0.0 for g in uretim.values() for u in g) + sum(u["smm"] or 0.0 for u in ticari)
    mutabakat = []
    ts, tc = get(m["satis_bolumu_sonu"]), get(m["maliyet_bolumu_sonu"])
    if ts:
        mutabakat.append(f"Ürün satırlarının cirosu toplam satışların %{100 * toplam_ciro / 1e6 / ts:.1f}'i")
    if tc:
        mutabakat.append(f"satış maliyetinin %{100 * -toplam_smm / 1e6 / tc:.1f}'i; kalan ürün dışı satırlar (Petlim, WPP, liman, duruş ve bakım giderleri vb.).")
    ticari_brut = sum(u["brut"] or 0.0 for u in ticari) if ticari else None
    ticari_hacim = sum(u["hacim"] or 0.0 for u in ticari) if ticari else None
    kart = [{"ad": k["ad"], "deger": (deger(satir[k["satir"]]) / 1e6 if k["satir"] in satir and deger(satir[k["satir"]]) is not None else None),
             "birim": "mUSD"} for k in m["kartlar"]]
    kart += [{"ad": "Ticari brüt kâr", "deger": None if ticari_brut is None else ticari_brut / 1e3, "birim": "kUSD"},
             {"ad": "Ticari hacim", "deger": ticari_hacim, "birim": "ton"}]
    return {
        "baslik": f"Petkim EBITDA Performance – {AYLAR[month - 1]} {year} Forecast (Motor A)",
        "pl": [{"ad": r["ad"], "lf": r["lf"]} for r in pl_rows],
        "toplam_satirlari": m["toplam_satirlari"],
        "kartlar": kart,
        "uretim": uretim,
        "gruplanmamis": [],
        "ticari": sorted(ticari, key=lambda u: -abs(u["brut"] or 0.0)),
        "kopru": None,
        "kopru_bilesen": kopru_bilesenleri([{"ad": r["ad"], "lf": r["lf"]} for r in pl_rows], m["toplam_satirlari"]),
        "mutabakat": ", ".join(mutabakat),
        "hammadde": hammadde,
        "tesisler": tesisler,
        "dogrulama": dogrulama,
        "iskele": _iskele_etiketli(next((d.get("sayac") for d in (dogrulama or []) if d.get("sayac")), None)),
        "kopru_elle": None if not kopru_elle else {
            "elle": [{"ad": k, "deger": v / 1e6, "esit": kopru_elle["elle_model_ile_esit"][k]} for k, v in kopru_elle["elle"].items()],
            "model": [{"ad": k, "deger": v / 1e6} for k, v in kopru_elle["model"].items() if v],
            "ebitda": kopru_elle["ebitda"] / 1e6, "kalan": kopru_elle["kalan"] / 1e6, "kalan_sifir": kopru_elle["kalan_sifir"]},
        "tesis_not": "Kaynak: Motor A, M- OC tesis blokları. Her tesisin toplamı satırlarından yeniden kuruldu ve modelin toplamıyla karşılaştırıldı (tutarlılık sütunu). Yan ürün kredisi toplamdan düşülür. Bütçe kolonları henüz yok.",
        "hammadde_not": "Kaynak: Motor A, model stok sayfasının (M-Inv) hammadde blokları; tüketim ağırlıklı ortalama maliyetle değerlenir. Birim, modelin etiketidir; farklı birimlerdeki miktarlar toplanmaz. Doğal gaz ve elektrik gibi kalemlerde miktar büyüklüğü etiketle uyumsuz görünebilir: birim ekibe sorulacak (açık soru adayı). Bütçe kolonları henüz yok.",
        "ticari_not": "Kaynak: Motor A, M-PL Trade Goods bölümü ve ticari hesap sayfasının satış miktarları. Bütçe kolonları henüz yok.",
        "notlar": ["Kaynak: Motor A (Python yolu); Financial Results kullanılmadı.",
                   "Ürün grupları modelin fabrika başlıklarıdır.",
                   "Bütçe kolonları henüz yok; yönetim sunumunun S07 düzeni Waterfall eşlemesi teyit edilince gelecek (#99).",
                   ", ".join(mutabakat)],
        "bulgular": [{"sinif": i.severity, "kod": i.code, "metin": i.message, "yer": i.location or ""} for i in issues],
        "olusturma": dt.datetime.now().strftime("%d.%m.%Y %H:%M"),
        "olusturma_iso": dt.datetime.now().isoformat(timespec="seconds"),
    }


def result_ozeti(kopru: dict | None, birim: float = 1e6) -> dict | None:
    """Köprü (src/bridge.py) çıktısından Result sayfasının verisi; tutarlar mn USD (result birimi × birim / 1e6)."""
    if not kopru or not kopru.get("steps"):
        return None
    st, k = kopru["steps"], birim / 1e6
    x = lambda v: None if v is None else v * k
    return {"model_ebitda": x(st.get("model_ebitda")), "motor_a_farki": x(st.get("motor_a_farki")),
            "tasinmayan_model": x(st.get("result_satirlarina_tasinmayan_model")),
            "duzeltmeler": {a: v * k for a, v in (st.get("duzeltmeler") or {}).items()},
            "result_ebitda": x(st.get("result_ebitda")), "kalan": x(st.get("aciklanamayan_kalan")),
            "kalan_sifir": any(getattr(i, "code", "") == "kopru_kapandi" for i in kopru.get("issues", [])),
            "zincir_kapali": None if st.get("model_ebitda") is None else abs(
                st["model_ebitda"] + (st.get("result_satirlarina_tasinmayan_model") or 0.0)
                + sum((st.get("duzeltmeler") or {}).values()) + (st.get("aciklanamayan_kalan") or 0.0)
                - (st.get("result_ebitda") or 0.0)) <= 1e-9 * max(1.0, abs(st.get("result_ebitda") or 0.0)),
            "satirlar": [{"ad": l["label"], "deger": l["value"] * k,
                          "terimler": [{"kaynak": t["source"], "deger": t["value"] * k} for t in l["terms"]]}
                         for l in kopru.get("lines", [])],
            "not": "Kaynak: Financial Results EBITDA satırlarının formülleri (köprü). Model terimleri modelin kayıtlı değeridir; "
                   "düzeltmelerin hesaplanan / yönetim ayrımı kararlaştırılmadı, kaynak adıyla gösterilir."}


def _diger_kosular(klasor: Path) -> list[dict]:
    """Aynı _runs/ klasöründeki diğer koşuların pano özetleri (kıyas seçicisi için); özeti olmayan koşu atlanır."""
    import json
    out = []
    for oz in sorted(klasor.parent.glob("*/ozet.json")):
        if oz.parent == klasor:
            continue
        try:
            d = json.loads(oz.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not d.get("kopru_bilesen"):
            d["kopru_bilesen"] = kopru_bilesenleri(d.get("pl", []), d.get("toplam_satirlari", []))
        d.setdefault("id", oz.parent.name)
        d.setdefault("label", f"{oz.parent.name}")
        out.append(d)
    return out


def onceki_panodan(yol) -> list[dict]:
    """Önceki koşunun pano.html'inden içine gömülü koşu özetleri (o koşu ve onun taşıdığı eski koşular).
    Okunamazsa ValueError; çağıran bulgu yazar (sessiz geçmez)."""
    import json
    metin = Path(yol).read_text(encoding="utf-8")
    m = re.search(r"const D=(\{.*?\});\n", metin, re.S)
    if not m or "runs" not in m.group(1)[:200] and '"runs"' not in m.group(1):
        raise ValueError("Petkim panosu değil ya da veri bölümü bulunamadı")
    paket = json.loads(m.group(1))
    kosular = paket.get("runs") or []
    for d in kosular:
        d["yuklenen"] = True
        if not d.get("kopru_bilesen"):
            d["kopru_bilesen"] = kopru_bilesenleri(d.get("pl", []), d.get("toplam_satirlari", []))
    return [dict(d, _pano_current=(d.get("id") == paket.get("current"))) for d in kosular]


def _zaman(d: dict) -> str:
    if d.get("olusturma_iso"):
        return d["olusturma_iso"]
    try:
        return dt.datetime.strptime(d.get("olusturma", ""), "%d.%m.%Y %H:%M").isoformat(timespec="seconds")
    except ValueError:
        return ""


def _kosu_no(ad: str) -> tuple:
    m = re.search(r"_run(\d+)$", ad)
    return (re.sub(r"_run\d+$", "", ad), int(m.group(1)) if m else 0)


def _birlestir(veri: dict, yerel: list[dict], yuklenen: list[dict]) -> list[dict]:
    """Bu koşu + bu oturumdaki koşular + yüklenen panolardaki koşular; aynı kimlik bir kez (bu koşu, sonra yerel öncelikli).
    Yüklenen bir koşunun kimliği bu koşununkiyle çakışırsa kimliğine ek konur (iki ayrı koşu karışmaz)."""
    out, gorulen = [veri], {veri["id"]}
    for d in yerel + yuklenen:
        kimlik = d.get("id") or ""
        if kimlik in gorulen:
            if d.get("yuklenen") and kimlik == veri["id"] and not any(x.get("id") == kimlik + "_onceki" for x in out):
                d = dict(d, id=kimlik + "_onceki", label=f"{d.get('label', kimlik)} (önceki sohbet)")
            else:
                continue
        gorulen.add(d["id"])
        out.append(d)
    return out


def render(veri: dict, kosular: list[dict]) -> str:
    """Tek dosyalık pano: bu koşu + kıyas için diğer koşular (STAR panosunun iskeleti; rakam şablonda yok).
    Varsayılan kıyas: yüklenen bir pano varsa onun kendi koşusu; yoksa aynı aydaki bir önceki koşu."""
    import json
    sirala = lambda d: (_zaman(d), _kosu_no(d["id"]))
    kosular = sorted([d for d in kosular if d is not veri], key=sirala) + [veri]   # bu koşu her zaman en sonda
    yuklenen_bas = [d for d in kosular if d.get("_pano_current")]
    if yuklenen_bas:
        taban = yuklenen_bas[-1]
    else:
        onceki = kosular[:-1]
        ayni_ay = [d for d in onceki if _kosu_no(d["id"])[0] == _kosu_no(veri["id"])[0]]
        taban = (ayni_ay or onceki or [None])[-1]
    for d in kosular:
        d.pop("_pano_current", None)
    paket = {"current": veri["id"], "base": taban["id"] if taban else None, "runs": kosular}
    return SABLON.read_text(encoding="utf-8").replace(
        "/*VERI*/null", json.dumps(paket, ensure_ascii=False, default=lambda o: None).replace("</", "<\\/"))


def _etiket_onbellegi_yenile(h, sayfalar: dict, kolonlar: str = "ABCDE") -> None:
    """Etiket kolonlarındaki formül hücrelerinin önbelleğini hesaplanan değerle yeniler.
    (.xlsb çevirisinden gelen kopyada etiket önbellekleri bozuk olabiliyor; pano etiketleri önbellekten okur.)"""
    for sh, cells in sayfalar.items():
        for ref, (f, v) in list(cells.items()):
            if isinstance(f, str) and f.startswith("=") and ref[0] in kolonlar and not ref[1].isalpha():
                try:
                    yeni = h.cell(sh, ref)
                except Exception:
                    continue
                if isinstance(yeni, str) and yeni != v:
                    cells[ref] = (f, yeni)


def uret(ma: dict, year: int, month: int, version: str, klasor, issues=None, kopru: dict | None = None,
         girdiler: list[dict] | None = None, birim: float = 1e6,
         onceki_panolar: list | None = None) -> tuple[Path | None, str | None]:
    """Motor A (Python yolu) sonucundan pano.html ve ozet.json yazar (yalnız _runs/ altına).
    issues: koşunun bütün bulguları (verilmezse yalnız Motor A'nınkiler); kopru: Financial Results köprüsü (Result sayfası).
    Döner: (pano yolu, hata metni). Hata pano üretimini durdurur ama koşuyu durdurmaz; çağıran bulgu yazar."""
    from ..engine_a import py_motor
    if ma.get("hesapci") is None:
        return None, "Motor A hesap sonucu yok"
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    tum = ma.get("issues", []) if issues is None else issues
    _etiket_onbellegi_yenile(ma["hesapci"], ma["sayfalar"])
    data, hata = py_motor.buyuk_yiginda(
        lambda: build_data(ma["hesapci"], ma["sayfalar"], ma["kolon"], year, month, tum, cfg))
    if hata is not None or data is None:
        return None, f"{type(hata).__name__}: {hata}" if hata else "pano verisi üretilmedi"
    klasor = Path(klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    data.update(id=klasor.name, label=f"{klasor.name}", surum=version, result=result_ozeti(kopru, birim),
                girdiler=girdiler or [])
    yuklenen = []
    for yol in onceki_panolar or []:
        try:
            yuklenen += onceki_panodan(yol)
        except (OSError, ValueError) as e:
            data["bulgular"].append({"sinif": "Warning", "kod": "onceki_pano_okunamadi",
                                     "metin": f"önceki pano kıyas için okunamadı: {e}", "yer": Path(yol).name})
    out = klasor / "pano.html"
    out.write_text(render(data, _birlestir(data, _diger_kosular(klasor), yuklenen)), encoding="utf-8")
    import json
    (klasor / "ozet.json").write_text(json.dumps(data, ensure_ascii=False, default=lambda o: None, indent=1),
                                      encoding="utf-8")
    return out, None


def main(argv=None) -> int:
    from ..engine_a import py_motor
    ap = argparse.ArgumentParser(prog="python -m src.outputs.pano_motor")
    ap.add_argument("--model", required=True)
    ap.add_argument("--source", action="append", default=[])
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--month", type=int, required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--out", required=True, help="klasör ya da …/pano.html")
    a = ap.parse_args(argv)
    ma = py_motor.calistir(a.model, a.year, a.month, sources=a.source, log=lambda x: print(x, flush=True))
    klasor = Path(a.out).parent if a.out.endswith(".html") else Path(a.out)
    yol, hata = uret(ma, a.year, a.month, a.version, klasor)
    if yol is None:
        for i in ma.get("issues", []):
            print(f"{i.severity:8} {i.code}: {i.message}")
        print(f"pano üretilmedi: {hata}")
        return 1
    print(f"yazıldı: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

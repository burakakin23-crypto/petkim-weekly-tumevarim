"""Küçük Excel formül hesaplayıcısı (bağımsız Motor A için).

Kayıtlı modelin formüllerini Python'da hesaplar; LibreOffice gerekmez.
- `sayfalar`: {sayfa: {hücre: (formül|None, değer)}} – modelden okunan formül ve önbellek değerleri.
- `hesaplanan`: formülü hesaplanacak sayfalar; diğer sayfaların hücreleri önbellek değeriyle okunur.
- `sabitle`: {(sayfa, hücre): değer} – hücreyi verilen değere sabitler (ör. döngü yapıştırma alanı).
Desteklenen işlevler modelde kullanılan alt kümedir; bilinmeyen işlev hata verir (sessiz tahmin yok).
"""
from __future__ import annotations

import datetime as _dt
import re


# Excel tarih seri numarasının başlangıcı (1900 sisteminin artık yıl hatası dahil)
_EXCEL_SIFIR = _dt.datetime(1900, 1, 1) - _dt.timedelta(days=2)


_YOK = object()      # dis_deger: bu kitap bağlı değil


class _Dis(Exception):
    """Dış bağlantı: hücrenin önbellek değeri kullanılır (girdi)."""


class XErr(Exception):
    """Excel hata değeri (#N/A, #DIV/0!, #REF! …)."""


def col2n(c: str) -> int:
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n


def n2col(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


_TOK = re.compile(r"""\s*(?:
 (?P<str>"(?:[^"]|"")*")
|(?P<err>(?:(?:'(?:[^']|'')+'|\[\d+\][\w .\-]*|[A-Za-z_][\w .\-]*)!)?\#REF!|\#N/A|\#DIV/0!|\#VALUE!|\#NAME\?|\#NUM!|\#NULL!)
|(?P<ref>(?:(?:'(?:[^']|'')+'|\[\d+\][\w .\-]*|[A-Za-z_][\w .\-]*)!)?(?:\$?[A-Z]{1,3}\$?\d+(?::\$?[A-Z]{1,3}\$?\d+)?|\$?[A-Z]{1,3}:\$?[A-Z]{1,3}(?![\w(])))
|(?P<num>\d+(?:\.\d*)?(?:[Ee][+-]?\d+)?|\.\d+)
|(?P<fn>(?:_xlfn\.)?[A-Z][A-Z0-9.]*)\(
|(?P<name>[A-Za-z_][\w.]*)
|(?P<op><=|>=|<>|[-+*/^&=<>(),:%])
)""", re.X)


def tokenize(f: str):
    i, out = 0, []
    f = f.strip()
    while i < len(f):
        m = _TOK.match(f, i)
        if not m or m.end() == i:
            if f[i:].strip() == "":
                break
            raise ValueError(f"çözülemeyen formül parçası: {f[i:i+30]!r}")
        for k in ("str", "err", "ref", "num", "fn", "name", "op"):
            if m.group(k) is not None:
                out.append((k, m.group(k)))
                break
        i = m.end()
    return out


class Range:
    def __init__(self, ev, sheet, r1, c1, r2, c2):
        self.ev, self.sheet, self.r1, self.c1, self.r2, self.c2 = ev, sheet, r1, c1, r2, c2

    def rows(self):
        self.ev._aralikta += 1          # izlemede "aralık taraması" ile "tek hücre okuma" ayrımı için
        try:
            return [[self.ev.cell(self.sheet, f"{n2col(c)}{r}") for c in range(self.c1, self.c2 + 1)]
                    for r in range(self.r1, self.r2 + 1)]
        finally:
            self.ev._aralikta -= 1

    def flat(self):
        key = ("flat", self.sheet, self.r1, self.c1, self.r2, self.c2)
        v = self.ev.memo.get(key)
        if v is None:
            v = [x for row in self.rows() for x in row]
            if not self._kendini_iceriyor():
                self.ev.memo[key] = v
        return v

    def _kendini_iceriyor(self):
        """Hesabı süren bir hücre aralığın içindeyse önbelleğe alınmaz (döngü koruması değeri kalıcı olmasın)."""
        for sh, r, c in self.ev.akis:
            if sh == self.sheet and self.r1 <= r <= self.r2 and self.c1 <= c <= self.c2:
                return True
        return False

    def index(self):
        """Değer → konumlar (eşitlik ölçütü için; büyük/küçük harf duyarsız)."""
        key = ("idx", self.sheet, self.r1, self.c1, self.r2, self.c2)
        d = self.ev.memo.get(key)
        if d is None:
            d = {}
            vals = self.flat()
            for i, x in enumerate(vals):
                if isinstance(x, _dt.datetime):
                    x = _seri(x)
                k = x.lower() if isinstance(x, str) else (float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None)
                if k is not None:
                    d.setdefault(k, []).append(i)
            if not self._kendini_iceriyor():
                self.ev.memo[key] = d
        return d

    @property
    def shape(self):
        return self.r2 - self.r1 + 1, self.c2 - self.c1 + 1



class DisRange(Range):
    """Bağlanmış girdi kitabındaki aralık ('[n]Sayfa'!A1:B5): değerler girdiden okunur."""
    def __init__(self, ev, n, sheet, r1, c1, r2, c2):
        super().__init__(ev, f"[{n}]{sheet}", r1, c1, r2, c2)
        self.n, self.dsheet = n, sheet

    def rows(self):
        out = []
        for r in range(self.r1, self.r2 + 1):
            satir = []
            for c in range(self.c1, self.c2 + 1):
                v = self.ev.dis_deger(self.n, self.dsheet, f"{n2col(c)}{r}")
                satir.append(0.0 if v is None else v)
            out.append(satir)
        return out

    def _kendini_iceriyor(self):
        return False

def _pmt(r, n, pv, fv, typ):
    try:
        if r == 0:
            return -(pv + fv) / n
        return -(pv * (1 + r) ** n + fv) * r / ((1 + r * typ) * ((1 + r) ** n - 1))
    except ZeroDivisionError:
        raise XErr("#NUM!")


def _seri(d):
    return float((d - _EXCEL_SIFIR).days)


def _tarih(v):
    if isinstance(v, _dt.datetime):
        return v
    return _EXCEL_SIFIR + _dt.timedelta(days=int(_num(v)))


def _num(v):
    if isinstance(v, _dt.datetime):
        return float((v - _EXCEL_SIFIR).days)
    if isinstance(v, XErr):
        raise v
    if isinstance(v, bool):
        return float(v)
    if v is None or v == "":
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except ValueError:
        raise XErr("#VALUE!")


def _scalar(v):
    if isinstance(v, Arr):
        return v.ilk()
    if isinstance(v, Range):
        if v.shape == (1, 1):
            return v.ev.cell(v.sheet, f"{n2col(v.c1)}{v.r1}")
        raise XErr("#VALUE!")
    return v


def _eq(a, b):
    if isinstance(a, str) or isinstance(b, str):
        return str(a if a is not None else "").lower() == str(b if b is not None else "").lower()
    return _num(a) == _num(b)


def _crit(c):
    c = c if c is not None else ""
    if isinstance(c, str):
        m = re.match(r"(<=|>=|<>|=|<|>)(.*)", c)
        if m:
            op, val = m.groups()
            try:
                val = float(val)
            except ValueError:
                pass
        else:
            op, val = "=", c
    else:
        op, val = "=", c

    joker = isinstance(val, str) and op in ("=", "<>") and re.search(r"(?<!~)[*?]", val)
    if joker:
        desen = re.compile("^" + "".join(".*" if ch == "*" else "." if ch == "?" else re.escape(ch)
                                          for ch in re.sub(r"~([*?~])", lambda m: "\x00" + m.group(1), val)).replace("\\x00", "") + "$",
                           re.I | re.S)

    def t(x):
        try:
            if joker:
                ok = isinstance(x, str) and bool(desen.match(x))
                return ok if op == "=" else not ok
            if op == "=":
                return _eq(x, val)
            if op == "<>":
                return not _eq(x, val)
            xv, vv = _num(x), _num(val)
            return {"<": xv < vv, ">": xv > vv, "<=": xv <= vv, ">=": xv >= vv}[op]
        except XErr:
            return False
    return t


def _guvenli(f, *x):
    try:
        return f(*x)
    except XErr as e:
        return e


def _karsilastir(op, a, b):
    if isinstance(a, XErr):
        raise a
    if isinstance(b, XErr):
        raise b
    if op == "=":
        return _eq(a, b)
    if op == "<>":
        return not _eq(a, b)
    x, y = _num(a), _num(b)
    return {"<": x < y, ">": x > y, "<=": x <= y, ">=": x >= y}[op]


def _birlestir(a, b):
    for x in (a, b):
        if isinstance(x, XErr):
            raise x
    fmt = lambda x: ("" if x is None else (str(int(x)) if isinstance(x, float) and x.is_integer() else
                                         ("TRUE" if x is True else "FALSE" if x is False else str(x))))
    return fmt(a) + fmt(b)


def _bol(a, b):
    x, y = _num(a), _num(b)
    if y == 0:
        raise XErr("#DIV/0!")
    return x / y


class Arr:
    """Dizi değeri (satır × sütun); öğe XErr olabilir."""

    def __init__(self, rows):
        self.rows = rows

    @property
    def shape(self):
        return len(self.rows), (len(self.rows[0]) if self.rows else 0)

    def flat(self):
        return [v for r in self.rows for v in r]

    def ilk(self):
        return self.rows[0][0] if self.rows and self.rows[0] else None

    @staticmethod
    def yay(a, b, f):
        def boyut(x):
            return x.shape if isinstance(x, Arr) else (1, 1)

        def al(x, i, j):
            if not isinstance(x, Arr):
                return x
            h, w = x.shape
            ii = 0 if h == 1 else i
            jj = 0 if w == 1 else j
            if ii >= h or jj >= w:
                return XErr("#N/A")
            return x.rows[ii][jj]
        (ha, wa), (hb, wb) = boyut(a), boyut(b)
        h, w = max(ha, hb), max(wa, wb)
        return Arr([[_guvenli(f, al(a, i, j), al(b, i, j)) for j in range(w)] for i in range(h)])


class Hesapci:
    def __init__(self, sayfalar, hesaplanan, sabitle=None):
        self.S = sayfalar
        self.hesaplanan = set(hesaplanan)
        self.sabit = dict(sabitle or {})
        self.memo = {}
        self.adlar = {}          # tanımlı adlar: ad -> değer
        self.ad_ref = {}         # tanımlı adlar: ad -> başvuru metni (aralık)
        self._tokcache = {}
        self._maxrows = {}
        self.akis = []           # hesabı süren hücreler (sayfa, satır, sütun)
        self.dizi_hucreler = set()   # dizi formülü hücreleri (sayfa, hücre) – modelden okunur
        self.dizi = False
        self._suren = set()
        self.sayac = {"dis_onbellek": set(), "dongusel_basvuru": set()}
        self.dis_deger = None    # (kitap no, sayfa, hücre) → değer ya da _YOK
        self.dis_onbellek_kitap = {}   # kitap no → önbellekten okunan hücreler (bağlanmamış dış kitap)
        self.cur = None          # hesaplanan hücre (sayfa, satır, sütun) – ROW() için
        self.izle = None         # küme verilirse istenen her hücre (ve dış okuma) kaydedilir (EBITDA zinciri için)
        self.izle_tek = None     # izlemede yalnız tek hücre olarak (aralık taraması dışında) okunanlar
        self._aralikta = 0

    def cell(self, sheet, ref):
        ref = ref.replace("$", "")
        key = (sheet, ref)
        if self.izle is not None:
            self.izle.add(key)
            if self.izle_tek is not None and not self._aralikta:
                self.izle_tek.add(key)
        if key in self.sabit:
            return self.sabit[key]
        if key in self.memo:
            v = self.memo[key]
            if v is None and key in self._suren:
                self.sayac["dongusel_basvuru"].add(key)   # Excel'de döngüsel başvuru; 0 okunur
            return v
        f, v = self.S.get(sheet, {}).get(ref, (None, None))
        if (sheet in self.hesaplanan and isinstance(f, str) and f.startswith("=") and f.strip() != "="
                and "CELL(" not in f):      # CELL("filename") dosya adı/başlık: önbellek değeri
            self.memo[key] = None        # döngü koruması
            self._suren.add(key)
            onceki = self.cur
            m0 = re.match(r"([A-Z]+)(\d+)", ref)
            self.cur = (sheet, int(m0.group(2)), col2n(m0.group(1)))
            self.akis.append(self.cur)
            onceki_dizi, self.dizi = self.dizi, key in self.dizi_hucreler
            onceki_aralik, self._aralikta = self._aralikta, 0     # formülün kendi başvuruları kendi türüyle izlenir
            try:
                v = self.formul(f[1:], sheet)
                v = self._tek(v) if isinstance(v, Range) else _scalar(v)
            except XErr as e:
                v = e
            except _Dis as e:
                self.sayac["dis_onbellek"].add(key)   # formül içinde dış başvuru: önbellek değeri
                md = re.search(r"\[(\d+)\]", str(e))
                self.dis_onbellek_kitap.setdefault(int(md.group(1)) if md else None, set()).add(key)
            except Exception:
                self._aralikta = onceki_aralik
                self.memo.pop(key, None)
                self.cur = onceki
                self.akis.pop()
                self.dizi = onceki_dizi
                self._suren.discard(key)
                raise
            self._aralikta = onceki_aralik
            self.cur = onceki
            self.akis.pop()
            self.dizi = onceki_dizi
            self._suren.discard(key)
            if v is None:
                v = 0.0
        self.memo[key] = v
        return v

    # --- ayrıştırma (özyinelemeli iniş) ---
    def formul(self, text, sheet):
        kayit = getattr(self, "toks", None), getattr(self, "i", 0), getattr(self, "sh", None)
        toks = self._tokcache.get(text)
        if toks is None:
            toks = self._tokcache[text] = tokenize(text)
        self.toks, self.i, self.sh = toks, 0, sheet
        try:
            v = self.expr()
            if self.i != len(self.toks):
                raise ValueError(f"fazla parça: {text[:60]}")
            return v
        finally:
            self.toks, self.i, self.sh = kayit

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else (None, None)

    def take(self, val=None):
        t = self.toks[self.i]
        if val is not None and t[1] != val:
            raise ValueError(f"beklenen {val}, gelen {t[1]}")
        self.i += 1
        return t

    # --- işleçler: tek değer ya da dizi (dizi formülü hücrelerinde aralıklar dizi olur) ---
    def _ar(self, v):
        if isinstance(v, Arr):
            return v
        if isinstance(v, Range) and v.shape != (1, 1):
            return Arr(v.rows()) if self.dizi else None
        return None

    def _tek(self, v):
        """Dizi olmayan bağlamda aralık → örtük kesişim (Excel)."""
        if isinstance(v, Range) and v.shape != (1, 1):
            cur = self.cur
            if cur and cur[0] == v.sheet:
                if v.c1 == v.c2 and v.r1 <= cur[1] <= v.r2:
                    return self.cell(v.sheet, f"{n2col(v.c1)}{cur[1]}")
                if v.r1 == v.r2 and v.c1 <= cur[2] <= v.c2:
                    return self.cell(v.sheet, f"{n2col(cur[2])}{v.r1}")
            raise XErr("#VALUE!")
        return _scalar(v)

    def _op(self, a, b, f):
        A, B = self._ar(a), self._ar(b)
        if A is None and B is None:
            return f(self._tek(a), self._tek(b))
        return Arr.yay(A if A is not None else self._tek(a), B if B is not None else self._tek(b), f)

    def _op1(self, a, f):
        A = self._ar(a)
        if A is None:
            return f(self._tek(a))
        return Arr([[_guvenli(f, x) for x in r] for r in A.rows])

    def expr(self):
        a = self.concat()
        while self.peek()[1] in ("=", "<>", "<", ">", "<=", ">="):
            op = self.take()[1]
            b = self.concat()
            a = self._op(a, b, lambda x, y, op=op: _karsilastir(op, x, y))
        return a

    def concat(self):
        a = self.add()
        while self.peek()[1] == "&":
            self.take()
            b = self.add()
            a = self._op(a, b, _birlestir)
        return a

    def add(self):
        a = self.mul()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            b = self.mul()
            a = self._op(a, b, (lambda x, y: _num(x) + _num(y)) if op == "+" else (lambda x, y: _num(x) - _num(y)))
        return a

    def mul(self):
        a = self.pow()
        while self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            b = self.pow()
            a = self._op(a, b, (lambda x, y: _num(x) * _num(y)) if op == "*" else _bol)
        return a

    def pow(self):
        a = self.unary()
        while self.peek()[1] == "^":
            self.take()
            a = self._op(a, self.unary(), lambda x, y: _num(x) ** _num(y))
        return a

    def unary(self):
        if self.peek()[1] == "-":
            self.take()
            return self._op1(self.unary(), lambda x: -_num(x))
        if self.peek()[1] == "+":
            self.take()
            return self.unary()
        v = self.atom()
        if self.peek()[1] == "%":
            self.take()
            v = self._op1(v, lambda x: _num(x) / 100)
        return v

    def atom(self):
        k, t = self.take()
        if k == "num":
            return float(t)
        if k == "str":
            return t[1:-1].replace('""', '"')
        if k == "err":                       # formüle yazılmış hata sabiti (ör. silinmiş başvuru): Excel'deki gibi hata
            raise XErr("#REF!" if t.endswith("#REF!") else t.strip())
        if k == "ref":
            return self.ref(t)
        if k == "op" and t == "(":
            v = self.expr()
            self.take(")")
            return v
        if k == "fn":
            return self.call(t)
        if k == "name":
            if t.upper() in ("TRUE", "FALSE"):
                return t.upper() == "TRUE"
            if t in self.adlar:
                return self.adlar[t]
            if t in self.ad_ref:
                return self.ref(self.ad_ref[t], ham=True) if ":" not in self.ad_ref[t] else self.ref(self.ad_ref[t])
            raise ValueError(f"bilinmeyen ad: {t}")
        raise ValueError(f"beklenmeyen parça: {t}")

    def _maxrow(self, sh):
        m = self._maxrows.get(sh)
        if m is None:
            m = max((int(re.sub(r"[A-Z]+", "", k)) for k in self.S.get(sh, {})), default=1)
            self._maxrows[sh] = m
        return m

    def ref(self, t, ham=False):
        """ham=True: değeri değil, aralığı (Range) döndürür – ROW / OFFSET için."""
        if "!" in t:
            sh, a = t.rsplit("!", 1)
            sh = sh[1:-1].replace("''", "'") if sh.startswith("'") else sh
        else:
            sh, a = self.sh, t
        mdis = re.match(r"\[(\d+)\](.*)", sh)
        if mdis:
            # bağlanmış girdi kitabı ise değeri girdiden okunur; değilse önbellek (çağıran hücre)
            adr = a.replace("$", "")
            if self.dis_deger is not None and ":" in adr:
                n_, dsh = int(mdis.group(1)), mdis.group(2)
                p_, q_ = adr.split(":")
                m1, m2 = re.match(r"([A-Z]+)(\d+)$", p_), re.match(r"([A-Z]+)(\d+)$", q_)
                if m1 and m2 and self.dis_deger(n_, dsh, p_) is not _YOK:
                    if self.izle is not None:
                        self.izle.add(("#dis", n_, dsh, adr))
                    return DisRange(self, n_, dsh, int(m1.group(2)), col2n(m1.group(1)),
                                    int(m2.group(2)), col2n(m2.group(1)))
            if self.dis_deger is not None and ":" not in adr:
                if self.izle is not None:
                    self.izle.add(("#dis", int(mdis.group(1)), mdis.group(2), adr.replace("$", "")))
                v = self.dis_deger(int(mdis.group(1)), mdis.group(2), adr)
                if v is not _YOK:
                    return 0.0 if v is None else v
            raise _Dis(t)
        a = a.replace("$", "")
        mc = re.fullmatch(r"([A-Z]+):([A-Z]+)", a)
        if mc:
            return Range(self, sh, 1, col2n(mc.group(1)), self._maxrow(sh), col2n(mc.group(2)))
        if ham and ":" not in a:
            m1 = re.match(r"([A-Z]+)(\d+)", a)
            return Range(self, sh, int(m1.group(2)), col2n(m1.group(1)), int(m1.group(2)), col2n(m1.group(1)))
        if ":" in a:
            p, q = a.split(":")
            m1, m2 = re.match(r"([A-Z]+)(\d+)", p), re.match(r"([A-Z]+)(\d+)", q)
            return Range(self, sh, int(m1.group(2)), col2n(m1.group(1)), int(m2.group(2)), col2n(m2.group(1)))
        return self.cell(sh, a)

    # --- işlevler ---
    def args_raw(self):
        """Argümanları tembel (ayrıştırma konumu) değil, sırayla hesaplar; IF/IFERROR için ayrı yol."""
        args = []
        if self.peek()[1] == ")":
            self.take()
            return args
        while True:
            if self.peek()[1] in (",", ")"):
                args.append(None)
            else:
                bas = self.i
                try:
                    args.append(self.expr())
                except XErr as e:
                    self.i = bas
                    self.skip_arg()
                    args.append(e)
            if self.take()[1] == ")":
                return args

    def skip_arg(self):
        depth = 0
        while True:
            k, t = self.peek()
            if depth == 0 and t in (",", ")"):
                return
            self.i += 1
            if k == "fn" or t == "(":
                depth += 1
            elif t == ")":
                depth -= 1

    def call(self, fn):
        fn = fn.replace("_xlfn.", "")
        if fn == "IFERROR":
            bas = self.i
            try:
                v = self.expr()
                if isinstance(v, Arr) or (self.dizi and isinstance(v, Range) and v.shape != (1, 1)):
                    A = v if isinstance(v, Arr) else Arr(v.rows())
                    self.take(",")
                    alt = 0.0 if self.peek()[1] == ")" else self.expr()
                    self.take(")")
                    B = self._ar(alt)
                    return Arr.yay(A, B if B is not None else self._tek(alt),
                                   lambda x, y: y if isinstance(x, XErr) else x)
                v = self._tek(v) if isinstance(v, Range) else _scalar(v)
                if isinstance(v, XErr):
                    raise v
                self.take(",")
                self.skip_arg()
                self.take(")")
                return v
            except XErr:
                self.i = bas
                self.skip_arg()
                self.take(",")
                v = 0.0 if self.peek()[1] == ")" else self.expr()
                self.take(")")
                return v
        if fn == "IF":
            c = self.expr()
            C = self._ar(c)
            if C is not None:
                self.take(",")
                t = 0.0 if self.peek()[1] in (",", ")") else self.expr()
                e = False
                if self.peek()[1] == ",":
                    self.take(",")
                    e = 0.0 if self.peek()[1] == ")" else self.expr()
                self.take(")")
                T, E = self._ar(t), self._ar(e)
                tt, ee = (T if T is not None else self._tek(t)), (E if E is not None else self._tek(e))
                h, w = C.shape
                def sec(i, j):
                    k = C.rows[i][j]
                    if isinstance(k, XErr):
                        return k
                    x = tt if bool(_num(k) if not isinstance(k, str) else k) else ee
                    if isinstance(x, Arr):
                        hh, ww = x.shape
                        return x.rows[0 if hh == 1 else i][0 if ww == 1 else j] if (hh == 1 or i < hh) and (ww == 1 or j < ww) else XErr("#N/A")
                    return x
                return Arr([[sec(i, j) for j in range(w)] for i in range(h)])
            c = self._tek(c) if isinstance(c, Range) else _scalar(c)
            if isinstance(c, XErr):
                raise c
            cond = bool(_num(c)) if not isinstance(c, str) else bool(c)
            self.take(",")
            if cond:
                v = 0.0 if self.peek()[1] in (",", ")") else self.expr()
                if self.peek()[1] == ",":
                    self.take(",")
                    self.skip_arg()
                self.take(")")
                return v
            self.skip_arg()
            if self.peek()[1] == ",":
                self.take(",")
                v = 0.0 if self.peek()[1] == ")" else self.expr()
            else:
                v = False
            self.take(")")
            return v
        if fn in ("ROW", "COLUMN", "OFFSET"):
            if self.peek()[1] == ")":
                self.take()
                return float(self.cur[1] if fn == "ROW" else self.cur[2])
            if self.peek()[0] == "ref":
                rng = self.ref(self.take()[1], ham=True)
            else:
                rng = self.expr()
                if not isinstance(rng, Range):
                    raise ValueError(f"{fn}: başvuru beklenir")
            if fn != "OFFSET" and rng.shape != (1, 1):
                self.take(")")
                if fn == "ROW":
                    return Arr([[float(r)] for r in range(rng.r1, rng.r2 + 1)])
                return Arr([[float(c) for c in range(rng.c1, rng.c2 + 1)]])
            if fn != "OFFSET":
                self.take(")")
                return float(rng.r1 if fn == "ROW" else rng.c1)
            rest = []
            while self.take()[1] == ",":
                rest.append(None if self.peek()[1] in (",", ")") else _num(_scalar(self.expr())))
            dr, dc = int(rest[0] or 0), int(rest[1] or 0) if len(rest) > 1 else 0
            h = int(rest[2]) if len(rest) > 2 and rest[2] is not None else rng.shape[0]
            w = int(rest[3]) if len(rest) > 3 and rest[3] is not None else rng.shape[1]
            r1, c1 = rng.r1 + dr, rng.c1 + dc
            r1, h = (r1 + h + 1, -h) if h < 0 else (r1, h)
            c1, w = (c1 + w + 1, -w) if w < 0 else (c1, w)
            if r1 < 1 or c1 < 1 or h == 0 or w == 0:
                raise XErr("#REF!")
            return Range(self, rng.sheet, r1, c1, r1 + h - 1, c1 + w - 1)
        if fn in ("SUMPRODUCT",):         # Excel bu işlevin argümanlarını dizi olarak hesaplar
            eski, self.dizi = self.dizi, True
            try:
                a = self.args_raw()
            finally:
                self.dizi = eski
        else:
            a = self.args_raw()
        if fn == "SUM":
            s = 0.0
            for x in a:
                if isinstance(x, (Range, Arr)):
                    for v in x.flat():
                        if isinstance(v, XErr):
                            raise v
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            s += v
                elif isinstance(x, XErr):
                    raise x
                elif x is not None and not isinstance(x, str):   # hücreden gelen metin toplanmaz (Excel)
                    s += _num(x)
            return s
        if fn in ("MAX", "MIN"):
            vals = []
            for x in a:
                if isinstance(x, (Range, Arr)):
                    for v in x.flat():
                        if isinstance(v, XErr):
                            raise v
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            vals.append(float(v))
                elif x is not None and not isinstance(x, str):
                    vals.append(_num(x))
            return (max if fn == "MAX" else min)(vals) if vals else 0.0
        if fn in ("YEAR", "MONTH", "DAY"):
            d = _tarih(_scalar(a[0]))
            return float({"YEAR": d.year, "MONTH": d.month, "DAY": d.day}[fn])
        if fn == "DATE":
            y, m, g = (int(_num(_scalar(x))) for x in a[:3])
            y += (m - 1) // 12
            m = (m - 1) % 12 + 1
            return _seri(_dt.datetime(y, m, 1)) + g - 1
        if fn in ("EOMONTH", "EDATE"):
            d = _tarih(_scalar(a[0]))
            k = int(_num(_scalar(a[1])))
            y, m = d.year + (d.month - 1 + k) // 12, (d.month - 1 + k) % 12 + 1
            if fn == "EOMONTH":
                y2, m2 = y + m // 12, m % 12 + 1
                return _seri(_dt.datetime(y2, m2, 1)) - 1
            gun = min(d.day, (_dt.datetime(y + m // 12, m % 12 + 1, 1) - _dt.timedelta(days=1)).day)
            return _seri(_dt.datetime(y, m, gun))
        if fn in ("FIND", "MID", "LEN", "RIGHT", "TRIM", "SUBSTITUTE"):
            t = lambda x: "" if x is None else (str(int(x)) if isinstance(x, float) and x.is_integer() else str(x))
            v = [_scalar(x) for x in a]
            if fn == "LEN":
                return float(len(t(v[0])))
            if fn == "TRIM":
                return " ".join(t(v[0]).split())
            if fn == "RIGHT":
                n = int(_num(v[1])) if len(v) > 1 and v[1] is not None else 1
                return t(v[0])[-n:] if n else ""
            if fn == "MID":
                bas, n = int(_num(v[1])), int(_num(v[2]))
                return t(v[0])[bas - 1:bas - 1 + n]
            if fn == "SUBSTITUTE":
                return t(v[0]).replace(t(v[1]), t(v[2]))
            i = t(v[1]).find(t(v[0]), int(_num(v[2])) - 1 if len(v) > 2 and v[2] is not None else 0)
            if i < 0:
                raise XErr("#VALUE!")
            return float(i + 1)
        if fn == "COUNTA":
            n = 0
            for x in a:
                vals = x.flat() if isinstance(x, (Range, Arr)) else [x]
                n += sum(1 for v in vals if v is not None and v != "")
            return float(n)
        if fn == "AVERAGEIFS":
            sr, pairs = a[0], [(a[i], a[i + 1]) for i in range(1, len(a), 2)]
            tests = [(r.flat(), _crit(_scalar(c))) for r, c in pairs]
            vals = [v for i, v in enumerate(sr.flat()) if all(t_(x[i]) for x, t_ in tests)
                    and isinstance(v, (int, float)) and not isinstance(v, bool)]
            if not vals:
                raise XErr("#DIV/0!")
            return sum(vals) / len(vals)
        if fn == "XIRR":
            cf = [_num(v) for v in a[0].flat()]
            gun = [_num(v) for v in a[1].flat()]
            if not (any(x > 0 for x in cf) and any(x < 0 for x in cf)):
                raise XErr("#NUM!")
            r = _num(_scalar(a[2])) if len(a) > 2 and a[2] is not None else 0.1
            for _ in range(100):
                f = sum(c / (1 + r) ** ((d - gun[0]) / 365) for c, d in zip(cf, gun))
                df = sum(-(d - gun[0]) / 365 * c / (1 + r) ** ((d - gun[0]) / 365 + 1) for c, d in zip(cf, gun))
                if df == 0 or r <= -1:
                    raise XErr("#NUM!")
                yeni = r - f / df
                if abs(yeni - r) < 1e-10:
                    return yeni
                r = yeni
            raise XErr("#NUM!")
        if fn == "INDIRECT":
            t = str(_scalar(a[0]))
            if "!" in t:
                sh, adr = t.rsplit("!", 1)
                sh = sh.strip("'").replace("''", "'")
            else:
                sh, adr = self.sh, t
            adr = adr.replace("$", "")
            m = re.fullmatch(r"(\d+):(\d+)", adr)
            if m:
                return Range(self, sh, int(m.group(1)), 1, int(m.group(2)), 1)
            m = re.fullmatch(r"([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?", adr)
            if not m:
                raise XErr("#REF!")
            r1, c1 = int(m.group(2)), col2n(m.group(1))
            r2, c2 = (int(m.group(4)), col2n(m.group(3))) if m.group(3) else (r1, c1)
            rng = Range(self, sh, r1, c1, r2, c2)
            return rng if rng.shape != (1, 1) else self.cell(sh, f"{m.group(1)}{r1}")
        if fn == "MOD":
            x, y = _num(_scalar(a[0])), _num(_scalar(a[1]))
            if y == 0:
                raise XErr("#DIV/0!")
            return x - y * (x // y)
        if fn == "AVERAGE":
            vals = []
            for x in a:
                if isinstance(x, Range):
                    for v in x.flat():
                        if isinstance(v, XErr):
                            raise v
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            vals.append(float(v))
                else:
                    vals.append(_num(_scalar(x)))
            if not vals:
                raise XErr("#DIV/0!")
            return sum(vals) / len(vals)
        if fn == "SUMPRODUCT":
            cols = [x.flat() if isinstance(x, (Range, Arr)) else [x] for x in a]
            if len({len(c) for c in cols}) > 1:
                raise XErr("#VALUE!")
            s = 0.0
            for vals in zip(*cols):
                p = 1.0
                for v in vals:
                    if isinstance(v, XErr):
                        raise v
                    p *= float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0
                s += p
            return s
        if fn in ("PMT", "IPMT", "PPMT"):
            v = [_num(_scalar(x)) if x is not None else 0.0 for x in a]
            if fn == "PMT":
                r, n, pv, fv, typ = (v + [0.0, 0.0])[:5]
                return _pmt(r, n, pv, fv, typ)
            r, per, n, pv, fv, typ = (v + [0.0, 0.0])[:6]
            if typ:
                raise ValueError("IPMT/PPMT yalnız dönem sonu (type 0) destekli")
            pmt = _pmt(r, n, pv, fv, 0.0)
            if per < 1 or per > n:
                raise XErr("#NUM!")
            ip = 0.0 if r == 0 else -(pv * (1 + r) ** (per - 1) + pmt * ((1 + r) ** (per - 1) - 1) / r) * r
            return ip if fn == "IPMT" else pmt - ip
        if fn in ("ROUNDUP", "ROUNDDOWN"):
            import math
            x, k = _num(_scalar(a[0])), int(_num(_scalar(a[1])))
            f = 10.0 ** k
            y = abs(x) * f
            y = math.ceil(y - 1e-9) if fn == "ROUNDUP" else math.floor(y + 1e-9)
            return math.copysign(y / f, x)
        if fn in ("RRI", "_xlfn.RRI"):
            n, pv, fv = (_num(_scalar(x)) for x in a[:3])
            if n <= 0 or pv == 0:
                raise XErr("#NUM!")
            return (fv / pv) ** (1 / n) - 1
        if fn == "ABS":
            return abs(_num(_scalar(a[0])))
        if fn == "ROUND":
            import decimal
            x, k = _num(_scalar(a[0])), int(_num(_scalar(a[1])) if a[1] is not None else 0)
            q = decimal.Decimal(1).scaleb(-k)
            return float(decimal.Decimal(repr(x)).quantize(q, rounding=decimal.ROUND_HALF_UP))
        if fn == "AND":
            return all(_num(_scalar(x)) for x in a)
        if fn in ("TRUE", "FALSE") and not a:          # LibreOffice çevirisi TRUE()/FALSE() yazar
            return fn == "TRUE"
        if fn == "OR":
            return any(_num(_scalar(x)) for x in a)
        if fn == "LEFT":
            s = str(_scalar(a[0]) or "")
            n = int(_num(_scalar(a[1]))) if len(a) > 1 else 1
            return s[:n]
        if fn == "SEARCH":
            i = str(_scalar(a[1]) or "").lower().find(str(_scalar(a[0])).lower(),
                                                       int(_num(_scalar(a[2]))) - 1 if len(a) > 2 else 0)
            if i < 0:
                raise XErr("#VALUE!")
            return float(i + 1)
        if fn not in ("ISERROR", "ISERR", "ISNA", "ISBLANK", "ISNUMBER", "ISTEXT") and any(isinstance(x, XErr) for x in a):
            raise next(x for x in a if isinstance(x, XErr))
        if fn == "TRANSPOSE":
            A = a[0] if isinstance(a[0], Arr) else Arr(a[0].rows()) if isinstance(a[0], Range) else Arr([[a[0]]])
            return Arr([list(r) for r in zip(*A.rows)])
        if fn in ("ISERROR", "ISERR", "N", "MATCH", "INDEX", "ISBLANK", "ISNUMBER", "ISTEXT", "ISNA"):
            A = self._ar(a[0]) if fn in ("ISERROR", "ISERR", "N", "ISBLANK", "ISNUMBER", "ISTEXT", "ISNA") else (self._ar(a[0]) if fn == "MATCH" else
                                                                       (self._ar(a[1]) if len(a) > 1 else None))
            if A is not None:
                def bir(x):
                    b = list(a)
                    b[0 if fn != "INDEX" else 1] = x
                    return self._tekli(fn, b)
                return Arr([[_guvenli(bir, x) for x in r] for r in A.rows])
        return self._tekli(fn, a)

    def _tekli(self, fn, a):
        if fn in ("ISBLANK", "ISNUMBER", "ISTEXT", "ISNA"):
            v = a[0] if isinstance(a[0], XErr) else _scalar(a[0])
            if fn == "ISBLANK":
                return v is None
            if fn == "ISNUMBER":
                return isinstance(v, (int, float)) and not isinstance(v, bool)
            if fn == "ISTEXT":
                return isinstance(v, str)
            return isinstance(v, XErr) and str(v) == "#N/A"
        if fn == "N":
            v = _scalar(a[0])
            return float(v) if isinstance(v, (int, float)) else 0.0
        if fn in ("ISERROR", "ISERR"):
            return isinstance(_scalar(a[0]) if not isinstance(a[0], XErr) else a[0], XErr)
        if fn == "MATCH":
            look, rng = _scalar(a[0]), a[1]
            if isinstance(look, XErr):
                raise look
            if len(a) < 3 or _num(_scalar(a[2])) != 0:
                raise ValueError("MATCH yalnız tam eşleşme (0) destekli")
            for i, v in enumerate(rng.flat()):
                if not isinstance(v, XErr) and v is not None and _eq(v, look):
                    return float(i + 1)
            raise XErr("#N/A")
        if fn == "INDEX":
            rng = a[0]
            r = int(_num(_scalar(a[1]))) if len(a) > 1 and a[1] is not None else 0
            c = int(_num(_scalar(a[2]))) if len(a) > 2 and a[2] is not None else 0
            h, w = rng.shape
            if h == 1 and c == 0 and w > 1:
                r, c = 1, r
            r, c = r or 1, c or 1
            if not (1 <= r <= h and 1 <= c <= w):
                raise XErr("#REF!")
            if isinstance(rng, DisRange):        # bağlanmış girdi kitabındaki aralık: değer girdiden
                v = rng.ev.dis_deger(rng.n, rng.dsheet, f"{n2col(rng.c1 + c - 1)}{rng.r1 + r - 1}")
                return 0.0 if v is None or v is _YOK else v
            return rng.ev.cell(rng.sheet, f"{n2col(rng.c1 + c - 1)}{rng.r1 + r - 1}")
        if fn in ("VLOOKUP", "HLOOKUP"):
            look = _scalar(a[0])
            if isinstance(look, XErr):
                raise look
            tablo = a[1].rows() if isinstance(a[1], Range) else a[1].rows
            if fn == "HLOOKUP":
                tablo = [list(x) for x in zip(*tablo)]
            k = int(_num(_scalar(a[2])))
            yak = True if len(a) < 4 or a[3] is None else bool(_scalar(a[3]))
            bulunan = None
            for satir in tablo:
                v = satir[0]
                if isinstance(v, XErr) or v is None:
                    continue
                if not yak:
                    if _eq(v, look):
                        bulunan = satir
                        break
                elif isinstance(v, str) == isinstance(look, str):      # yaklaşık: sıralı ilk kolonda <= olan son satır
                    kucuk = (v.lower() <= look.lower()) if isinstance(v, str) else (v <= look)
                    if not kucuk:
                        break
                    bulunan = satir
            if bulunan is None:
                raise XErr("#N/A")
            if not 1 <= k <= len(bulunan):
                raise XErr("#REF!")
            v = bulunan[k - 1]
            if isinstance(v, XErr):
                raise v
            return 0.0 if v is None else v
        if fn == "AVERAGEIF":
            cr, crit = a[0], a[1]
            sr = a[2] if len(a) > 2 and a[2] is not None else a[0]
            t = _crit(_scalar(crit))
            vals = [v for x, v in zip(cr.flat(), sr.flat()) if t(x) and isinstance(v, (int, float)) and not isinstance(v, bool)]
            if not vals:
                raise XErr("#DIV/0!")
            return sum(vals) / len(vals)
        if fn in ("MINIFS", "MAXIFS", "COUNTIFS", "COUNTIF"):
            if fn.startswith("COUNT"):
                sr, pairs = None, [(a[i], a[i + 1]) for i in range(0, len(a), 2)]
            else:
                sr, pairs = a[0], [(a[i], a[i + 1]) for i in range(1, len(a), 2)]
            tests = [(r.flat(), _crit(_scalar(c))) for r, c in pairs]
            vals = []
            for i in range(len(tests[0][0])):
                if all(t(v[i]) for v, t in tests):
                    if sr is None:
                        vals.append(1.0)
                    else:
                        v = sr.flat()[i]
                        if isinstance(v, (int, float)) and not isinstance(v, bool):
                            vals.append(float(v))
            if fn.startswith("COUNT"):
                return float(len(vals))
            return (min if fn == "MINIFS" else max)(vals) if vals else 0.0
        if fn in ("SUMIFS", "SUMIF"):
            if fn == "SUMIF":
                cr, crit = a[0], a[1]
                sr = a[2] if len(a) > 2 else a[0]
                pairs = [(cr, crit)]
            else:
                sr, pairs = a[0], [(a[i], a[i + 1]) for i in range(1, len(a), 2)]
            # eşitlik ölçütleri dizinle daraltılır, diğerleri sırayla sınanır
            aday = None
            tests = []
            for r, c in pairs:
                c = _scalar(c)
                if isinstance(c, XErr):
                    raise c
                eq = not (isinstance(c, str) and (re.match(r"(<=|>=|<>|<|>)", c) or re.search(r"(?<!~)[*?]", c)))
                if eq:
                    val = c[1:] if isinstance(c, str) and c.startswith("=") else c
                    if isinstance(val, str):
                        try:
                            k = float(val)
                            ks = [val.lower(), k]
                        except ValueError:
                            ks = [val.lower()]
                    else:
                        ks = [float(_num(val))] if val is not None else [""]
                    idx = r.index()
                    pos = set()
                    for k in ks:
                        pos.update(idx.get(k, []))
                    aday = pos if aday is None else aday & pos
                else:
                    tests.append((r.flat(), _crit(c)))
            n = (pairs[0][0].shape[0] * pairs[0][0].shape[1])
            s = 0.0
            for i in (sorted(aday) if aday is not None else range(n)):
                if all(t(vals[i]) for vals, t in tests):
                    v = sr.ev.cell(sr.sheet, f"{n2col(sr.c1 + i % sr.shape[1])}{sr.r1 + i // sr.shape[1]}")
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        s += v
            return s
        raise ValueError(f"desteklenmeyen işlev: {fn}")

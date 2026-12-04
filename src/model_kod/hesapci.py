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
        for k in ("str", "ref", "num", "fn", "name", "op"):
            if m.group(k) is not None:
                out.append((k, m.group(k)))
                break
        i = m.end()
    return out


class Range:
    def __init__(self, ev, sheet, r1, c1, r2, c2):
        self.ev, self.sheet, self.r1, self.c1, self.r2, self.c2 = ev, sheet, r1, c1, r2, c2

    def rows(self):
        return [[self.ev.cell(self.sheet, f"{n2col(c)}{r}") for c in range(self.c1, self.c2 + 1)]
                for r in range(self.r1, self.r2 + 1)]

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

    def t(x):
        try:
            if op == "=":
                return _eq(x, val)
            if op == "<>":
                return not _eq(x, val)
            xv, vv = _num(x), _num(val)
            return {"<": xv < vv, ">": xv > vv, "<=": xv <= vv, ">=": xv >= vv}[op]
        except XErr:
            return False
    return t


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
        self.cur = None          # hesaplanan hücre (sayfa, satır, sütun) – ROW() için

    def cell(self, sheet, ref):
        ref = ref.replace("$", "")
        key = (sheet, ref)
        if key in self.sabit:
            return self.sabit[key]
        if key in self.memo:
            return self.memo[key]
        f, v = self.S.get(sheet, {}).get(ref, (None, None))
        if (sheet in self.hesaplanan and isinstance(f, str) and f.startswith("=") and f.strip() != "="
                and "CELL(" not in f):      # CELL("filename") dosya adı/başlık: önbellek değeri
            self.memo[key] = None        # döngü koruması
            onceki = self.cur
            m0 = re.match(r"([A-Z]+)(\d+)", ref)
            self.cur = (sheet, int(m0.group(2)), col2n(m0.group(1)))
            self.akis.append(self.cur)
            try:
                v = self.formul(f[1:], sheet)
                v = _scalar(v)
            except XErr as e:
                v = e
            except _Dis:
                pass                       # dış bağlantı: önbellek değeri
            except Exception:
                self.memo.pop(key, None)
                self.cur = onceki
                self.akis.pop()
                raise
            self.cur = onceki
            self.akis.pop()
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

    def expr(self):
        a = self.concat()
        while self.peek()[1] in ("=", "<>", "<", ">", "<=", ">="):
            op = self.take()[1]
            b = self.concat()
            a, b = _scalar(a), _scalar(b)
            if isinstance(a, XErr):
                raise a
            if isinstance(b, XErr):
                raise b
            if op == "=":
                a = _eq(a, b)
            elif op == "<>":
                a = not _eq(a, b)
            else:
                x, y = _num(a), _num(b)
                a = {"<": x < y, ">": x > y, "<=": x <= y, ">=": x >= y}[op]
        return a

    def concat(self):
        a = self.add()
        while self.peek()[1] == "&":
            self.take()
            b = self.add()
            a, b = _scalar(a), _scalar(b)
            for x in (a, b):
                if isinstance(x, XErr):
                    raise x
            fmt = lambda x: ("" if x is None else (str(int(x)) if isinstance(x, float) and x.is_integer() else str(x)))
            a = fmt(a) + fmt(b)
        return a

    def add(self):
        a = self.mul()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            b = self.mul()
            a = _num(_scalar(a)) + _num(_scalar(b)) if op == "+" else _num(_scalar(a)) - _num(_scalar(b))
        return a

    def mul(self):
        a = self.pow()
        while self.peek()[1] in ("*", "/"):
            op = self.take()[1]
            b = self.pow()
            x, y = _num(_scalar(a)), _num(_scalar(b))
            if op == "*":
                a = x * y
            else:
                if y == 0:
                    raise XErr("#DIV/0!")
                a = x / y
        return a

    def pow(self):
        a = self.unary()
        while self.peek()[1] == "^":
            self.take()
            a = _num(_scalar(a)) ** _num(_scalar(self.unary()))
        return a

    def unary(self):
        if self.peek()[1] == "-":
            self.take()
            return -_num(_scalar(self.unary()))
        if self.peek()[1] == "+":
            self.take()
            return self.unary()
        v = self.atom()
        if self.peek()[1] == "%":
            self.take()
            v = _num(_scalar(v)) / 100
        return v

    def atom(self):
        k, t = self.take()
        if k == "num":
            return float(t)
        if k == "str":
            return t[1:-1].replace('""', '"')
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
        if re.match(r"\[\d+\]", sh):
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
                v = _scalar(self.expr())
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
            c = _scalar(self.expr())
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
            if self.peek()[0] != "ref":
                raise ValueError(f"{fn} yalnız doğrudan başvuruyla destekli")
            rng = self.ref(self.take()[1], ham=True)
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
        a = self.args_raw()
        if fn == "SUM":
            s = 0.0
            for x in a:
                if isinstance(x, Range):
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
                vals += [v for v in x.flat() if isinstance(v, (int, float))] if isinstance(x, Range) else [_num(x)]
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
            cols = [x.flat() if isinstance(x, Range) else [x] for x in a]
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
            return round(_num(_scalar(a[0])), int(_num(_scalar(a[1]))))
        if fn == "N":
            v = _scalar(a[0])
            return float(v) if isinstance(v, (int, float)) else 0.0
        if fn in ("ISERROR", "ISERR"):
            return isinstance(_scalar(a[0]), XErr)
        if fn == "AND":
            return all(_num(_scalar(x)) for x in a)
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
            return rng.ev.cell(rng.sheet, f"{n2col(rng.c1 + c - 1)}{rng.r1 + r - 1}")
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
                eq = not (isinstance(c, str) and re.match(r"(<=|>=|<>|<|>)", c))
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

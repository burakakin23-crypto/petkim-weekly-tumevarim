"""Model aynasının hesap oturumu: modeli bağımsız bir hesap motorunda (LibreOffice) açar,
baştan hesaplar ve döngü kırma alanlarını yakınsatır. Rakam basmaz.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from pathlib import Path


class EngineUnavailable(RuntimeError):
    pass


class Session:
    def __init__(self, xlsx, port: int | None = None):
        if port is None:                       # boş bir port: başka oturumla karışmasın
            import socket
            with socket.socket() as sock:
                sock.bind(("localhost", 0))
                port = sock.getsockname()[1]
        if shutil.which("soffice") is None:
            raise EngineUnavailable("hesap motoru (soffice) bulunamadı")
        try:
            import uno  # noqa: F401
            from com.sun.star.beans import PropertyValue
        except Exception as e:  # pragma: no cover
            raise EngineUnavailable(f"uno yüklenemedi ({type(e).__name__})")
        import uno
        self._profile = tempfile.mkdtemp(prefix="lo_profil_")
        self._proc = subprocess.Popen(
            ["soffice", "--headless", "--norestore", f"-env:UserInstallation=file://{self._profile}",
             f"--accept=socket,host=localhost,port={port};urp;"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ctx = None
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        for _ in range(90):
            try:
                ctx = resolver.resolve(f"uno:socket,host=localhost,port={port};urp;StarOffice.ComponentContext")
                break
            except Exception:
                time.sleep(1)
        if ctx is None:
            self.close()
            raise EngineUnavailable("hesap motoruna bağlanılamadı")
        self._desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        hidden = PropertyValue()
        hidden.Name, hidden.Value = "Hidden", True
        self.doc = self._desktop.loadComponentFromURL(Path(xlsx).resolve().as_uri(), "_blank", 0, (hidden,))
        if self.doc is None:
            self.close()
            raise EngineUnavailable("model açılamadı")
        self.calculate()
        # Yazarken otomatik hesap kapalı: her yazma bağımlı hücreleri yeniden hesaplatıyordu
        # (gece tartışması H5: tur başına yapıştırma ~53 sn → ~1,5 sn, P&L aynı). Hesap yalnız calculate() ile yapılır.
        self.doc.enableAutomaticCalculation(False)

    def calculate(self) -> None:
        self.doc.calculateAll()

    def _range(self, name: str):
        return self.doc.NamedRanges.getByName(name).getReferredCells()

    def values(self, name: str) -> list[list]:
        return [list(r) for r in self._range(name).getDataArray()]

    def write(self, name: str, rows) -> None:
        self._range(name).setDataArray(tuple(tuple(r) for r in rows))

    def number(self, name: str) -> float:
        return float(self._range(name).getCellByPosition(0, 0).getValue())

    def sheet_values(self, sheet: str) -> list[list]:
        ws = self.doc.Sheets.getByName(sheet)
        cur = ws.createCursor()
        cur.gotoEndOfUsedArea(False)
        addr = cur.getRangeAddress()
        return [list(r) for r in ws.getCellRangeByPosition(0, 0, addr.EndColumn, addr.EndRow).getDataArray()]

    def sheet_formulas(self, sheet: str) -> list[list]:
        ws = self.doc.Sheets.getByName(sheet)
        cur = ws.createCursor()
        cur.gotoEndOfUsedArea(False)
        addr = cur.getRangeAddress()
        return [list(r) for r in ws.getCellRangeByPosition(0, 0, addr.EndColumn, addr.EndRow).getFormulaArray()]

    def set_cells(self, sheet: str, cells) -> None:
        """cells: (satır, sütun, değer) – sıfır tabanlı. Hücredeki formülün yerine değer yazılır.

        Aynı satırda yan yana duran hücreler tek seferde yazılır (hücre hücre yazmak çok yavaş).
        """
        ws = self.doc.Sheets.getByName(sheet)
        rows: dict[int, dict[int, object]] = {}
        for r, c, v in cells:
            rows.setdefault(r, {})[c] = v
        for r, cols in rows.items():
            run: list[tuple[int, object]] = []
            for c in sorted(cols):
                if run and c != run[-1][0] + 1:
                    self._write_run(ws, r, run)
                    run = []
                run.append((c, cols[c]))
            if run:
                self._write_run(ws, r, run)

    @staticmethod
    def _write_run(ws, r: int, run) -> None:
        values = tuple(float(v) if isinstance(v, (int, float)) else str(v) for _, v in run)
        ws.getCellRangeByPosition(run[0][0], r, run[-1][0], r).setDataArray((values,))

    def _measure(self, pairs, tol: float) -> tuple[dict[str, int], float]:
        """Çift başına toleransı aşan hücre sayısı ve bütün çiftlerdeki toplam mutlak fark."""
        out, total = {}, 0.0
        for copy, paste in pairs:
            n = 0
            for ra, rb in zip(self.values(copy), self.values(paste)):
                for x, y in zip(ra, rb):
                    if isinstance(x, float) and isinstance(y, float) and abs(x - y) >= tol:
                        n += 1
                        total += abs(x - y)
            out[copy] = n
        return out, total

    def open_by_pair(self, pairs, tol: float) -> dict[str, int]:
        return self._measure(pairs, tol)[0]

    def gap(self, pairs, tol: float) -> int:
        return sum(self.open_by_pair(pairs, tol).values())

    def converge(self, pairs, tol: float, max_rounds: int, stall_rounds: int = 3) -> tuple[int, dict[str, int]]:
        """Makronun yaptığını yapar: kopya → yapıştırma, fark kalmayana kadar.

        Toplam fark stall_rounds tur üst üste küçülmezse durur. (tur, çift başına açık hücre) döndürür.
        """
        state, best = self._measure(pairs, tol)
        stalled, rounds = 0, 0
        while sum(state.values()) and rounds < max_rounds and stalled < stall_rounds:
            for copy, paste in pairs:
                new = [[x if isinstance(x, float) and isinstance(y, float) else y for x, y in zip(ra, rb)]
                       for ra, rb in zip(self.values(copy), self.values(paste))]
                self.write(paste, new)
            self.calculate()
            rounds += 1
            state, now = self._measure(pairs, tol)
            stalled = 0 if now < best else stalled + 1
            best = min(best, now)
        return rounds, state

    def close(self) -> None:
        try:
            if getattr(self, "doc", None) is not None:
                self.doc.close(True)
        except Exception:
            pass
        try:
            self._desktop.terminate()
        except Exception:
            pass
        try:
            self._proc.wait(timeout=20)
        except Exception:
            self._proc.kill()
        shutil.rmtree(self._profile, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

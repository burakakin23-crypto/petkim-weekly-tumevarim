"""guard.py testleri. Rakamlar sentetiktir ve çalışma anında tohumlu rastgele üreteçten gelir;
böylece dosyada, gerçek bir değerin yuvarlanmışıyla tesadüfen çakışabilecek uzun rakam yazılı durmaz."""
import random
import shutil
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parents[1] / "tools" / "guard.py"
sys.path.insert(0, str(GUARD.parent))
import guard  # noqa: E402

openpyxl = pytest.importorskip("openpyxl")

_rng = random.Random(7)
SALES = round(_rng.uniform(4e4, 5e4), 2)        # sahte satış tutarı
COST = round(_rng.uniform(1.1e6, 1.9e6), 3)     # sahte maliyet tutarı
SHARE = round(_rng.uniform(0.051, 0.089), 5)    # sahte oran
NOTE = round(_rng.uniform(9100, 9900), 2)       # metin hücresine yazılan sahte tutar
OTHER = round(_rng.uniform(5.1e4, 5.9e4), 2)    # indekse sonradan eklenen sahte tutar


def tr(x: float, decimals: int = 2) -> str:
    """Türkçe yazım: binlik nokta, ondalık virgül."""
    return f"{x:,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def run(repo, *args):
    return subprocess.run([sys.executable, "tools/guard.py", *args], cwd=repo, capture_output=True, text=True)


def git(repo, *args, ok=True):
    res = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if ok:
        assert res.returncode == 0, res.stderr
    return res


@pytest.fixture
def repo(tmp_path):
    """Sahte 'gerçek' girdisi ve kurulu kancaları olan geçici bir repo."""
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "user.email", "test@example.com")
    git(tmp_path, "config", "user.name", "Test")
    (tmp_path / "tools").mkdir()
    shutil.copy(GUARD, tmp_path / "tools" / "guard.py")
    (tmp_path / ".gitignore").write_text("_inputs/\n_runs/\n_staging/\n")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Kalem", "Tutar"])
    ws.append(["Sahte satış", SALES])
    ws.append(["Sahte maliyet", COST])
    ws.append(["Sahte pay", f"=B2*{SHARE}"])
    ws.append(["Not", f"Toplam {tr(NOTE)} olarak girildi"])
    (tmp_path / "_inputs").mkdir()
    wb.save(tmp_path / "_inputs" / "sahte_model.xlsx")
    assert run(tmp_path, "index").returncode == 0
    assert run(tmp_path, "install").returncode == 0
    return tmp_path


def stage(repo, name, content):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    git(repo, "add", "-f", name)


def test_interpretations_and_precision():
    whole, frac = "7.007.007", "07"
    plain = whole.replace(".", "") + "." + frac
    assert guard.interpretations(f"{whole},{frac}", None) == [Decimal(plain)]
    assert guard.interpretations(f"{whole.replace('.', ',')}.{frac}", None) == [Decimal(plain)]
    assert set(guard.interpretations("70.007", None)) == {Decimal("70.007"), Decimal("70007")}
    assert guard.precision(Decimal("707" + "0" * 4)) == (3, 4)
    assert guard.precision(Decimal("60.60")) == (4, -2)
    assert guard.precision(Decimal("0")) == (0, 0)


@pytest.mark.parametrize("text", [
    f"Satış {SALES} oldu",                       # aynen
    f"Satış {tr(SALES)} oldu",                   # Türkçe yazım
    f"Satış yaklaşık {round(SALES)}",            # tam sayıya yuvarlanmış
    f"Satış {int(round(SALES, -1))} civarı",     # dört anlamlı haneye yuvarlanmış
    f"Maliyet {COST / 1e6:.4f} mn",              # milyona ölçeklenip yuvarlanmış
    f"Maliyet {COST / 1e3:.1f} bin",             # bine ölçeklenip yuvarlanmış
    f"Pay oranı {SHARE}",                        # formül içindeki sabit
    f"Not: {NOTE}",                              # metin hücresindeki rakam
])
def test_real_numbers_are_blocked(repo, text):
    stage(repo, "docs/not.md", text + "\n")
    res = run(repo, "check")
    assert res.returncode == 1, res.stdout
    assert "BLOCKER" in res.stdout
    assert git(repo, "commit", "-m", "deneme", ok=False).returncode != 0


@pytest.mark.parametrize("text", [
    "Karar K-012, tarih 2026-11-20, saat 16:30",
    f"İlgisiz sentetik değerler {SALES * 1.37:.1f} ve {COST * 0.73:.1f}",
    "Satır 120, sütun 45, oran 0.5",
])
def test_clean_text_passes(repo, text):
    stage(repo, "docs/not.md", text + "\n")
    res = run(repo, "check")
    assert res.returncode == 0, res.stdout
    git(repo, "commit", "-m", "temiz not")


def test_year_like_integers_are_not_scanned(repo):
    """Yıl gibi görünen tam sayı, yakınında gerçek değer olsa da taranmaz; belgelenmiş sınır."""
    year = 2000 + 26
    (repo / "_inputs" / "yil.txt").write_text(f"{year + 0.31}\n")
    assert run(repo, "index").returncode == 0
    stage(repo, "docs/not.md", f"Dosya adı: Plan {year} taslak\n")
    assert run(repo, "check").returncode == 0
    stage(repo, "docs/not.md", f"Tutar {year + 0.3:.1f}\n")
    assert run(repo, "check").returncode == 1


def test_short_rounding_is_a_known_limit(repo):
    """Üç anlamlı haneye yuvarlanmış değer ayırt edilemez; belgelenmiş sınır."""
    stage(repo, "docs/not.md", f"Satış {SALES / 1e3:.1f} bin\n")
    assert run(repo, "check").returncode == 0
    assert run(repo, "check", "--min-sig-scaled", "3").returncode == 1
    stage(repo, "docs/not.md", f"Pay yüzde {SHARE * 100:.3f}\n")  # yüzde gösterimi, dört anlamlı hane
    assert run(repo, "check").returncode == 0
    assert run(repo, "check", "--min-sig-scaled", "4").returncode == 1


def test_excel_and_archives_are_blocked(repo):
    data = (repo / "_inputs" / "sahte_model.xlsx").read_bytes()
    stage(repo, "veri/model.xlsx", data)
    assert "yasak dosya türü" in run(repo, "check").stdout
    git(repo, "reset", "-q")
    stage(repo, "veri/model.txt", data)  # uzantısı değiştirilmiş Excel
    res = run(repo, "check")
    assert res.returncode == 1 and "uzantı değiştirilmiş" in res.stdout
    git(repo, "reset", "-q")
    stage(repo, "_inputs/sahte_model.xlsx", data)  # zorla eklenmiş veri klasörü
    assert "veri klasörü" in run(repo, "check").stdout
    git(repo, "reset", "-q")
    stage(repo, "docs/ekran.png", b"\x89PNG\r\n\x1a\n\x00\x00\xff\xfe")
    assert "ikili dosya" in run(repo, "check").stdout


def test_commit_message_is_scanned(repo):
    stage(repo, "docs/not.md", "temiz\n")
    res = git(repo, "commit", "-m", f"EBITDA {SALES} olarak güncellendi", ok=False)
    assert res.returncode != 0 and "BLOCKER" in res.stdout + res.stderr


def test_stale_or_missing_index_blocks(repo):
    stage(repo, "docs/not.md", "temiz\n")
    (repo / "_inputs" / "yeni.txt").write_text(f"{OTHER}\n")
    res = run(repo, "check")
    assert res.returncode == 1 and "indeksi eski" in res.stdout
    (repo / "_staging" / "guard_index.json").unlink()
    res = run(repo, "check")
    assert res.returncode == 1 and "indeksi yok" in res.stdout


def test_unreadable_input_is_reported(repo):
    (repo / "_inputs" / "bilinmeyen.bin").write_bytes(b"\x00\x01\x02\x03" * 10)
    res = run(repo, "index")
    assert res.returncode == 2 and "okunamadı" in res.stdout
    stage(repo, "docs/not.md", "temiz\n")
    assert run(repo, "check").returncode == 1
    assert run(repo, "index", "--accept-unreadable").returncode == 0
    assert run(repo, "check").returncode == 0


def test_allowlist(repo):
    stage(repo, "docs/not.md", f"Port {round(SALES)}\n")
    assert run(repo, "check").returncode == 1
    stage(repo, "tools/guard_allow.txt", f"{round(SALES)}  # sentetik test değeri\n")
    assert run(repo, "check").returncode == 0


def test_output_masks_the_number(repo):
    stage(repo, "docs/not.md", f"Satış {SALES}\n")
    out = run(repo, "check").stdout
    assert str(SALES) not in out and "####" in out
    assert str(SALES) in run(repo, "check", "--show").stdout

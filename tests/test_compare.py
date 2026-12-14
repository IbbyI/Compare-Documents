import pandas as pd
import pytest

from compare import main
from utils.hash import file_hash, text_hash
from utils.reader import ReadError, read_text_from_file


def write(p, text):
    p.write_text(text, encoding="utf-8")
    return str(p)


def test_hash_is_sha256(tmp_path):
    h = file_hash(write(tmp_path / "a.txt", "Test Case."))
    assert len(h) == 64 and h == file_hash(str(tmp_path / "a.txt"))
    assert len(text_hash("x")) == 64


def test_reader_txt(tmp_path):
    assert read_text_from_file(write(tmp_path / "a.txt", "Test Case.")) == "Test Case."


def test_reader_missing_file(tmp_path):
    with pytest.raises(ReadError):
        read_text_from_file(str(tmp_path / "nope.docx"))


def test_identical_files(tmp_path, capsys):
    a, b = write(tmp_path / "a.txt", "hi"), write(tmp_path / "b.txt", "hi")
    assert main(["-f", a, b, "-o", str(tmp_path / "o.txt")]) == 0
    assert "byte-identical" in capsys.readouterr().out


def test_different_txt_writes_report(tmp_path):
    a = write(tmp_path / "a.txt", "one\ntwo\nthree")
    b = write(tmp_path / "b.txt", "one\n2\nthree")
    out = tmp_path / "o.txt"
    assert main(["-f", a, b, "-o", str(out)]) == 0
    report = out.read_text(encoding="utf-8")
    assert "-two" in report and "+2" in report and "Word-level similarity" in report


def test_missing_input(tmp_path):
    a = write(tmp_path / "a.txt", "x")
    assert main(["-f", a, str(tmp_path / "missing.txt")]) == 2


def test_xlsx_different_sizes(tmp_path):
    p1, p2 = str(tmp_path / "1.xlsx"), str(tmp_path / "2.xlsx")
    pd.DataFrame({"A": [1, 2, 3]}).to_excel(p1, index=False)
    pd.DataFrame({"A": [1, 9]}).to_excel(p2, index=False)
    out = tmp_path / "o.txt"
    assert main(["-f", p1, p2, "-o", str(out)]) == 0
    assert "Row 3, column 'A'" in out.read_text(encoding="utf-8")


def test_html_diff(tmp_path):
    from utils.comparison import html_diff
    a = write(tmp_path / "a.txt", "one\ntwo")
    b = write(tmp_path / "b.txt", "one\n2")
    assert "<table" in html_diff(a, b)

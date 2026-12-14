import difflib
import os
import re

import pandas as pd

from utils.logger import log
from utils.reader import read_dataframe, read_text_from_file


def _normalise(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text).strip()


def compare_excel(file_1: str, file_2: str) -> tuple[str, float]:
    """Cell-by-cell comparison over the overlapping rows and columns."""
    df1, df2 = read_dataframe(file_1), read_dataframe(file_2)
    lines = []
    if df1.shape != df2.shape:
        lines.append(f"Different sizes: {df1.shape} vs {df2.shape}. Comparing overlap only.")
    cols = [c for c in df1.columns if c in df2.columns]
    rows = min(len(df1), len(df2))
    a = df1.loc[: rows - 1, cols].reset_index(drop=True)
    b = df2.loc[: rows - 1, cols].reset_index(drop=True)
    equal = (a == b) | (a.isna() & b.isna())
    for col in cols:
        for i in equal.index[~equal[col]]:
            lines.append(f"Row {i + 2}, column '{col}': {a.at[i, col]!r} -> {b.at[i, col]!r}")
    for c in set(df1.columns) - set(df2.columns):
        lines.append(f"Column only in {file_1}: {c}")
    for c in set(df2.columns) - set(df1.columns):
        lines.append(f"Column only in {file_2}: {c}")
    total = max(df1.size, df2.size)
    matches = int(equal.values.sum()) if cols and rows else 0
    similarity = round(matches / total * 100, 2) if total else 100.0
    return "\n".join(lines), similarity


def compare_text(file_1: str, file_2: str) -> tuple[str, float, float]:
    t1 = read_text_from_file(file_1)
    t2 = read_text_from_file(file_2)
    l1 = [_normalise(x) for x in t1.splitlines()]
    l2 = [_normalise(x) for x in t2.splitlines()]
    diff = "\n".join(
        difflib.unified_diff(l1, l2, fromfile=file_1, tofile=file_2, lineterm="")
    )
    ratio_lines = round(difflib.SequenceMatcher(None, l1, l2).ratio() * 100, 2)
    w1 = re.findall(r"\w+", t1.lower())
    w2 = re.findall(r"\w+", t2.lower())
    ratio_words = round(difflib.SequenceMatcher(None, w1, w2, autojunk=False).ratio() * 100, 2)
    return diff, ratio_lines, ratio_words


def compare_docs(file_1: str, file_2: str, output_file: str | None) -> str:
    """Compare two documents and return the report (also written to output_file)."""
    log("warning", f"{file_1} and {file_2} are not byte-identical.")
    if file_1.lower().endswith(".xlsx") and file_2.lower().endswith(".xlsx"):
        diff, sim = compare_excel(file_1, file_2)
        report = f"Differences between {file_1} and {file_2}:\n{diff}\n\nCell-level similarity: {sim}%\n"
        log("info", f"Excel comparison done. Similarity: {sim}%")
    else:
        diff, rl, rw = compare_text(file_1, file_2)
        if not diff:
            diff = "(no line differences after whitespace normalisation)"
        report = (
            f"Differences between {file_1} and {file_2}:\n{diff}\n\n"
            f"Line-level similarity: {rl}%\nWord-level similarity: {rw}%\n"
        )
        log("info", f"Line similarity {rl}%, word similarity {rw}%")

    print(report)
    if output_file:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Output saved to {output_file}")
    return report


def html_diff(file_1: str, file_2: str, context: bool = False) -> str:
    """Side-by-side HTML diff of the extracted text of two files."""
    l1 = [_normalise(x) for x in read_text_from_file(file_1).splitlines()]
    l2 = [_normalise(x) for x in read_text_from_file(file_2).splitlines()]
    return difflib.HtmlDiff(wrapcolumn=80).make_file(
        l1, l2, os.path.basename(file_1), os.path.basename(file_2),
        context=context, numlines=3,
    )

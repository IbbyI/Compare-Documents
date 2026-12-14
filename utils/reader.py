from pathlib import Path

import pandas as pd


class ReadError(Exception):
    """Raised when a file cannot be read."""


def read_dataframe(path: str) -> pd.DataFrame:
    try:
        return pd.read_excel(path)
    except Exception as e:
        raise ReadError(f"Could not read Excel file '{path}': {e}") from e


def read_text_from_file(path: str) -> str:
    """Return plain text from a .txt, .docx, .pdf or .xlsx file (xlsx as CSV)."""
    suffix = Path(path).suffix.lower()
    try:
        if suffix == ".docx":
            from docx import Document

            doc = Document(path)
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.append("\t".join(c.text for c in row.cells))
            return "\n".join(parts)
        if suffix == ".pdf":
            import pymupdf

            with pymupdf.open(path) as f:
                return chr(12).join(page.get_text() for page in f)
        if suffix == ".xlsx":
            return read_dataframe(path).to_csv(index=False)
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except ReadError:
        raise
    except Exception as e:
        raise ReadError(f"Could not read '{path}': {e}") from e

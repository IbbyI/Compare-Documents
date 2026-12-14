import os
import tempfile

import streamlit as st
import streamlit.components.v1 as components

from utils.comparison import compare_excel, compare_text, html_diff
from utils.hash import file_hash
from utils.reader import ReadError

TYPES = ["txt", "pdf", "docx", "xlsx"]

st.set_page_config(page_title="Document compare", layout="wide")
st.title("Document comparison")

col_a, col_b = st.columns(2)
up_a = col_a.file_uploader("First file", type=TYPES, key="a")
up_b = col_b.file_uploader("Second file", type=TYPES, key="b")
changes_only = st.checkbox("Show changed regions only", value=False)


def save(upload, folder: str) -> str:
    path = os.path.join(folder, upload.name)
    with open(path, "wb") as f:
        f.write(upload.getbuffer())
    return path


if up_a and up_b:
    with tempfile.TemporaryDirectory() as tmp:
        d1, d2 = os.path.join(tmp, "a"), os.path.join(tmp, "b")
        os.makedirs(d1)
        os.makedirs(d2)
        p1, p2 = save(up_a, d1), save(up_b, d2)
        try:
            if file_hash(p1) == file_hash(p2):
                st.success("The files are byte-identical.")
            elif p1.lower().endswith(".xlsx") and p2.lower().endswith(".xlsx"):
                report, sim = compare_excel(p1, p2)
                st.metric("Cell-level similarity", f"{sim}%")
                st.text(report or "No cell differences.")
                st.download_button("Download report", report, "report.txt")
            else:
                _, ratio_lines, ratio_words = compare_text(p1, p2)
                m1, m2 = st.columns(2)
                m1.metric("Line-level similarity", f"{ratio_lines}%")
                m2.metric("Word-level similarity", f"{ratio_words}%")
                html = html_diff(p1, p2, context=changes_only)
                components.html(html, height=700, scrolling=True)
                st.download_button("Download HTML report", html, "diff.html", "text/html")
        except (ReadError, OSError) as e:
            st.error(str(e))
else:
    st.info("Upload two files to compare them.")

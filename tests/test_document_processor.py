from pathlib import Path

import pytest
from docx import Document
from streamlit.testing.v1 import AppTest

from src.document_processor import chunk_text, extract_text, load_chunks, save_upload
from src.rag_engine import Retriever

rows = [line.split("|")[1:-1] for line in Path("docs/sample_questions.md").read_text().splitlines()
        if line.startswith("|") and ".txt" in line]


def test_loading():
    """All four sample documents load"""
    assert len({c["source"] for c in load_chunks()}) == 4


def test_docx(tmp_path):
    """Text is extracted from DOCX"""
    doc = Document()
    doc.add_paragraph("Hello DOCX")
    doc.save(tmp_path / "a.docx")
    assert "Hello DOCX" in extract_text(tmp_path / "a.docx")


def test_pdf(tmp_path):
    """Text is extracted from PDF"""
    (tmp_path / "a.pdf").write_bytes(
        b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
        b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
        b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]/Contents 4 0 R"
        b"/Resources<</Font<</F1 5 0 R>>>>>>endobj\n4 0 obj<</Length 44>>stream\n"
        b"BT /F1 12 Tf 10 100 Td (Hello PDF) Tj ET\nendstream endobj\n"
        b"5 0 obj<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>endobj\n"
        b"trailer<</Root 1 0 R>>\nstartxref\n0\n%%EOF")
    assert "Hello PDF" in extract_text(tmp_path / "a.pdf")


def test_chunking():
    """Chunks respect the size limit"""
    chunks = chunk_text("word " * 500, size=200, overlap=20)
    assert len(chunks) > 1 and max(map(len, chunks)) <= 200


def test_upload_validation(tmp_path):
    """Unsupported or empty uploads are rejected"""
    for name, data in [("a.exe", b"x"), ("a.txt", b"  ")]:
        with pytest.raises(ValueError):
            save_upload(name, data, tmp_path)


@pytest.mark.parametrize("question,answer,source", [[c.strip() for c in r] for r in rows])
def test_retrieval(question, answer, source):
    """The expected document is among the retrieved chunks"""
    assert source in [h["source"] for h in Retriever(load_chunks()).search(question)]


@pytest.mark.parametrize("page", ["Chatbot", "Documents", "Student analytics", "Academic tools"])
def test_app_pages(page):
    """Each dashboard page renders without an exception"""
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception

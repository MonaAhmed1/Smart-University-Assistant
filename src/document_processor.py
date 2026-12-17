"""Read PDF, TXT and DOCX files and split them into chunks."""
import logging
from pathlib import Path

from docx import Document
from pypdf import PdfReader

SUPPORTED = {".pdf", ".txt", ".docx"}
MAX_BYTES = 5 * 1024 * 1024
DOCS_DIR = "data/documents"


def extract_text(path):
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".txt":
        return path.read_text(encoding="utf-8-sig")
    if suffix == ".pdf":
        return "\n\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if suffix == ".docx":
        doc = Document(path)
        cells = [c.text for t in doc.tables for r in t.rows for c in r.cells]
        return "\n\n".join([p.text for p in doc.paragraphs] + cells)
    raise ValueError(f"Unsupported file type: {suffix}")


def chunk_text(text, size=500, overlap=80):
    """Group paragraphs up to `size` characters; split very long ones with overlap."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be smaller than size")
    chunks, current = [], ""
    for paragraph in (p.strip() for p in text.split("\n\n")):
        if current and len(current) + len(paragraph) > size:
            chunks.append(current)
            current = ""
        current = f"{current}\n{paragraph}".strip()
        while len(current) > size:
            chunks.append(current[:size])
            current = current[size - overlap:]
    return chunks + [current] if current else chunks


def load_chunks(folder=DOCS_DIR):
    chunks = []
    for path in sorted(Path(folder).glob("*")):
        if path.suffix.lower() not in SUPPORTED:
            continue
        try:
            chunks += [{"source": path.name, "text": c} for c in chunk_text(extract_text(path))]
        except Exception as error:  # one broken file must not stop the app
            logging.warning("Could not read %s (%s)", path.name, type(error).__name__)
    return chunks


def save_upload(name, data, folder=DOCS_DIR):
    """Validate an uploaded document, then store it."""
    target = Path(folder) / Path(name).name
    if target.suffix.lower() not in SUPPORTED:
        raise ValueError("Only PDF, TXT and DOCX files are allowed.")
    if not data or len(data) > MAX_BYTES:
        raise ValueError("File is empty or larger than 5 MB.")
    if target.exists():
        raise ValueError("A document with this name already exists.")
    target.write_bytes(data)
    try:
        if not extract_text(target).strip():
            raise ValueError
    except Exception:
        target.unlink()
        raise ValueError("No readable text found in the file.")
    return target

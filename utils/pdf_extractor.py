import io
import os
from typing import Optional


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Extract plain text from a PDF file (bytes).
    Tries pdfplumber first, falls back to PyPDF2.
    """
    text = ""

    # ── pdfplumber (primary) ──────────────────────────────────────────────────
    try:
        import pdfplumber

        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = []
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages.append(page_text)
            text = "\n".join(pages)
        if text.strip():
            return text.strip()
    except Exception:
        pass

    # ── PyPDF2 (fallback) ─────────────────────────────────────────────────────
    try:
        import PyPDF2

        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                pages.append(page_text)
        text = "\n".join(pages)
    except Exception:
        pass

    return text.strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract plain text from a DOCX file (bytes)."""
    try:
        import docx

        doc = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also pull text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs)
    except Exception as exc:
        return ""


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Decode a plain-text file, trying UTF-8 then latin-1."""
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            return file_bytes.decode(encoding)
        except (UnicodeDecodeError, AttributeError):
            continue
    return ""


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Dispatch to the appropriate extractor based on file extension.
    Returns the extracted text or an empty string on failure.
    """
    if not file_bytes:
        return ""

    ext = os.path.splitext(filename.lower())[1]

    if ext == ".pdf":
        return extract_text_from_pdf(file_bytes)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(file_bytes)
    elif ext == ".txt":
        return extract_text_from_txt(file_bytes)
    else:
        # Last-ditch: try plain text decode
        return extract_text_from_txt(file_bytes)

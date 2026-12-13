from pathlib import Path

from charset_normalizer import from_path
from docx import Document
from pypdf import PdfReader


def extract_pdf(path: Path) -> str:
    """Read the text from every page of a PDF."""
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_docx(path: Path) -> str:
    """Read the text from every paragraph of a Word file."""
    doc = Document(path)
    return "\n".join(p.text for p in doc.paragraphs)


def extract_txt(path: Path) -> str:
    """Read a text file, detecting its encoding (important for Hebrew)."""
    result = from_path(path).best()
    return str(result) if result else ""
from pathlib import Path

from docs_search_mcp.extractors.documents import extract_docx, extract_pdf, extract_txt
from docs_search_mcp.extractors.presentations import extract_pptx

EXTRACTORS = {
    ".pdf": extract_pdf,
    ".docx": extract_docx,
    ".txt": extract_txt,
    ".md": extract_txt,
    ".pptx": extract_pptx,
}


def clean_text(text: str) -> str:
    """Remove empty lines and extra spaces at the start and end of lines."""
    lines = (line.strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def extract_text(path: Path) -> str:
    """Return searchable text for a file. Always includes the file name."""
    content = ""
    extractor = EXTRACTORS.get(path.suffix.lower())
    if extractor:
        try:
            content = clean_text(extractor(path))
        except Exception:
            content = ""  # damaged, locked or password-protected file
    return f"File name: {path.stem}\n{content}".strip()
import re

# Matches the position right before a line like "[Slide 12]"
SECTION_MARK = re.compile(r"(?=^\[Slide \d+\]$)", re.MULTILINE)


def split_into_sections(text: str) -> list[str]:
    """Split text at slide markers. Text without markers stays one section."""
    parts = [p.strip() for p in SECTION_MARK.split(text)]
    return [p for p in parts if p]


def split_text(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into chunks: one per slide, and long sections by size."""
    chunks = []
    for section in split_into_sections(text):
        chunks.extend(split_by_size(section, size, overlap))
    return chunks


def split_by_size(text: str, size: int = 800, overlap: int = 100) -> list[str]:
    """Split text into chunks of about `size` characters.
    Neighboring chunks share `overlap` characters, so nothing is lost at a cut."""
    text = text.strip()
    if not text:
        return []
    if len(text) <= size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            # Prefer cutting at a paragraph, then a line, then a sentence, then a space
            for sep in ("\n\n", "\n", ". ", " "):
                cut = text.rfind(sep, start + size // 2, end)
                if cut != -1:
                    end = cut + len(sep)
                    break
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
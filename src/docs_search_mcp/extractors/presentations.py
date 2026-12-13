from collections import Counter
from pathlib import Path

from pptx import Presentation


def extract_pptx(path: Path) -> str:
    """Read the text of every slide, without repeated footers or slide numbers."""
    prs = Presentation(path)

    # 1. Collect the non-empty lines of each slide
    slides = []
    for slide in prs.slides:
        lines = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for line in shape.text_frame.text.splitlines():
                    line = line.strip()
                    if line:
                        lines.append(line)
        slides.append(lines)

    # 2. Lines that appear on many slides (footer, course name) are noise
    counts = Counter(line for lines in slides for line in set(lines))
    limit = max(3, len(slides) // 2)
    repeated = {line for line, n in counts.items() if n >= limit}

    # 3. Build the text again, keeping a marker before every slide
    parts = []
    for number, lines in enumerate(slides, start=1):
        kept = [l for l in lines if l not in repeated and not l.isdigit()]
        parts.append(f"[Slide {number}]")
        parts.extend(kept)
    return "\n".join(parts)
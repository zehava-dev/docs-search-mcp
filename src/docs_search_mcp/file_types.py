from pathlib import Path

FILE_TYPES = {
    "document": {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf"},
    "presentation": {".pptx", ".ppt"},
    "spreadsheet": {".xlsx", ".xls", ".csv"},
    "audio": {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".wma"},
    "video": {".mp4", ".mov", ".avi", ".mkv", ".wmv"},
    "image": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic"},
    "archive": {".zip", ".rar", ".7z"},
}


def get_file_type(path: Path) -> str:
    """Return the type name of a file based on its extension."""
    ext = path.suffix.lower()
    for type_name, extensions in FILE_TYPES.items():
        if ext in extensions:
            return type_name
    return "other"

if __name__ == "__main__":
    examples = ["lecture.pptx", "song.mp3", "photo.JPG",
                "notes.pdf", "backup.rar", "unknown.xyz"]
    for name in examples:
        print(name, "->", get_file_type(Path(name)))
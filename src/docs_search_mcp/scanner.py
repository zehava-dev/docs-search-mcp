from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from docs_search_mcp.file_types import get_file_type


@dataclass
class FileRecord:
    path: str
    name: str
    file_type: str
    size_bytes: int
    modified: str


def scan_folder(folder: str) -> list[FileRecord]:
    """Find all files in a folder and its subfolders."""
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Folder not found: {folder}")

    records = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        try:
            stat = p.stat()
        except OSError:
            continue  # file is locked or we have no permission
        records.append(FileRecord(
            path=str(p),
            name=p.name,
            file_type=get_file_type(p),
            size_bytes=stat.st_size,
            modified=datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        ))
    return records

if __name__ == "__main__":
    files = scan_folder(r"C:\Users\User\Downloads")
    print("Total files:", len(files))
    for f in files[:10]:
        print(f.file_type, "|", f.name, "|", f.size_bytes, "bytes")
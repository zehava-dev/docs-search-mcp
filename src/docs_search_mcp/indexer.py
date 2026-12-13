import logging
from collections import Counter
from pathlib import Path

from docs_search_mcp import store
from docs_search_mcp.chunker import split_text
from docs_search_mcp.embedder import embed_passages
from docs_search_mcp.extractors import extract_text
from docs_search_mcp.scanner import FileRecord, scan_folder

log = logging.getLogger(__name__)


def build_chunks(record: FileRecord) -> list[str]:
    """Extract, split, and add the file name to every chunk."""
    header = f"File: {Path(record.name).stem} ({record.file_type})"
    content = extract_text(Path(record.path))
    chunks = split_text(content)
    if not chunks:
        return [header]  # no readable text (audio, image...): index the name only
    return [f"{header}\n{chunk}" for chunk in chunks]


def index_folder(folder: str) -> dict:
    """Index every file in a folder. Only new or changed files are processed."""
    root = str(Path(folder).expanduser().resolve())
    records = scan_folder(root)
    already = store.indexed_files(folder=root)  # {path: modified date}

    stats = Counter()
    errors = []
    seen = set()

    for record in records:
        seen.add(record.path)

        # Skip files that did not change since the last time
        if already.get(record.path) == record.modified:
            stats["unchanged"] += 1
            continue

        try:
            chunks = build_chunks(record)
            vectors = embed_passages(chunks)
            store.add_file(
                path=record.path, name=record.name, file_type=record.file_type,
                folder=root, modified=record.modified,
                chunks=chunks, vectors=vectors,
            )
            stats["updated" if record.path in already else "new"] += 1
            log.info("Indexed %s (%d chunks)", record.name, len(chunks))
        except Exception as e:
            errors.append(f"{record.name}: {e}")
            log.warning("Failed %s: %s", record.name, e)

    # Files that were deleted from the folder are removed from the index
    for old_path in set(already) - seen:
        store.remove_file(old_path)
        stats["removed"] += 1

    return {
        "folder": root,
        "files_found": len(records),
        "new": stats["new"],
        "updated": stats["updated"],
        "unchanged": stats["unchanged"],
        "removed": stats["removed"],
        "by_type": dict(Counter(r.file_type for r in records)),
        "errors": errors[:10],
    }
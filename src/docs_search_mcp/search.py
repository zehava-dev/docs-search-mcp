from datetime import datetime
from pathlib import Path

from docs_search_mcp import store
from docs_search_mcp.embedder import embed_query
from docs_search_mcp.extractors import extract_text
from docs_search_mcp.file_types import FILE_TYPES, get_file_type

VALID_TYPES = set(FILE_TYPES) | {"other"}
MAX_HIT_TEXT = 500      # characters of each search result sent to the AI
MAX_FILE_TEXT = 5000    # characters of a file returned by get_file_info


def search_files(query: str, file_type: str | None = None,
                 folder: str | None = None, top_k: int = 5) -> dict:
    """Search the index by meaning, with optional filters."""
    if file_type and file_type not in VALID_TYPES:
        return {"error": f"Unknown file_type '{file_type}'. "
                         f"Use one of: {sorted(VALID_TYPES)}"}
    if folder:
        folder = str(Path(folder).expanduser().resolve())
    top_k = max(1, min(top_k, 20))  # between 1 and 20 results

    hits = store.search(embed_query(query), top_k=top_k,
                        file_type=file_type, folder=folder)
    for hit in hits:
        hit["text"] = hit["text"][:MAX_HIT_TEXT]
    return {"query": query, "results": hits}


def get_file_info(path: str) -> dict:
    """Return details and text of one indexed file."""
    p = Path(path).expanduser().resolve()
    if str(p) not in store.indexed_files():
        return {"error": "This file is not in the index. "
                         "Only indexed files can be read."}
    if not p.is_file():
        return {"error": "The file no longer exists on disk."}

    stat = p.stat()
    text = extract_text(p)
    return {
        "path": str(p),
        "name": p.name,
        "file_type": get_file_type(p),
        "size_bytes": stat.st_size,
        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        "text": text[:MAX_FILE_TEXT],
        "text_truncated": len(text) > MAX_FILE_TEXT,
    }
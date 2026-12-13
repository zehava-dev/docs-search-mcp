import os
from pathlib import Path

import chromadb
from chromadb.config import Settings

# The index is saved in <project>/index_data (can be changed with INDEX_DIR)
DEFAULT_INDEX_DIR = Path(__file__).resolve().parents[2] / "index_data"
INDEX_DIR = Path(os.environ.get("INDEX_DIR", DEFAULT_INDEX_DIR))
COLLECTION_NAME = "files"

_collection = None


def get_collection():
    """Open the ChromaDB collection once and reuse it."""
    global _collection
    if _collection is None:
        client = chromadb.PersistentClient(
            path=str(INDEX_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},  # compare vectors by cosine similarity
            embedding_function=None,            # we create the vectors ourselves
        )
    return _collection


def remove_file(path: str) -> None:
    """Delete all chunks of one file from the index."""
    get_collection().delete(where={"path": path})


def add_file(path: str, name: str, file_type: str, folder: str, modified: str,
             chunks: list[str], vectors: list[list[float]]) -> None:
    """Save all chunks of one file. An older version of the file is replaced."""
    remove_file(path)
    if not chunks:
        return
    ids = [f"{path}::{i}" for i in range(len(chunks))]
    metadatas = [
        {"path": path, "name": name, "file_type": file_type,
         "folder": folder, "modified": modified, "chunk_index": i}
        for i in range(len(chunks))
    ]
    get_collection().add(
        ids=ids, documents=chunks, embeddings=vectors, metadatas=metadatas
    )


def indexed_files(folder: str | None = None) -> dict[str, str]:
    """Return {file path: modified date} for every file in the index."""
    where = {"folder": folder} if folder else None
    result = get_collection().get(where=where, include=["metadatas"])
    return {m["path"]: m["modified"] for m in result["metadatas"]}


def search(query_vector: list[float], top_k: int = 5,
           file_type: str | None = None, folder: str | None = None) -> list[dict]:
    """Find the chunks closest in meaning to the query vector."""
    conditions = []
    if file_type:
        conditions.append({"file_type": file_type})
    if folder:
        conditions.append({"folder": folder})

    if not conditions:
        where = None
    elif len(conditions) == 1:
        where = conditions[0]
    else:
        where = {"$and": conditions}

    result = get_collection().query(
        query_embeddings=[query_vector],
        n_results=top_k,
        where=where,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for text, meta, distance in zip(
        result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        hits.append({
            "file": meta["name"],
            "path": meta["path"],
            "file_type": meta["file_type"],
            "score": round(1 - distance, 3),  # 1 = identical meaning
            "text": text,
        })
    return hits
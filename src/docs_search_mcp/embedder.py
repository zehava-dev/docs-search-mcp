import os
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import truststore
truststore.inject_into_ssl()

from functools import lru_cache

from sentence_transformers import SentenceTransformer

# Previous model, kept for comparison: "paraphrase-multilingual-MiniLM-L12-v2"
MODEL_NAME = "intfloat/multilingual-e5-small"


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    """Load the model once and reuse it (loading takes a few seconds)."""
    return SentenceTransformer(MODEL_NAME)


def _encode(texts: list[str]) -> list[list[float]]:
    vectors = get_model().encode(
        texts, normalize_embeddings=True, show_progress_bar=False
    )
    return vectors.tolist()


def embed_passages(texts: list[str]) -> list[list[float]]:
    """Turn document chunks into vectors. E5 needs the 'passage: ' prefix."""
    return _encode(["passage: " + t for t in texts])


def embed_query(text: str) -> list[float]:
    """Turn a search question into a vector. E5 needs the 'query: ' prefix."""
    return _encode(["query: " + text])[0]
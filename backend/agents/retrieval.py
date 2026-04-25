import json
from pathlib import Path
from typing import Dict, List

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent.parent
VECTOR_DIR = BASE_DIR / "vector_store"
INDEX_PATH = VECTOR_DIR / "index.faiss"
METADATA_PATH = VECTOR_DIR / "metadata.json"

_model = None
_index = None
_metadata = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model


def _load_index_and_metadata():
    global _index, _metadata
    if _index is None:
        _index = faiss.read_index(str(INDEX_PATH))
    if _metadata is None:
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            _metadata = json.load(f)
    return _index, _metadata


def _normalize(vecs: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(vecs, axis=1, keepdims=True)
    norm[norm == 0] = 1e-12
    return vecs / norm


def retrieval_agent(query: Dict, top_k: int = 5) -> List[Dict]:
    search_query = f"{query.get('search_query', '')} {' '.join(query.get('keywords', []))}".strip()
    if not search_query:
        search_query = "general technology invention"

    index, metadata = _load_index_and_metadata()
    model = _get_model()

    query_embedding = model.encode([search_query], convert_to_numpy=True)
    query_embedding = _normalize(query_embedding).astype("float32")
    scores, indices = index.search(query_embedding, top_k)

    results: List[Dict] = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        patent = metadata[idx]
        normalized_score = float((float(score) + 1.0) / 2.0)
        normalized_score = max(0.0, min(1.0, normalized_score))
        source_url = patent.get("source_url") or f"https://patents.google.com/patent/{patent['id']}"
        results.append(
            {
                "id": patent["id"],
                "title": patent["title"],
                "abstract": patent["abstract"],
                "score": round(normalized_score, 4),
                "source_url": source_url,
            }
        )
    return results

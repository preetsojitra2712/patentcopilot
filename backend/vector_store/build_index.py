import json
from pathlib import Path
from typing import List, Dict

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "patents.json"
INDEX_PATH = BASE_DIR / "vector_store" / "index.faiss"
METADATA_PATH = BASE_DIR / "vector_store" / "metadata.json"


def _normalize(vecs: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    norms[norms == 0] = 1e-12
    return vecs / norms


def load_patents() -> List[Dict]:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        patents = json.load(f)
    if not isinstance(patents, list) or not patents:
        raise ValueError("patents.json is empty or invalid")
    return patents


def build_index() -> None:
    patents = load_patents()
    texts = [f"{p['title']}. {p['abstract']}" for p in patents]
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    embeddings = model.encode(texts, convert_to_numpy=True).astype("float32")
    embeddings = _normalize(embeddings).astype("float32")

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(patents, f, indent=2)

    print(f"[PatentCopilot] Built FAISS index with {len(patents)} patents.")


def build_index_if_missing(force: bool = False) -> None:
    needs_rebuild = force or not INDEX_PATH.exists() or not METADATA_PATH.exists()
    if not needs_rebuild:
        try:
            faiss.read_index(str(INDEX_PATH))
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                json.load(f)
            return
        except Exception:
            needs_rebuild = True

    if needs_rebuild:
        print("[PatentCopilot] Creating local vector index...")
        build_index()


if __name__ == "__main__":
    build_index_if_missing(force=True)

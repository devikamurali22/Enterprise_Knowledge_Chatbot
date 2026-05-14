from typing import Dict, List
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from .config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL_NAME
from .document_loader import discover_documents
from .text_splitter import chunk_text


def get_collection(reset: bool = False):
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    if reset:
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
    embedding_fn = SentenceTransformerEmbeddingFunction(model_name=EMBEDDING_MODEL_NAME)
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"},
    )


def build_index(data_dir, reset: bool = True) -> int:
    collection = get_collection(reset=reset)
    documents = discover_documents(data_dir)
    ids: List[str] = []
    texts: List[str] = []
    metadatas: List[Dict[str, str]] = []

    for doc_idx, doc in enumerate(documents):
        for chunk_idx, chunk in enumerate(chunk_text(doc["text"])):
            ids.append(f"doc{doc_idx}_chunk{chunk_idx}")
            texts.append(chunk)
            metadatas.append({
                "source": doc["file_name"],
                "path": doc["path"],
                "chunk": str(chunk_idx),
            })

    if ids:
        collection.add(ids=ids, documents=texts, metadatas=metadatas)
    return len(ids)


def search(query: str, top_k: int = 5) -> List[Dict[str, str]]:
    collection = get_collection(reset=False)
    if collection.count() == 0:
        return []
    results = collection.query(query_texts=[query], n_results=top_k)
    matches = []
    for doc, meta, dist in zip(
        results.get("documents", [[]])[0],
        results.get("metadatas", [[]])[0],
        results.get("distances", [[]])[0],
    ):
        matches.append({
            "text": doc,
            "source": meta.get("source", "unknown"),
            "path": meta.get("path", ""),
            "distance": float(dist),
        })
    return matches

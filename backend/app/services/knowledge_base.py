import hashlib
import re
import numpy as np
import faiss
from openai import OpenAI
from app.core.config import settings
from app.services.catalog import PRODUCTS, CATALOG_SOURCE

def _hashed_embedding(text: str, dimensions: int = 512) -> np.ndarray:
    vector = np.zeros(dimensions, dtype=np.float32)
    for token in re.findall(r"[a-z0-9]+", text.lower()):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "little") % dimensions
        vector[index] += 1.0 if digest[4] & 1 else -1.0
    norm = np.linalg.norm(vector)
    if norm:
        vector /= norm
    return vector

class ProductKnowledgeBase:
    def __init__(self):
        self.documents = []
        self.index = None
        self.mode = None
        self.client = None

    def _build_documents(self):
        docs = []
        for plan in PRODUCTS:
            text = (
                f"Zoho CRM {plan['name']} edition. Best for: {plan['best_for']}. "
                f"Features: {', '.join(plan['highlights'])}. "
                f"Annual billing: INR {plan['price_inr_annual']} per user per month. "
                f"Monthly billing: INR {plan['price_inr_monthly']} per user per month. "
                f"{CATALOG_SOURCE['tax_note']}"
            )
            docs.append({"id": plan["id"], "title": plan["name"], "content": text, "source": CATALOG_SOURCE["url"]})
        self.documents = docs

    def _openai_embeddings(self, texts):
        if self.client is None:
            self.client = OpenAI(api_key=settings.openai_api_key)
        response = self.client.embeddings.create(model="text-embedding-3-small", input=texts)
        return np.asarray([item.embedding for item in response.data], dtype=np.float32)

    def _ensure_index(self):
        if self.index is not None:
            return
        self._build_documents()
        texts = [doc["content"] for doc in self.documents]
        if settings.openai_api_key:
            try:
                vectors = self._openai_embeddings(texts)
                self.mode = "openai_text_embedding_3_small"
            except Exception:
                vectors = np.asarray([_hashed_embedding(text) for text in texts], dtype=np.float32)
                self.mode = "deterministic_token_hash_fallback"
        else:
            vectors = np.asarray([_hashed_embedding(text) for text in texts], dtype=np.float32)
            self.mode = "deterministic_token_hash_fallback"
        faiss.normalize_L2(vectors)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def search(self, query: str, top_k: int = 3):
        if not query or not query.strip():
            return []
        self._ensure_index()
        if self.mode == "openai_text_embedding_3_small":
            try:
                query_vector = self._openai_embeddings([query])
            except Exception:
                self.index = None
                self.mode = None
                self.client = None
                self._ensure_index()
                query_vector = np.asarray([_hashed_embedding(query)], dtype=np.float32)
        else:
            query_vector = np.asarray([_hashed_embedding(query)], dtype=np.float32)
        faiss.normalize_L2(query_vector)
        scores, indices = self.index.search(query_vector, min(max(top_k, 1), len(self.documents)))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            doc = self.documents[int(idx)]
            results.append({**doc, "score": float(score), "embedding_mode": self.mode})
        return results

knowledge_base = ProductKnowledgeBase()

def search_products(query: str, top_k: int = 3):
    return knowledge_base.search(query, top_k)

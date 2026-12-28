import os, json, faiss, numpy as np
from app.config import settings
from app.rag.embeddings import embed_texts


def _norm_text(t: str) -> str:
    return " ".join(t.lower().split())


class VectorStore:
    def __init__(self):
        os.makedirs(settings.VECTOR_DIR, exist_ok=True)
        self.index_path = os.path.join(settings.VECTOR_DIR, "index.faiss")
        self.meta_path  = os.path.join(settings.VECTOR_DIR, "meta.json")
        self.vec_path   = os.path.join(settings.VECTOR_DIR, "vectors.npy")
        self.index, self.meta, self.vectors = None, [], None
        self._load()

    def _load(self):
        if all(os.path.exists(p) for p in (self.index_path, self.meta_path, self.vec_path)):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, "r", encoding="utf-8") as f:
                self.meta = json.load(f)
            self.vectors = np.load(self.vec_path)

    def _save(self):
        if self.index is not None:
            faiss.write_index(self.index, self.index_path)
            with open(self.meta_path, "w", encoding="utf-8") as f:
                json.dump(self.meta, f, ensure_ascii=False)
            np.save(self.vec_path, self.vectors)
        else:
            for p in (self.index_path, self.meta_path, self.vec_path):
                if os.path.exists(p):
                    os.remove(p)

    def add(self, chunks: list[dict]):
        existing = {_norm_text(m["text"]) for m in self.meta}
        unique_chunks = []
        for c in chunks:
            key = _norm_text(c["text"])
            if key in existing:
                continue
            existing.add(key)
            unique_chunks.append(c)

        if not unique_chunks:
            return

        vecs = embed_texts([c["text"] for c in unique_chunks]).astype("float32")
        self.vectors = vecs if self.vectors is None else np.vstack([self.vectors, vecs])
        if self.index is None:
            self.index = faiss.IndexFlatIP(vecs.shape[1])
        self.index.add(vecs)

        for c in unique_chunks:
            self.meta.append({
                "document_id": c["document_id"],
                "filename": c["filename"],
                "page": c["page"],
                "text": c["text"],
            })
        self._save()

    def search(self, query_vec, top_k=5, document_ids=None):
        if self.index is None or self.index.ntotal == 0:
            return []

        # fetch more candidates so duplicates can be filtered out
        candidate_k = min(max(top_k * 5, 20), self.index.ntotal)
        scores, idxs = self.index.search(
            np.asarray(query_vec, dtype="float32").reshape(1, -1), candidate_k
        )

        results = []
        seen = set()
        for score, idx in zip(scores[0], idxs[0]):
            if idx == -1:
                continue
            m = self.meta[idx]
            if document_ids and m["document_id"] not in document_ids:
                continue
            key = _norm_text(m["text"])
            if key in seen:
                continue
            seen.add(key)
            results.append({
                "document_id": m["document_id"],
                "filename": m["filename"],
                "page": m["page"],
                "chunk_id": f"doc{m['document_id']}-p{m['page']}-i{idx}",
                "score": float(score),
                "text": m["text"],
            })
            if len(results) >= top_k:
                break
        return results

    def get_all_chunks(self, filename: str | None = None, max_chunks: int = 60):
        out = []
        seen = set()
        for idx, m in enumerate(self.meta):
            if filename and filename.lower().strip() not in m["filename"].lower():
                continue
            key = _norm_text(m["text"])
            if key in seen:
                continue
            seen.add(key)
            out.append({
                "document_id": m["document_id"],
                "filename": m["filename"],
                "page": m["page"],
                "chunk_id": f"doc{m['document_id']}-p{m['page']}-i{idx}",
                "score": 1.0,
                "text": m["text"],
            })
            if len(out) >= max_chunks:
                break
        return out

    def latest_filename(self) -> str | None:
        return self.meta[-1]["filename"] if self.meta else None

    def delete_document(self, document_id: int):
        keep = [i for i, m in enumerate(self.meta) if m["document_id"] != document_id]
        if len(keep) == len(self.meta):
            return
        self.meta = [self.meta[i] for i in keep]
        if keep:
            self.vectors = self.vectors[keep]
            self.index = faiss.IndexFlatIP(self.vectors.shape[1])
            self.index.add(self.vectors)
        else:
            self.vectors, self.index = None, None
        self._save()


store = VectorStore()
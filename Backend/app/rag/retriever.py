import re
from app.rag.embeddings import embed_query
from app.rag.vectorstore import store

FULL_DOC_KEYWORDS = [
    "sara", "saara", "poora", "pura", "poori", "puri",
    "full", "entire", "whole", "complete",
    "all text", "all content", "read all",
    "summarize", "summary", "translate",
    "kya likha", "sab kuch", "sab batao", "everything",
]


def _wants_full_doc(question: str) -> bool:
    q = question.lower()
    return any(k in q for k in FULL_DOC_KEYWORDS)


def _extract_filename(question: str) -> str | None:
    m = re.search(r"\[Attached doc:\s*([^\]]+)\]", question, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m2 = re.search(r"([\w\-. ()]+\.(?:pdf|docx|txt|md))", question, re.IGNORECASE)
    return m2.group(1).strip() if m2 else None


def retrieve(question: str, top_k: int = 5, document_ids=None):
    filename = _extract_filename(question)

    # 1) If a filename is attached or mentioned, fetch ALL unique chunks of that file
    if filename:
        all_chunks = store.get_all_chunks(filename=filename, max_chunks=40)
        if all_chunks:
            # For small files (e.g. 1-page Hanuman Chalisa), send ALL chunks to LLM
            if len(all_chunks) <= 15 or _wants_full_doc(question):
                return all_chunks
            # For large files, run similarity search scoped to that file only
            doc_ids = list({c["document_id"] for c in all_chunks})
            return store.search(embed_query(question), top_k=top_k, document_ids=doc_ids)

    # 2) Full-document intent without filename -> use latest uploaded file
    if _wants_full_doc(question):
        latest = store.latest_filename()
        if latest:
            chunks = store.get_all_chunks(filename=latest, max_chunks=40)
            if chunks:
                return chunks

    # 3) Normal vector search
    return store.search(embed_query(question), top_k=top_k, document_ids=document_ids)
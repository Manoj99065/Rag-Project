from app.config import settings

def chunk_pages(pages: list[dict], document_id: int, filename: str) -> list[dict]:
    chunks = []
    size = settings.CHUNK_SIZE
    overlap = settings.CHUNK_OVERLAP

    for p in pages:
        text = p["text"]
        start = 0
        while start < len(text):
            end = start + size
            piece = text[start:end].strip()
            if piece:
                chunks.append({
                    "document_id": document_id,
                    "filename": filename,
                    "page": p["page"],
                    "text": piece,
                })
            if end >= len(text):
                break
            start = end - overlap
    return chunks
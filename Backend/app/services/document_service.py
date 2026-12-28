import os, shutil
from app.config import settings
from app.rag.loader import load_document
from app.rag.chunker import chunk_pages
from app.rag.vectorstore import store
from app.models.models import Document

def _save_file(file) -> str:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return path

def process_document(db, file) -> Document:
    path = _save_file(file)
    ext = os.path.splitext(file.filename)[1].lower().lstrip(".")

    doc = Document(filename=file.filename, filepath=path, file_type=ext, status="processing")
    db.add(doc); db.commit(); db.refresh(doc)

    try:
        pages  = load_document(path)
        chunks = chunk_pages(pages, doc.id, doc.filename)
        store.add(chunks)
        doc.num_pages, doc.num_chunks, doc.status = len(pages), len(chunks), "ready"
    except Exception as e:
        doc.status = f"failed: {e}"
    db.commit(); db.refresh(doc)
    return doc

def delete_document(db, doc_id: int) -> bool:
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc: return False
    store.delete_document(doc.id)
    if os.path.exists(doc.filepath):
        os.remove(doc.filepath)
    db.delete(doc); db.commit()
    return True
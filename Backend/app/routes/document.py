from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.models import Document
from app.schemas.schemas import DocumentOut
from app.services.document_service import delete_document

router = APIRouter()

@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).order_by(Document.uploaded_at.desc()).all()

@router.delete("/documents/{doc_id}")
def delete(doc_id: int, db: Session = Depends(get_db)):
    if not delete_document(db, doc_id):
        raise HTTPException(404, "Document not found")
    return {"deleted": doc_id}
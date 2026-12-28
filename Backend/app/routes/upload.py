from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.services.document_service import process_document
from app.schemas.schemas import DocumentOut

router = APIRouter()

@router.post("/upload", response_model=DocumentOut)
async def upload(file: UploadFile = File(...), db: Session = Depends(get_db)):
    return process_document(db, file)
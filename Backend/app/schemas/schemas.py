from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class DocumentOut(BaseModel):
    id: int
    filename: str
    file_type: Optional[str]
    num_pages: int
    num_chunks: int
    status: str
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"
    document_ids: Optional[List[int]] = None
    top_k: Optional[int] = None
    language: str = "English"
    image_name: Optional[str] = None
    image_base64: Optional[str] = None  # data:image/png;base64,...


class Source(BaseModel):
    document_id: int
    filename: str
    page: int
    chunk_id: str
    score: float
    preview: str


class ChatResponse(BaseModel):
    answer: str
    sources: List[Source]


class ChatHistoryOut(BaseModel):
    id: int
    session_id: str
    question: str
    answer: str
    sources: str
    created_at: datetime

    class Config:
        from_attributes = True
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database.db import Base

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    filepath = Column(String, nullable=False)
    file_type = Column(String)
    num_pages = Column(Integer, default=0)
    num_chunks = Column(Integer, default=0)
    status = Column(String, default="processing")
    uploaded_at = Column(DateTime, server_default=func.now())

class ChatMessage(Base):
    __tablename__ = "chat_messages"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True, default="default")
    question = Column(Text)
    answer = Column(Text)
    sources = Column(Text)     # JSON string
    created_at = Column(DateTime, server_default=func.now())
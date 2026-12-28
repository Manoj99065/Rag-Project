import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import get_db
from app.models.models import ChatMessage
from app.schemas.schemas import ChatRequest, ChatResponse, Source, ChatHistoryOut
from app.rag.retriever import retrieve
from app.rag.generator import generate_answer
from app.config import settings

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    try:
        print("DEBUG image_name:", req.image_name)
        print("DEBUG image_base64 len:", len(req.image_base64 or ""))

        # If only an image is attached, do NOT retrieve unrelated PDF chunks
        only_image = bool(req.image_base64) and "[Attached doc:" not in req.question

        if only_image:
            results = []
        else:
            results = retrieve(
                req.question,
                top_k=req.top_k or settings.TOP_K,
                document_ids=req.document_ids,
            )

        answer = generate_answer(
            req.question,
            results,
            language=req.language,
            image_name=req.image_name,
            image_base64=req.image_base64,
        )
    except Exception as e:
        print("CHAT ERROR:", repr(e))
        raise HTTPException(status_code=502, detail=f"LLM error: {e}")

    sources = [
        Source(
            document_id=r["document_id"],
            filename=r["filename"],
            page=r["page"],
            chunk_id=r["chunk_id"],
            score=round(r["score"], 4),
            preview=r["text"][:200],
        )
        for r in results
    ]

    # Show attached image in citations when only image was used
    if req.image_base64 and req.image_name and not sources:
        sources.append(
            Source(
                document_id=0,
                filename=req.image_name,
                page=1,
                chunk_id="image-attachment",
                score=1.0,
                preview="[Attached image analyzed by vision model]",
            )
        )

    db.add(
        ChatMessage(
            session_id=req.session_id,
            question=req.question,
            answer=answer,
            sources=json.dumps([s.model_dump() for s in sources]),
        )
    )
    db.commit()

    return ChatResponse(answer=answer, sources=sources)


@router.get("/history", response_model=list[ChatHistoryOut])
def history(session_id: str = "default", db: Session = Depends(get_db)):
    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
        .all()
    )
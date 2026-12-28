# import os
# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from app.config import settings
# from app.database.db import Base, engine
# from app.models import models
# from app.routes import upload, document, chat
# from app.rag.embeddings import embed_texts

# Base.metadata.create_all(bind=engine)

# app = FastAPI(title=settings.APP_NAME)

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
#     allow_credentials=False,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(upload.router)
# app.include_router(document.router)
# app.include_router(chat.router)


# @app.on_event("startup")
# def warmup_embeddings():
#     try:
#         embed_texts(["warmup"])
#     except Exception as e:
#         print("Embedding warmup skipped:", e)


# @app.get("/health")
# def health():
#     return {"status": "ok", "app": settings.APP_NAME, "llm": settings.LLM_PROVIDER}


# if __name__ == "__main__":
#     import uvicorn
#     port = int(os.environ.get("PORT", 8000))
#     uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)



import os
import sys

# Add the Backend/ folder (parent of app/) to Python path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.db import Base, engine
from app.models import models
from app.routes import upload, document, chat
from app.rag.embeddings import embed_texts

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(document.router)
app.include_router(chat.router)


@app.on_event("startup")
def warmup_embeddings():
    try:
        embed_texts(["warmup"])
    except Exception as e:
        print("Embedding warmup skipped:", e)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME, "llm": settings.LLM_PROVIDER}


if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    # Pass app object directly so it works from inside app/ folder
    uvicorn.run(app, host="0.0.0.0", port=port)
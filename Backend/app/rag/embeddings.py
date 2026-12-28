from sentence_transformers import SentenceTransformer
from app.config import settings

_model = None

def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL)
    return _model

def embed_texts(texts: list[str]):
    return _get_model().encode(texts, normalize_embeddings=True, show_progress_bar=False)

def embed_query(text: str):
    return embed_texts([text])[0]
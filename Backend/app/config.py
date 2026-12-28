from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "IntelliDoc AI"
    LLM_PROVIDER: str = "groq"
    VISION_PROVIDER: str = "ollama"  # "ollama" | "gemini" | "openai"

    # Ollama
    OLLAMA_BASE_URL: str = "http://localhost:11434/v1"
    OLLAMA_MODEL: str = "llama3.2:1b"
    OLLAMA_VISION_MODEL: str = "moondream"

    # Groq
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-20b"

    # Gemini (OpenAI-compatible)
    GEMINI_BASE_URL: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    GEMINI_API_KEY: str = ""
    GEMINI_VISION_MODEL: str = "gemini-2.0-flash"

    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_VISION_MODEL: str = "gpt-4o-mini"

    # RAG
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 150
    TOP_K: int = 10
    UPLOAD_DIR: str = "uploads"
    VECTOR_DIR: str = "vector_db"
    DATABASE_URL: str = "sqlite:///./intellidoc.db"
    ALLOWED_ORIGINS: str = "*"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
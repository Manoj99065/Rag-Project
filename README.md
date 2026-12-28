# RAG Project

A Retrieval-Augmented Generation application that lets you upload documents and ask questions about them. It retrieves relevant chunks from your documents using vector similarity search and generates answers using a language model.
Designed and built an end-to-end GenAI RAG application with FastAPI, FAISS, Sentence Transformers, and React.
Implemented document chunking, vector indexing, deduplication, and semantic retrieval with page-level source attribution.
Integrated dual LLM inference (Groq cloud API + local Ollama) with provider switching via environment variables.
Added multimodal image understanding using local moondream vision model while keeping document RAG separate.
Built a responsive dark-mode dashboard UI with chat history persistence, sidebar resizing, theme/font/language customization, and chat export.
Solved real-world RAG issues: Hindi/Devanagari Unicode PDF extraction (PyMuPDF), duplicate vector filtering, CORS/502 error handling, and full-document context expansion.

## Features

- Upload and parse documents
- Semantic retrieval using vector similarity search
- Answers generated from retrieved context
- Runs offline with `TRANSFORMERS_OFFLINE=1`
- Web interface for chatting with documents
- Persistent vector store for embeddings

## Tech Stack

- Backend: Python, FastAPI
- Embeddings: HuggingFace Transformers
- Vector Store: FAISS
- LLM: Local model
- Frontend: React

## Project Structure
Rag Project/
│
├── Backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app, CORS, warmup, /health, router includes
│   │   ├── config.py                # Settings (.env): LLM_PROVIDER, VISION_PROVIDER, models, RAG limits
│   │   │
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   └── db.py                # SQLAlchemy engine, SessionLocal, Base, get_db()
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── models.py            # Document, ChatMessage tables
│   │   │
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── schemas.py           # DocumentOut, ChatRequest (with image_base64), Source, ChatResponse, ChatHistoryOut
│   │   │
│   │   ├── rag/
│   │   │   ├── __init__.py
│   │   │   ├── loader.py            # PDF (PyMuPDF/fitz), DOCX, TXT/MD, image placeholder + Unicode cleanup
│   │   │   ├── chunker.py           # Splits pages into chunks (CHUNK_SIZE, CHUNK_OVERLAP)
│   │   │   ├── embeddings.py        # SentenceTransformer (BAAI/bge-small-en-v1.5)
│   │   │   ├── vectorstore.py       # FAISS store, deduplication, get_all_chunks(), delete_document()
│   │   │   ├── retriever.py         # Normal similarity search + full-document mode + attached-file routing
│   │   │   └── generator.py         # LLM/Vision routing (Groq, Ollama, Gemini, OpenAI), prompt + citations
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── document_service.py  # Save upload, extract, chunk, embed, store in FAISS + DB
│   │   │
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── upload.py            # POST /upload
│   │       ├── document.py          # GET /documents, DELETE /documents/{doc_id}
│   │       └── chat.py              # POST /chat, GET /history
│   │
│   ├── uploads/                     # Uploaded PDF/DOCX/TXT files
│   ├── vector_db/                   # index.faiss, meta.json, vectors.npy
│   ├── venv/                        # Python virtual environment
│   ├── intellidoc.db                # SQLite database
│   ├── .env                         # API keys & provider configuration (do not commit)
│   └── requirements.txt             # Python dependencies
│
├── frontend/
│   ├── public/
│   │   └── favicon.svg              # App icon
│   │
│   ├── src/
│   │   ├── main.jsx                 # React entry point
│   │   ├── index.css                # Tailwind CSS + dark scrollbar + feature-card styles
│   │   ├── App.jsx                  # Layout, sidebar resize, theme/font/language state
│   │   │
│   │   ├── constants/
│   │   │   └── theme.js             # THEMES (8 colors), FONTS, LANGUAGES
│   │   │
│   │   ├── services/
│   │   │   └── api.js               # uploadFile, getDocuments, deleteDocument, askQuestion, getHistory
│   │   │
│   │   ├── components/
│   │   │   └── Sidebar.jsx          # New Chat, chat history (Pinned/Today/Yesterday/7 days), settings, Sign In slot
│   │   │
│   │   └── pages/
│   │       ├── Chat.jsx             # Welcome cards, chat bubbles, citations, + menu (Doc/Image), FileReader Base64
│   │       ├── Documents.jsx        # Drag & drop upload, indexed documents table, delete
│   │       └── Dashboard.jsx        # Stats cards (Documents, Ready, Pages, Chunks), recent docs
│   │
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── node_modules/
│
├── .gitignore                       # Ignore venv, node_modules, .env, uploads, vector_db, *.db
└── README.md



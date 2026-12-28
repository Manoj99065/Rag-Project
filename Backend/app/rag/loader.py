import os
import unicodedata
# import fitz  # pymupdf
import pymupdf as fitz
from docx import Document as DocxDocument


def _clean_text(text: str) -> str:
    """Normalize Unicode and clean broken PDF extraction characters."""
    text = unicodedata.normalize("NFC", text)
    # Remove private-use / replacement glyphs from broken legacy Hindi fonts
    cleaned = []
    for ch in text:
        code = ord(ch)
        if ch == "\ufffd":
            continue
        if 0xE000 <= code <= 0xF8FF:
            continue
        cleaned.append(ch)
    text = "".join(cleaned)
    text = text.replace("\u00a0", " ")
    return text.strip()


def load_document(filepath: str) -> list[dict]:
    """Returns [{'page': 1, 'text': '...'}, ...]"""
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".pdf":
        doc = fitz.open(filepath)
        pages = []
        for i, page in enumerate(doc):
            text = page.get_text("text") or ""
            text = _clean_text(text)
            if text:
                pages.append({"page": i + 1, "text": text})
        doc.close()
        return pages

    if ext == ".docx":
        doc = DocxDocument(filepath)
        text = _clean_text("\n".join(p.text for p in doc.paragraphs))
        return [{"page": 1, "text": text}] if text else []

    if ext in (".txt", ".md"):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = _clean_text(f.read())
        return [{"page": 1, "text": text}] if text else []

    # Safe placeholder for image uploads so backend doesn't crash.
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        filename = os.path.basename(filepath)
        return [
            {
                "page": 1,
                "text": (
                    f"[Uploaded image: {filename}]\n"
                    "Image was uploaded. Text extraction from images requires OCR "
                    "(can be added later with pytesseract or easyocr)."
                ),
            }
        ]

    raise ValueError(f"Unsupported file type: {ext}")
from openai import OpenAI
from app.config import settings


def _client():
    if settings.LLM_PROVIDER == "ollama":
        return OpenAI(base_url=settings.OLLAMA_BASE_URL, api_key="ollama")
    if settings.LLM_PROVIDER == "groq":
        return OpenAI(base_url=settings.GROQ_BASE_URL, api_key=settings.GROQ_API_KEY)
    return OpenAI(api_key=settings.OPENAI_API_KEY)


def _vision_client():
    vp = (getattr(settings, "VISION_PROVIDER", None) or settings.LLM_PROVIDER).lower()
    if vp == "gemini":
        return OpenAI(base_url=settings.GEMINI_BASE_URL, api_key=settings.GEMINI_API_KEY)
    if vp == "openai":
        return OpenAI(api_key=settings.OPENAI_API_KEY)
    if vp == "ollama":
        return OpenAI(base_url=settings.OLLAMA_BASE_URL, api_key="ollama")
    return _client()


def _model_name(has_image: bool = False):
    if has_image:
        vp = (getattr(settings, "VISION_PROVIDER", None) or settings.LLM_PROVIDER).lower()
        if vp == "gemini":
            return settings.GEMINI_VISION_MODEL
        if vp == "openai":
            return settings.OPENAI_VISION_MODEL
        if vp == "ollama":
            return settings.OLLAMA_VISION_MODEL
        return getattr(settings, "GROQ_VISION_MODEL", settings.GROQ_MODEL)

    if settings.LLM_PROVIDER == "ollama":
        return settings.OLLAMA_MODEL
    if settings.LLM_PROVIDER == "groq":
        return settings.GROQ_MODEL
    return settings.OPENAI_MODEL


def _build_context(results, max_total_chars=25000):
    parts = []
    total = 0
    for i, r in enumerate(results, 1):
        text = r["text"]
        if total + len(text) > max_total_chars:
            remaining = max_total_chars - total
            if remaining <= 0:
                break
            text = text[:remaining]
        parts.append(f"[Source {i}] {r['filename']} (page {r['page']})\n{text}")
        total += len(text)
    return "\n\n".join(parts)


def _wants_full_document(question: str) -> bool:
    q = question.lower()
    keywords = [
        "sara", "saara", "poora", "pura", "poori", "puri",
        "full", "entire", "whole", "complete",
        "all text", "all content", "read all",
        "summarize", "summary", "translate",
        "kya likha", "sab kuch", "sab batao", "everything",
        "poora text", "full document", "complete text",
    ]
    return any(k in q for k in keywords)


def generate_answer(
    question: str,
    results: list[dict],
    language: str = "English",
    image_name: str | None = None,
    image_base64: str | None = None,
) -> str:
    has_image = bool(image_base64)

    if not results and not has_image and not image_name:
        return (
            "I couldn't find any relevant information in the uploaded documents. "
            "Please upload a document first or attach an image."
        )

    full_mode = _wants_full_document(question)
    context_block = _build_context(results) if results else "No document context retrieved."

    if has_image:
        prompt = f"""You are a vision-enabled assistant for IntelliDoc AI.
Look carefully at the attached image and answer the user's question based on what is visible in the image.
If the user asks in Hindi/Hinglish, reply in Hindi/Hinglish. Otherwise reply in {language}.
If relevant document context is also provided, you may use it.
If the answer cannot be determined from the image, say so clearly.

Document Context (optional):
{context_block}

User Question: {question}

Answer:"""
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_base64}},
                ],
            }
        ]
    else:
        image_note = f"\nNote: The user attached an image named '{image_name}'." if image_name else ""
        prompt = f"""You are a helpful assistant for IntelliDoc AI.
Use the provided context below to answer the user's question.
- Read ALL provided [Source] blocks carefully.
- If the user asks for specific facts, names, or verses, scan the context and extract the exact answer.
- If the user asks for the full document, include the complete relevant content in order.
- Only say you don't know if the answer is truly absent.
- Cite sources inline like [Source 1].
- Answer in the same language as the user's question (or {language}).

Context:
{context_block}
{image_note}

Question: {question}

Answer:"""
        messages = [{"role": "user", "content": prompt}]

    model = _model_name(has_image=has_image)
    client = _vision_client() if has_image else _client()

    kwargs = {
        "model": model,
        "messages": messages,
    }

    vp = (getattr(settings, "VISION_PROVIDER", None) or settings.LLM_PROVIDER).lower() if has_image else settings.LLM_PROVIDER.lower()

    if has_image:
        kwargs["temperature"] = 0.2
        if vp in ("gemini", "openai"):
            kwargs["max_tokens"] = 1024
        elif vp == "ollama":
            kwargs["max_tokens"] = 512
        else:
            kwargs["max_completion_tokens"] = 1024
    else:
        if settings.LLM_PROVIDER == "groq":
            if "gpt-oss" in model.lower() or "reason" in model.lower():
                kwargs["max_completion_tokens"] = 2048 if full_mode else 1024
                kwargs["extra_body"] = {"reasoning_effort": "low"}
            else:
                kwargs["temperature"] = 0.2
                kwargs["max_completion_tokens"] = 2048 if full_mode else 1024
        elif settings.LLM_PROVIDER == "openai":
            kwargs["temperature"] = 0.2
            kwargs["max_tokens"] = 2048 if full_mode else 1024
        else:
            kwargs["temperature"] = 0.2
            kwargs["max_tokens"] = 512 if full_mode else 256
            kwargs["extra_body"] = {
                "options": {
                    "num_ctx": 4096 if full_mode else 2048,
                    "num_predict": 512 if full_mode else 256,
                },
                "keep_alive": "30m",
            }

    resp = client.chat.completions.create(**kwargs)
    msg = resp.choices[0].message
    content = (msg.content or "").strip()
    return content or "The model returned an empty response. Please try again."
"""
Local LLM via Ollama.
Setup: `ollama pull llama3` or `ollama pull mistral`
Zero data leaves your machine.
"""
import httpx
from app.config import settings

RAG_PROMPT_TEMPLATE = """You are a helpful assistant. Answer the question using ONLY the provided context.
If the context contains Bangla text, respond in Bangla. If English, respond in English.
If you cannot find the answer in the context, say so clearly.

Context:
{context}

Question: {question}

Answer:"""


async def generate_answer(context: str, question: str) -> str:
    """Send context + question to local Ollama LLM and return the answer."""
    prompt = RAG_PROMPT_TEMPLATE.format(context=context, question=question)

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": settings.OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.2,
                    "top_p": 0.9,
                },
            },
        )
        response.raise_for_status()
        return response.json()["response"].strip()


async def check_ollama_health() -> bool:
    """Check if Ollama is running."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            return r.status_code == 200
    except Exception:
        return False

"""The ONLY file that talks to the LLM (Gemini)."""
import config

SYSTEM_PROMPT = (
    "You answer questions using ONLY the numbered context passages provided. "
    "If the answer is not in the context, reply with exactly: "
    f"{config.NOT_FOUND_MESSAGE} "
    "Be concise. Cite the passages you used like [1] or [2]. Do not use outside knowledge."
)


def build_prompt(question: str, chunks: list[dict]) -> str:
    context = "\n\n".join(
        f"[{i}] ({c['file']}, p.{c['page']})\n{c['text']}" for i, c in enumerate(chunks, 1)
    )
    return f"Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"


def _gemini(prompt: str) -> str:
    from google import genai
    from google.genai import types

    client = genai.Client(
        api_key=config.GEMINI_API_KEY,
        http_options=types.HttpOptions(timeout=60_000),  # ms: fail instead of hanging forever
    )
    resp = client.models.generate_content(
        model=config.GEMINI_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            # Gemini 3.x: default thinking is "medium" (slow for simple Q&A) and
            # temperature is deprecated, so we only lower the thinking level.
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        ),
    )
    return resp.text or ""


def generate_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return config.NOT_FOUND_MESSAGE
    return _gemini(build_prompt(question, chunks)).strip()
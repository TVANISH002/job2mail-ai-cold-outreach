from __future__ import annotations

from langchain_groq import ChatGroq

from src.config import settings


def get_llm(temperature: float = 0.2) -> ChatGroq:
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is missing. Add it to your .env file.")

    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=temperature,
    )

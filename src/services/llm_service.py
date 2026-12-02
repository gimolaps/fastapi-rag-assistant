from openai import OpenAI
from fastapi import HTTPException

from src.config import (
    LLM_API_KEY,
    LLM_MODEL_NAME
)


def generate_answer(prompt: str) -> str:
    if not LLM_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="LLM API key is not configured"
        )

    try:
        client = OpenAI(
            api_key=LLM_API_KEY
        )

        response = client.responses.create(
            model=LLM_MODEL_NAME,
            input=prompt
        )

        return response.output_text

    except Exception as e:
        print(f"OPENAI ERROR: {type(e).__name__}: {e}")
        raise HTTPException(
            status_code=500,
            detail="LLM service error"
        ) from e

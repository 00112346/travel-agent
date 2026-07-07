"""
GPT-4o chat completion wrapper with structured response parsing.

Handles system prompts, user prompts, temperature control, and response parsing.
"""

from __future__ import annotations

import logging
from typing import Optional

from openai.types.chat import ChatCompletion

from app.config import settings
from app.llm.client import get_client

logger = logging.getLogger(__name__)


async def call_chat_completion(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.7,
    max_tokens: int = 2000,
    model: Optional[str] = None,
) -> ChatCompletion:
    """Call GPT-4o chat completion API.

    Args:
        system_prompt: System-level instruction prompt.
        user_prompt: The user's actual message/request.
        temperature: Sampling temperature (0 = deterministic, 1 = creative).
        max_tokens: Maximum tokens in the response.
        model: Override the default model from settings.

    Returns:
        Full ChatCompletion response object.
    """
    client = get_client()
    model_name = model or settings.openai_model

    logger.debug("Calling GPT-4o (model=%s, temp=%.1f, max_tokens=%d)", model_name, temperature, max_tokens)

    response = await client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
        response_format={"type": "json_object"},
    )

    return response

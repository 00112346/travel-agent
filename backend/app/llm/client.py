"""
Async OpenAI client wrapper with connection pooling and retry logic.
"""

from __future__ import annotations

import logging
from typing import Optional

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)

_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    """Get or create the singleton async OpenAI client."""
    global _client
    if _client is None:
        _client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url if settings.openai_base_url != "https://api.openai.com/v1" else None,
        )
    return _client


async def close_client() -> None:
    """Close the OpenAI client connection pool."""
    global _client
    if _client is not None:
        await _client.close()
        _client = None

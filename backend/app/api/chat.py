"""
Main chat endpoint — the heart of the Travel Agent.

Handles incoming user messages, runs the full pipeline (intent recognition →
context management → planning → recommendation), and returns structured responses.
"""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import APIRouter, Depends, Header

from app.context.manager import ContextManager
from app.intent.engine import recognize_intent, determine_planning_stage
from app.models import ChatRequest, ChatResponse, MessageRole, PlanningStage
from app.planner.engine import PlannerEngine

logger = logging.getLogger(__name__)

router = APIRouter()

# Session store: session_id → ContextManager
# In production, replace with Redis or database-backed store
_session_store: dict[str, ContextManager] = {}

# Planner instance (initialized with seed data elsewhere)
_planner: Optional[PlannerEngine] = None


def get_planner() -> PlannerEngine:
    global _planner
    if _planner is None:
        _planner = PlannerEngine()
    return _planner


def get_context(session_id: str) -> ContextManager:
    """Get or create a ContextManager for the given session."""
    if session_id not in _session_store:
        _session_store[session_id] = ContextManager(session_id=session_id)
    return _session_store[session_id]


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Process a user message through the full planning pipeline.

    Flow:
      1. Load or create ContextManager for the session
      2. Add user message to dialogue window
      3. Recognize intent (regex → LLM fallback)
      4. If clarification needed, ask user
      5. Otherwise, run planner → recommend → generate itinerary
      6. Update context with new state
      7. Add assistant response to window
      8. Return structured response
    """
    session_id = request.session_id or "anonymous"
    context = get_context(session_id)

    # Add user message to context
    context.add_message(MessageRole.USER, request.message)

    # Run the planning pipeline
    planner = get_planner()
    response = await planner.plan(
        user_message=request.message,
        context=context,
    )

    # Add assistant response to context
    context.add_message(MessageRole.ASSISTANT, response.message)

    logger.info(
        "Chat session=%s intent=%s stage=%s",
        session_id,
        response.intent.intent.value if response.intent else "none",
        response.stage.value if response.stage else "none",
    )

    return response

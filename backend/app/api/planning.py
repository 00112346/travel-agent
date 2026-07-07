"""
Planning session management endpoints.

Track the status and progress of active planning sessions.
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.context.manager import ContextManager
from app.models import PlanningStage

router = APIRouter()

# Session store (shared with chat.py for simplicity)
_session_store: dict[str, ContextManager] = {}


def get_context(session_id: str) -> ContextManager:
    if session_id not in _session_store:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    return _session_store[session_id]


@router.get("/{session_id}/status")
async def get_planning_status(session_id: str) -> dict:
    """Get the current planning stage and context for a session."""
    context = get_context(session_id)
    return {
        "session_id": session_id,
        "stage": context.get_stage().value,
        "entities": context.extracted_entities,
        "preferences": context.user_preferences,
        "message_count": len(context.message_window),
    }


@router.get("")
async def list_active_sessions() -> list[str]:
    """List all active session IDs."""
    return list(_session_store.keys())

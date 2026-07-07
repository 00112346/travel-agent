"""
ContextManager — multi-turn dialogue state management.

Maintains:
- planningStage: current phase of the planning pipeline
- extractedEntities: accumulated entities across turns
- userPreferences: learned preferences from conversation
- messageWindow: last 20 turns for conversation context

Designed for multi-step itinerary planning where information is gathered
incrementally across turns. Ensures cross-turn information is not lost.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.models import IntentResult, MessageRole, PlanningStage

logger = logging.getLogger(__name__)


class DialogueMessage:
    """A single message in the dialogue window."""

    def __init__(
        self,
        role: MessageRole,
        content: str,
        timestamp: Optional[datetime] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.role = role
        self.content = content
        self.timestamp = timestamp or datetime.now()
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "role": self.role.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata,
        }


class ContextManager:
    """Manages conversation state for a single planning session.

    Thread-safe for a single session. For concurrent sessions, create
    separate ContextManager instances (one per session_id).
    """

    MAX_WINDOW_SIZE = 20

    def __init__(self, session_id: Optional[str] = None):
        self.session_id = session_id or str(uuid.uuid4())
        self.planning_stage: PlanningStage = PlanningStage.INTENT_RECOGNIZED
        self.extracted_entities: Dict[str, Any] = {}
        self.user_preferences: Dict[str, Any] = {
            "interests": [],
            "travel_styles": [],
            "budget_range": None,
            "frequent_destinations": [],
            "avoid_categories": [],
        }
        self.message_window: List[DialogueMessage] = []
        self.intent_history: List[IntentResult] = []
        self.created_at = datetime.now()
        self.updated_at = self.created_at

    # ── Message Window ──

    def add_message(
        self,
        role: MessageRole,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Add a message to the dialogue window, maintaining max size."""
        msg = DialogueMessage(role=role, content=content, metadata=metadata or {})
        self.message_window.append(msg)

        # Enforce window size — keep most recent N messages
        if len(self.message_window) > self.MAX_WINDOW_SIZE:
            self.message_window = self.message_window[-self.MAX_WINDOW_SIZE:]
        self._touch()

    def get_conversation_history(self) -> List[Dict[str, Any]]:
        """Return the full message window as serializable dicts."""
        return [msg.to_dict() for msg in self.message_window]

    def get_recent_messages(self, n: int = 5) -> List[Dict[str, Any]]:
        """Return the last N messages for LLM context."""
        recent = self.message_window[-n:]
        return [msg.to_dict() for msg in recent]

    # ── Entity Accumulation ──

    def merge_entities(self, new_entities: Dict[str, Any]) -> None:
        """Merge new entities into accumulated state. Only fills in None values."""
        for key, value in new_entities.items():
            if value is not None and self.extracted_entities.get(key) is None:
                self.extracted_entities[key] = value
                logger.debug("Extracted entity: %s = %s", key, value)
        self._touch()

    def get_entity(self, key: str) -> Optional[Any]:
        """Get a specific accumulated entity value."""
        return self.extracted_entities.get(key)

    def has_complete_entities(self, required_keys: List[str]) -> bool:
        """Check if all required entity types have been extracted."""
        return all(self.extracted_entities.get(k) is not None for k in required_keys)

    def clear_entities(self) -> None:
        """Reset all extracted entities (for new planning sessions)."""
        self.extracted_entities.clear()
        self._touch()

    # ── Preference Learning ──

    def update_preference(self, key: str, value: Any) -> None:
        """Learn and store a user preference from conversation."""
        if key in self.user_preferences:
            existing = self.user_preferences[key]
            if isinstance(existing, list):
                if value not in existing:
                    existing.append(value)
            else:
                self.user_preferences[key] = value
        else:
            self.user_preferences[key] = value
        self._touch()

    def get_preference(self, key: str) -> Any:
        """Get a specific user preference."""
        return self.user_preferences.get(key)

    # ── Stage Management ──

    def set_stage(self, stage: PlanningStage) -> None:
        """Transition to a new planning stage."""
        old_stage = self.planning_stage
        self.planning_stage = stage
        logger.info(
            "Planning stage transition: %s → %s",
            old_stage.value,
            stage.value,
        )
        self._touch()

    def get_stage(self) -> PlanningStage:
        return self.planning_stage

    # ── Intent History ──

    def record_intent(self, intent_result: IntentResult) -> None:
        """Record an intent classification result for session analysis."""
        self.intent_history.append(intent_result)
        # Keep last 10 intent results for trend analysis
        if len(self.intent_history) > 10:
            self.intent_history = self.intent_history[-10:]

    # ── Serialization ──

    def to_dict(self) -> Dict[str, Any]:
        """Serialize full context state."""
        return {
            "session_id": self.session_id,
            "planning_stage": self.planning_stage.value,
            "extracted_entities": self.extracted_entities,
            "user_preferences": self.user_preferences,
            "message_window": self.get_conversation_history(),
            "intent_history": [
                {
                    "intent": ir.intent.value,
                    "confidence": ir.confidence,
                    "entities": ir.entities,
                    "clarification_questions": ir.clarification_questions,
                }
                for ir in self.intent_history
            ],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ContextManager":
        """Reconstruct ContextManager from serialized state."""
        ctx = cls(session_id=data.get("session_id"))
        ctx.planning_stage = PlanningStage(data.get("planning_stage", "intent_recognized"))
        ctx.extracted_entities = data.get("extracted_entities", {})
        ctx.user_preferences = data.get("user_preferences", ctx.user_preferences)
        ctx.intent_history = []
        ctx.created_at = datetime.fromisoformat(data["created_at"])
        ctx.updated_at = datetime.fromisoformat(data["updated_at"])

        for msg_data in data.get("message_window", []):
            ctx.message_window.append(
                DialogueMessage(
                    role=MessageRole(msg_data["role"]),
                    content=msg_data["content"],
                    timestamp=datetime.fromisoformat(msg_data["timestamp"]),
                    metadata=msg_data.get("metadata", {}),
                )
            )
        return ctx

    # ── Internal ──

    def _touch(self) -> None:
        """Update the modified timestamp."""
        self.updated_at = datetime.now()

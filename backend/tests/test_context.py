"""Tests for ContextManager — multi-turn dialogue state management."""

from __future__ import annotations

import pytest

from app.context.manager import ContextManager, DialogueMessage
from app.models import IntentResult, IntentType, MessageRole, PlanningStage


class TestContextManagerBasics:
    """Basic ContextManager lifecycle tests."""

    def test_create_default_session(self):
        ctx = ContextManager()
        assert ctx.session_id is not None
        assert ctx.planning_stage == PlanningStage.INTENT_RECOGNIZED
        assert ctx.extracted_entities == {}
        assert len(ctx.message_window) == 0

    def test_create_named_session(self):
        ctx = ContextManager(session_id="test_session_1")
        assert ctx.session_id == "test_session_1"

    def test_initial_preferences(self):
        ctx = ContextManager()
        prefs = ctx.user_preferences
        assert "interests" in prefs
        assert "travel_styles" in prefs
        assert prefs["interests"] == []


class TestMessageWindow:
    """Test dialogue message window management."""

    def test_add_user_message(self):
        ctx = ContextManager()
        ctx.add_message(MessageRole.USER, "Hello")
        assert len(ctx.message_window) == 1
        assert ctx.message_window[0].content == "Hello"

    def test_add_assistant_message(self):
        ctx = ContextManager()
        ctx.add_message(MessageRole.USER, "Hi")
        ctx.add_message(MessageRole.ASSISTANT, "Hello!")
        assert len(ctx.message_window) == 2

    def test_window_size_limit(self):
        ctx = ContextManager()
        for i in range(25):
            ctx.add_message(MessageRole.USER, f"Message {i}")
        assert len(ctx.message_window) == 20  # Max window size

    def test_get_conversation_history(self):
        ctx = ContextManager()
        ctx.add_message(MessageRole.USER, "Test message")
        history = ctx.get_conversation_history()
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Test message"

    def test_get_recent_messages(self):
        ctx = ContextManager()
        for i in range(10):
            ctx.add_message(MessageRole.USER, f"Msg {i}")
        recent = ctx.get_recent_messages(n=5)
        assert len(recent) == 5


class TestEntityAccumulation:
    """Test entity extraction and accumulation across turns."""

    def test_merge_single_entity(self):
        ctx = ContextManager()
        ctx.merge_entities({"location": "北京"})
        assert ctx.get_entity("location") == "北京"

    def test_merge_multiple_entities(self):
        ctx = ContextManager()
        ctx.merge_entities({"location": "北京", "people": 2})
        ctx.merge_entities({"budget": 5000})
        assert ctx.extracted_entities["location"] == "北京"
        assert ctx.extracted_entities["people"] == 2
        assert ctx.extracted_entities["budget"] == 5000

    def test_no_overwrite_existing_entities(self):
        ctx = ContextManager()
        ctx.merge_entities({"location": "北京"})
        ctx.merge_entities({"location": "上海"})  # Should not overwrite
        assert ctx.get_entity("location") == "北京"

    def test_has_complete_entities(self):
        ctx = ContextManager()
        ctx.merge_entities({"location": "北京", "date": "2024-07-10"})
        assert ctx.has_complete_entities(["location", "date"]) is True
        assert ctx.has_complete_entities(["location", "budget"]) is False

    def test_clear_entities(self):
        ctx = ContextManager()
        ctx.merge_entities({"location": "北京", "people": 2})
        ctx.clear_entities()
        assert ctx.extracted_entities == {}


class TestPreferenceLearning:
    """Test user preference learning from conversation."""

    def test_add_interest(self):
        ctx = ContextManager()
        ctx.update_preference("interests", "文化")
        assert "文化" in ctx.user_preferences["interests"]

    def test_add_duplicate_interest(self):
        ctx = ContextManager()
        ctx.update_preference("interests", "文化")
        ctx.update_preference("interests", "文化")
        assert ctx.user_preferences["interests"].count("文化") == 1

    def test_add_travel_style(self):
        ctx = ContextManager()
        ctx.update_preference("travel_styles", "luxury")
        assert "luxury" in ctx.user_preferences["travel_styles"]

    def test_get_preference(self):
        ctx = ContextManager()
        ctx.update_preference("interests", "美食")
        assert ctx.get_preference("interests") == ["美食"]


class TestStageManagement:
    """Test planning stage transitions."""

    def test_stage_transition(self):
        ctx = ContextManager()
        ctx.set_stage(PlanningStage.NEED_CLARIFICATION)
        assert ctx.get_stage() == PlanningStage.NEED_CLARIFICATION

    def test_stage_sequence(self):
        ctx = ContextManager()
        stages = [
            PlanningStage.INTENT_RECOGNIZED,
            PlanningStage.NEED_CLARIFICATION,
            PlanningStage.RECOMMENDING,
            PlanningStage.PLAN_GENERATING,
            PlanningStage.PLAN_DELIVERED,
        ]
        for stage in stages:
            ctx.set_stage(stage)
        assert ctx.get_stage() == PlanningStage.PLAN_DELIVERED


class TestSerialization:
    """Test context serialization and deserialization."""

    def test_to_dict(self):
        ctx = ContextManager(session_id="test_123")
        ctx.add_message(MessageRole.USER, "Test")
        ctx.merge_entities({"location": "北京"})
        data = ctx.to_dict()
        assert data["session_id"] == "test_123"
        assert data["planning_stage"] == "intent_recognized"
        assert data["extracted_entities"]["location"] == "北京"

    def test_from_dict(self):
        ctx = ContextManager(session_id="test_456")
        ctx.add_message(MessageRole.USER, "Hello")
        ctx.merge_entities({"location": "上海"})
        ctx.set_stage(PlanningStage.NEED_CLARIFICATION)

        data = ctx.to_dict()
        restored = ContextManager.from_dict(data)

        assert restored.session_id == "test_456"
        assert restored.planning_stage == PlanningStage.NEED_CLARIFICATION
        assert restored.get_entity("location") == "上海"
        assert len(restored.message_window) == 1


class TestIntentHistory:
    """Test intent classification history tracking."""

    def test_record_intent(self):
        ctx = ContextManager()
        intent = IntentResult(
            intent=IntentType.PLAN_TRIP,
            confidence=0.9,
            entities={"location": "北京"},
        )
        ctx.record_intent(intent)
        assert len(ctx.intent_history) == 1
        assert ctx.intent_history[0].intent == IntentType.PLAN_TRIP

    def test_intent_history_limit(self):
        ctx = ContextManager()
        for i in range(15):
            ctx.record_intent(IntentResult(
                intent=IntentType.PLAN_TRIP,
                confidence=0.8,
                entities={},
            ))
        assert len(ctx.intent_history) == 10  # Max 10 kept

"""Pydantic models for request/response schemas."""

from __future__ import annotations

from datetime import date, datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, Field


# ── Enums ──

class IntentType(str, Enum):
    PLAN_TRIP = "plan_trip"
    RECOMMEND_ATTRACTION = "recommend_attraction"
    CHECK_WEATHER = "check_weather"
    BOOK_HOTEL = "book_hotel"
    TRANSPORT_INFO = "transport_info"
    FOOD_RECOMMEND = "food_recommend"
    BUDGET_CALC = "budget_calc"
    MODIFY_PLAN = "modify_plan"


class PlanningStage(str, Enum):
    INTENT_RECOGNIZED = "intent_recognized"
    NEED_CLARIFICATION = "need_clarification"
    RECOMMENDING = "recommending"
    PLAN_GENERATING = "plan_generating"
    PLAN_DELIVERED = "plan_delivered"
    PLAN_MODIFYING = "plan_modifying"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


# ── Request Models ──

class ChatRequest(BaseModel):
    """Single chat message request."""
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = None
    user_id: Optional[str] = None


class RegisterRequest(BaseModel):
    """User registration with interest questionnaire."""
    name: str = Field(..., min_length=1, max_length=100)
    email: str
    interests: List[str] = Field(default_factory=list, min_length=1, max_length=20)
    travel_styles: List[str] = Field(default_factory=list, min_length=1, max_length=5)
    budget_range: Optional[BudgetRange] = None


class ModifyRequest(BaseModel):
    """Modify an existing itinerary."""
    plan_id: str
    changes: List[str] = Field(..., min_length=1)


# ── Response Models ──

class Entity(BaseModel):
    location: Optional[str] = None
    date: Optional[str] = None
    budget: Optional[float] = None
    people: Optional[int] = None
    style: Optional[str] = None
    activity: Optional[str] = None


class IntentResult(BaseModel):
    intent: IntentType
    confidence: float = Field(..., ge=0.0, le=1.0)
    entities: Entity
    clarification_questions: Optional[List[str]] = None


class Attraction(BaseModel):
    id: str
    name: str
    category: str
    location: str
    price_range: float
    rating: float
    duration_hours: float
    tags: List[str] = Field(default_factory=list)


class ItineraryDay(BaseModel):
    day: int
    date: Optional[str] = None
    activities: List[Attraction] = Field(default_factory=list)
    transport_notes: Optional[str] = None
    estimated_cost: Optional[float] = None


class ItineraryPlan(BaseModel):
    plan_id: str
    destination: str
    duration_days: int
    days: List[ItineraryDay]
    total_estimated_cost: Optional[float] = None
    tips: List[str] = Field(default_factory=list)


class ChatResponse(BaseModel):
    session_id: str
    intent: Optional[IntentResult] = None
    stage: Optional[PlanningStage] = None
    message: str
    plan: Optional[ItineraryPlan] = None
    recommendations: Optional[List[Attraction]] = None


class UserProfile(BaseModel):
    user_id: str
    name: str
    email: str
    interests: List[str]
    travel_styles: List[str]
    budget_range: Optional[BudgetRange] = None
    created_at: datetime = Field(default_factory=datetime.now)


# ── Supporting Models ──

class BudgetRange(BaseModel):
    min_budget: float
    max_budget: float
    currency: str = "CNY"

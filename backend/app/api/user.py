"""
User management endpoints.

Handle registration (interest questionnaire), profile retrieval, and
preference updates.
"""

from __future__ import annotations

import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.graph.repositories import AttractionRepository, BehaviorRepository, UserRepository
from app.models import BudgetRange, RegisterRequest, UserProfile

logger = logging.getLogger(__name__)

router = APIRouter()

# In-memory user store (production: replace with DB-backed store)
_user_store: dict[str, dict] = {}


@router.post("/register")
async def register_user(request: RegisterRequest) -> dict:
    """Register a new user with interest questionnaire responses.

    Stores user profile, interest tags, travel styles, and budget range.
    Also seeds the Neo4j graph with user-preference relationships.
    """
    user_id = str(uuid.uuid4())[:8]

    user_profile = UserProfile(
        user_id=user_id,
        name=request.name,
        email=request.email,
        interests=request.interests,
        travel_styles=request.travel_styles,
        budget_range=request.budget_range,
    )

    # Store in memory
    _user_store[user_id] = {
        "profile": user_profile.model_dump(),
        "created_at": datetime.now().isoformat(),
    }

    # Seed Neo4j graph
    UserRepository.create_or_update_user(
        user_id=user_id,
        name=request.name,
        email=request.email,
    )

    for interest in request.interests:
        UserRepository.add_interest(user_id, tag=interest, weight=1.0)

    for style in request.travel_styles:
        UserRepository.add_travel_style(user_id, style=style, weight=1.0)

    logger.info("User registered: %s (%s) with %d interests, %d styles",
                user_id, request.name, len(request.interests), len(request.travel_styles))

    return {
        "user_id": user_id,
        "name": request.name,
        "interests": request.interests,
        "travel_styles": request.travel_styles,
        "message": "注册成功！现在可以开始规划您的旅行了。",
    }


@router.get("/{user_id}/profile")
async def get_user_profile(user_id: str) -> dict:
    """Get user profile with interests and travel style preferences."""
    if user_id not in _user_store:
        # Try to load from Neo4j
        db_user = UserRepository.get_user(user_id)
        if db_user is None:
            raise HTTPException(status_code=404, detail=f"User {user_id} not found")

        interests = UserRepository.get_user_interests(user_id)
        styles = UserRepository.get_user_styles(user_id)

        return {
            "user_id": user_id,
            "interests": interests,
            "travel_styles": styles,
        }

    profile = _user_store[user_id]["profile"]
    return profile


@router.post("/{user_id}/rate")
async def rate_attraction(
    user_id: str,
    attraction_id: str,
    score: int = 1,
) -> dict:
    """Record a user's rating for an attraction (for collaborative filtering)."""
    if score < 1 or score > 5:
        raise HTTPException(status_code=400, detail="Score must be between 1 and 5")

    BehaviorRepository.rate_attraction(
        user_id=user_id,
        attraction_id=attraction_id,
        score=score,
    )

    return {"status": "ok", "message": f"已为景点 '{attraction_id}' 打分 {score}/5"}

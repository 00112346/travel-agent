"""
Repository layer for Neo4j graph operations.

Provides high-level CRUD operations for users, attractions, interests,
and behavioral data. Decouples the business logic from raw Cypher queries.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.graph.driver import execute_read, execute_write
from app.graph.queries import CypherQueries

logger = logging.getLogger(__name__)


class UserRepository:
    """User and preference management via Neo4j."""

    @staticmethod
    def create_or_update_user(
        user_id: str,
        name: str,
        email: str,
    ) -> dict:
        """Create or update a user node in the graph."""
        results = execute_write(
            CypherQueries.CREATE_USER,
            {"user_id": user_id, "name": name, "email": email},
        )
        return results[0] if results else {}

    @staticmethod
    def get_user(user_id: str) -> Optional[dict]:
        """Retrieve a user's full profile with preferences."""
        results = execute_read(
            CypherQueries.GET_USER_WITH_PREFERENCES,
            {"user_id": user_id},
        )
        return results[0] if results else None

    @staticmethod
    def add_interest(
        user_id: str,
        tag: str,
        weight: float = 1.0,
    ) -> dict:
        """Link a user to an interest node with a weight."""
        results = execute_write(
            CypherQueries.ADD_INTEREST,
            {"user_id": user_id, "tag": tag, "weight": weight},
        )
        return results[0] if results else {}

    @staticmethod
    def add_travel_style(
        user_id: str,
        style: str,
        weight: float = 1.0,
    ) -> dict:
        """Link a user to a travel style node with a weight."""
        results = execute_write(
            CypherQueries.ADD_TRAVEL_STYLE,
            {"user_id": user_id, "style": style, "weight": weight},
        )
        return results[0] if results else {}

    @staticmethod
    def get_user_interests(user_id: str) -> List[str]:
        """Get all interest tags for a user."""
        results = execute_read(
            """
            MATCH (u:User {id: $user_id})-[:HAS_INTEREST]->(i:Interest)
            RETURN i.tag AS tag ORDER BY i.weight DESC
            """,
            {"user_id": user_id},
        )
        return [r["tag"] for r in results]

    @staticmethod
    def get_user_styles(user_id: str) -> List[str]:
        """Get all travel style preferences for a user."""
        results = execute_read(
            """
            MATCH (u:User {id: $user_id})-[:HAS_STYLE]->(s:TravelStyle)
            RETURN s.name AS style ORDER BY s.weight DESC
            """,
            {"user_id": user_id},
        )
        return [r["style"] for r in results]


class AttractionRepository:
    """Attraction catalog management."""

    @staticmethod
    def create_attraction(
        attraction_id: str,
        name: str,
        category: str,
        location: str,
        price: float,
        rating: float,
        duration: float,
        tags: List[str],
        lat: Optional[float] = None,
        lon: Optional[float] = None,
    ) -> dict:
        """Create or upsert an attraction node."""
        results = execute_write(
            CypherQueries.CREATE_ATTRACTION,
            {
                "attraction_id": attraction_id,
                "name": name,
                "category": category,
                "location": location,
                "price": price,
                "rating": rating,
                "duration": duration,
                "tags": tags,
                "lat": lat,
                "lon": lon,
            },
        )
        return results[0] if results else {}

    @staticmethod
    def get_by_location(location: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Find attractions matching a destination/location name."""
        results = execute_read(
            CypherQueries.GET_DESTINATION_ATTRACTIONS,
            {"location": location, "limit": limit},
        )
        return results

    @staticmethod
    def get_all(limit: int = 200) -> List[Dict[str, Any]]:
        """Get all attractions (for seeding the recommendation engine)."""
        results = execute_read(
            """
            MATCH (a:Attraction)
            RETURN a.id AS id, a.name AS name, a.category AS category,
                   a.location AS location, a.price_range AS price_range,
                   a.rating AS rating, a.duration_hours AS duration_hours,
                   a.tags AS tags
            ORDER BY a.rating DESC
            LIMIT $limit
            """,
            {"limit": limit},
        )
        return results


class BehaviorRepository:
    """User behavior and rating storage."""

    @staticmethod
    def rate_attraction(
        user_id: str,
        attraction_id: str,
        score: int,
    ) -> dict:
        """Record a user's rating for an attraction."""
        results = execute_write(
            CypherQueries.LINK_USER_TO_ATTRACTION,
            {"user_id": user_id, "attraction_id": attraction_id, "score": score},
        )
        return results[0] if results else {}

    @staticmethod
    def get_user_ratings(user_id: str) -> List[Dict[str, Any]]:
        """Get all ratings by a user (for building behavior vectors)."""
        results = execute_read(
            CypherQueries.GET_USER_RATINGS_VECTOR,
            {"user_id": user_id},
        )
        return results

    @staticmethod
    def find_similar_users(
        user_id: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Find users who have rated similar attractions."""
        results = execute_read(
            CypherQueries.FIND_SIMILAR_USERS,
            {"user_id": user_id, "limit": limit},
        )
        return results

    @staticmethod
    def get_similar_attractions(
        attraction_id: str,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Find attractions similarly rated by the same users."""
        results = execute_read(
            CypherQueries.GET_SIMILAR_ATTRACTIONS,
            {"attraction_id": attraction_id, "limit": limit},
        )
        return results

"""
Hybrid recommender engine — fuses content-based and collaborative filtering signals.

Pipeline:
  1. Content-based scoring (primary, works for cold-start users)
  2. Collaborative filtering scoring (secondary, enriches with peer preferences)
  3. Fusion: weighted combination of both signals
  4. Constraint application: date availability + budget filtering
  5. Top-K return
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from app.models import Attraction
from app.recommender.collaborative import CollaborativeRecommender
from app.recommender.constraints import ConstraintFilter
from app.recommender.content import ContentRecommender

logger = logging.getLogger(__name__)

# Fusion weights: content-based vs collaborative
DEFAULT_FUSION_WEIGHTS = {
    "content": 0.7,
    "collaborative": 0.3,
}


class HybridRecommender:
    """Hybrid recommendation engine combining content-based and collaborative filtering.

    For cold-start users (no behavioral data), content-based path dominates.
    As user behavior accumulates, collaborative signal increases in weight.
    """

    def __init__(
        self,
        content_weights: Optional[Dict[str, float]] = None,
        fusion_weights: Optional[Dict[str, float]] = None,
        top_k_similar_users: int = 10,
        min_score: float = 0.15,
    ):
        self.content_recommender = ContentRecommender(weights=content_weights)
        self.collaborative_recommender = CollaborativeRecommender(
            top_k_similar_users=top_k_similar_users,
        )
        self.constraint_filter = ConstraintFilter(min_score=min_score)
        self.fusion_weights = fusion_weights or DEFAULT_FUSION_WEIGHTS

    def recommend(
        self,
        attractions: List[Attraction],
        interests: List[str],
        travel_style: Optional[str] = None,
        budget_min: Optional[float] = None,
        budget_max: Optional[float] = None,
        user_behavior_vector: Optional[np.ndarray] = None,
        all_behavior_vectors: Optional[np.ndarray] = None,
        user_ids: Optional[List[str]] = None,
        attraction_map: Optional[Dict[str, Attraction]] = None,
        travel_date: Optional[str] = None,
        top_k: int = 10,
    ) -> List[Attraction]:
        """Generate hybrid recommendations.

        Args:
            attractions: Candidate attraction pool.
            interests: User interest tags.
            travel_style: User's preferred travel style.
            budget_min: Minimum budget per attraction.
            budget_max: Maximum budget per attraction.
            user_behavior_vector: Current user's behavior/rating vector.
            all_behavior_vectors: Matrix of all users' behavior vectors.
            user_ids: User ID list corresponding to all_behavior_vectors.
            attraction_map: Reverse mapping from vector index to Attraction.
            travel_date: ISO date string for seasonal filtering.
            top_k: Number of final recommendations.

        Returns:
            Ranked list of Attraction objects.
        """
        # ── Path 1: Content-based scoring ──
        content_scores = self.content_recommender.recommend(
            attractions=attractions,
            interests=interests,
            travel_style=travel_style,
            budget_min=budget_min,
            budget_max=budget_max,
            top_k=len(attractions),
        )

        # ── Path 2: Collaborative filtering (if behavioral data available) ──
        collab_scores: List[Tuple[Attraction, float]] = []
        has_collab_data = (
            user_behavior_vector is not None
            and all_behavior_vectors is not None
            and user_ids is not None
            and attraction_map is not None
        )

        if has_collab_data:
            collab_scores = self.collaborative_recommender.recommend_from_ratings(
                user_vector=user_behavior_vector,
                all_vectors=all_behavior_vectors,
                user_ids=user_ids,
                attraction_map=attraction_map,
                top_k=len(attractions),
            )

        # ── Fusion ──
        fused = self._fuse_scores(
            content_scores=content_scores,
            collab_scores=collab_scores,
            use_collaborative=has_collab_data and len(collab_scores) > 0,
        )

        # ── Apply constraints ──
        constrained = self.constraint_filter.apply_constraints(
            scored_attractions=fused,
            budget_max=budget_max,
            travel_date=travel_date,
        )

        # ── Return top-K attractions ──
        return [attr for attr, _ in constrained[:top_k]]

    def _fuse_scores(
        self,
        content_scores: List[Tuple[Attraction, float]],
        collab_scores: List[Tuple[Attraction, float]],
        use_collaborative: bool,
    ) -> List[Tuple[Attraction, float]]:
        """Fuse content-based and collaborative scores into a unified ranking."""
        if not use_collaborative:
            # Cold-start: rely entirely on content-based scores
            return content_scores

        # Build score dictionaries by attraction ID
        content_dict: Dict[str, float] = {}
        for attr, score in content_scores:
            content_dict[attr.id] = score

        collab_dict: Dict[str, float] = {}
        for attr, score in collab_scores:
            collab_dict[attr.id] = score

        # Get all unique attraction IDs
        all_ids = set(content_dict.keys()) | set(collab_dict.keys())

        # Normalize weights based on data availability
        w_content = self.fusion_weights["content"]
        w_collab = self.fusion_weights["collaborative"]

        fused: List[Tuple[Attraction, float]] = []
        for attr_id in all_ids:
            c_score = content_dict.get(attr_id, 0.0)
            col_score = collab_dict.get(attr_id, 0.0)

            if attr_id in content_dict and attr_id in collab_dict:
                # Both signals available — weighted fusion
                combined = c_score * w_content + col_score * w_collab
            elif attr_id in content_dict:
                combined = c_score
            else:
                combined = col_score

            # Find the Attraction object
            attr = next((a for a, _ in content_scores if a.id == attr_id), None)
            if attr is None:
                attr = next((a for a, _ in collab_scores if a.id == attr_id), None)

            if attr is not None:
                fused.append((attr, round(combined, 4)))

        fused.sort(key=lambda x: x[1], reverse=True)
        return fused

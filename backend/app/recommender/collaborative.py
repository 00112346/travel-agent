"""
Collaborative filtering recommendation engine.

Uses cosine similarity on user behavior vectors to find Top-K similar users,
then aggregates their rated attractions weighted by similarity score.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Attraction

logger = logging.getLogger(__name__)


class CollaborativeRecommender:
    """Collaborative filtering via user-user cosine similarity.

    Each user is represented as a vector of attraction ratings.
    Similarity is computed using cosine similarity.
    Top-K similar users' ratings are aggregated to produce recommendations.
    """

    def __init__(self, top_k_similar_users: int = 10, min_similarity: float = 0.1):
        self.top_k_similar_users = top_k_similar_users
        self.min_similarity = min_similarity

    def recommend_from_ratings(
        self,
        user_vector: np.ndarray,
        all_vectors: np.ndarray,
        user_ids: List[str],
        attraction_map: Dict[str, Attraction],
        top_k: int = 10,
    ) -> List[Tuple[Attraction, float]]:
        """Find similar users and aggregate their attraction ratings.

        Args:
            user_vector: The target user's rating vector.
            all_vectors: Matrix of all users' rating vectors.
            user_ids: Corresponding user ID for each row in all_vectors.
            attraction_map: Reverse mapping from attraction ID to Attraction object.
            top_k: Number of recommendations to return.

        Returns:
            List of (attraction, predicted_score) tuples.
        """
        # Compute cosine similarity between target user and all users
        similarities = cosine_similarity(user_vector.reshape(1, -1), all_vectors)[0]

        # Mask out self and low-similarity users
        target_idx = np.where(np.array(user_ids) == "current_user")[0]
        if len(target_idx) > 0:
            similarities[target_idx[0]] = 0

        # Threshold
        mask = similarities >= self.min_similarity
        similarities = similarities * mask.astype(float)

        # Get top-K similar users
        top_indices = np.argsort(similarities)[::-1][: self.top_k_similar_users]
        top_indices = top_indices[similarities[top_indices] > 0]  # Remove zero-similarity

        if len(top_indices) == 0:
            logger.info("No similar users found for collaborative filtering")
            return []

        # Aggregate ratings weighted by similarity
        weighted_scores: Dict[str, float] = {}
        weight_sums: Dict[str, float] = {}

        for idx in top_indices:
            sim = similarities[idx]
            other_id = user_ids[idx]
            other_vec = all_vectors[idx]

            # Find attractions this similar user has rated (non-zero entries)
            rated_indices = np.where(other_vec > 0)[0]
            for vec_idx in rated_indices:
                attr_id = f"attr_{vec_idx}"
                if attr_id not in attraction_map:
                    continue
                rating = other_vec[vec_idx]
                weighted_scores[attr_id] = weighted_scores.get(attr_id, 0.0) + sim * rating
                weight_sums[attr_id] = weight_sums.get(attr_id, 0.0) + sim

        # Compute weighted average scores
        scored: List[Tuple[str, float]] = []
        for attr_id in weighted_scores:
            if weight_sums[attr_id] > 0:
                avg_score = weighted_scores[attr_id] / weight_sums[attr_id]
                scored.append((attr_id, avg_score))

        # Sort by score and map to Attraction objects
        scored.sort(key=lambda x: x[1], reverse=True)
        results = []
        for attr_id, score in scored[:top_k]:
            if attr_id in attraction_map:
                results.append((attraction_map[attr_id], round(float(score), 4)))

        return results

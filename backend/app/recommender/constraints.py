"""
Recommendation constraints engine.

Applies date availability and budget filters on top of scored recommendations.
Ensures the final output respects real-world constraints.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import List, Optional, Tuple

from app.models import Attraction

logger = logging.getLogger(__name__)


class ConstraintFilter:
    """Apply business constraints to scored recommendations.

    Filters and re-ranks attractions based on:
    - Date availability (seasonal/opening status)
    - Budget ceiling (hard filter for price > max_budget)
    - Minimum score threshold
    """

    def __init__(self, min_score: float = 0.15):
        self.min_score = min_score

    def apply_constraints(
        self,
        scored_attractions: List[Tuple[Attraction, float]],
        budget_max: Optional[float] = None,
        travel_date: Optional[str] = None,
    ) -> List[Tuple[Attraction, float]]:
        """Filter and re-rank attractions by constraints.

        Args:
            scored_attractions: Pre-scored (attraction, score) pairs.
            budget_max: Maximum acceptable price per attraction.
            travel_date: ISO date string for seasonal filtering.

        Returns:
            Filtered and re-ranked list.
        """
        results = []
        removed_count = 0

        for attr, score in scored_attractions:
            # Hard budget filter
            if budget_max is not None and attr.price_range > budget_max:
                removed_count += 1
                continue

            # Seasonal availability check
            if travel_date and not self._is_available_seasonally(attr, travel_date):
                score *= 0.3  # Downgrade seasonal attractions

            # Minimum score threshold
            if score < self.min_score:
                continue

            results.append((attr, round(score, 4)))

        if removed_count > 0:
            logger.info("Removed %d attractions due to constraints", removed_count)

        # Re-sort after constraint adjustments
        results.sort(key=lambda x: x[1], reverse=True)
        return results

    def _is_available_seasonally(
        self,
        attraction: Attraction,
        travel_date: str,
    ) -> bool:
        """Check if attraction is available during the travel period.

        Some attractions are seasonal (e.g., ski resorts in winter, beaches in summer).
        For MVP, uses basic tag-based heuristics.
        """
        date_str = travel_date.replace("年", "-").replace("月", "-").replace("日", "").strip()
        try:
            dt = datetime.fromisoformat(date_str)
            month = dt.month
        except (ValueError, AttributeError):
            return True  # Can't parse date, assume available

        seasonal_tags = {
            "ski": {12, 1, 2, 3, 11},
            "snow": {12, 1, 2, 3},
            "beach": {5, 6, 7, 8, 9},
            "swimming": {6, 7, 8},
            "flower": {3, 4, 5},
            "autumn_foliage": {10, 11},
        }

        all_tags = set(t.lower() for t in attraction.tags) | {attraction.category.lower()}

        for season, months in seasonal_tags.items():
            if season in all_tags:
                if month not in months:
                    return False

        return True

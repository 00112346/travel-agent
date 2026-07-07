"""
Content-based recommendation engine.

Scores attractions based on user interest tags, travel style, and budget range
using weighted matching. This is the primary recommendation path for cold-start
users who haven't provided behavioral data yet.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from app.models import Attraction

logger = logging.getLogger(__name__)

# ── Default weight configuration ──

DEFAULT_WEIGHTS = {
    "interest_tag": 0.45,
    "travel_style": 0.30,
    "budget_match": 0.25,
}


class ContentRecommender:
    """Content-based scoring for attraction recommendations.

    Computes a weighted match score between user preferences and attraction profiles.
    Score breakdown:
      - interest_tag (45%): Does the attraction's category/tags match user interests?
      - travel_style (30%): Does the attraction fit the user's travel style?
      - budget_match (25%): Is the attraction within the user's budget?
    """

    def __init__(self, weights: Optional[dict[str, float]] = None):
        self.weights = weights or DEFAULT_WEIGHTS

    def score_attraction(
        self,
        attraction: Attraction,
        interests: List[str],
        travel_style: Optional[str],
        budget_min: Optional[float],
        budget_max: Optional[float],
    ) -> float:
        """Compute a composite content-based score for a single attraction.

        Returns a score in [0.0, 1.0]. Higher = better match.
        """
        interest_score = self._score_interest_tags(attraction.tags, attraction.category, interests)
        style_score = self._score_travel_style(attraction.tags, attraction.category, travel_style)
        budget_score = self._score_budget_match(attraction.price_range, budget_min, budget_max)

        score = (
            interest_score * self.weights["interest_tag"]
            + style_score * self.weights["travel_style"]
            + budget_score * self.weights["budget_match"]
        )
        return round(max(0.0, min(1.0, score)), 4)

    def recommend(
        self,
        attractions: List[Attraction],
        interests: List[str],
        travel_style: Optional[str] = None,
        budget_min: Optional[float] = None,
        budget_max: Optional[float] = None,
        top_k: int = 10,
    ) -> List[Tuple[Attraction, float]]:
        """Score and rank all attractions by content match.

        Returns list of (attraction, score) tuples, sorted descending.
        """
        scored = []
        for attr in attractions:
            score = self.score_attraction(attr, interests, travel_style, budget_min, budget_max)
            scored.append((attr, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def _score_interest_tags(
        self,
        attraction_tags: List[str],
        category: str,
        interests: List[str],
    ) -> float:
        """Score based on overlap between attraction tags and user interests."""
        if not interests:
            return 0.5  # Neutral score when no interests specified

        attraction_set = set(t.lower() for t in attraction_tags) | {category.lower()}
        interest_set = set(i.lower() for i in interests)

        intersection = attraction_set & interest_set
        if not intersection:
            return 0.0

        # Jaccard-style similarity with boost for strong matches
        jaccard = len(intersection) / max(len(attraction_set | interest_set), 1)
        # Boost if category directly matches an interest
        category_boost = 0.2 if category.lower() in interest_set else 0.0
        return min(1.0, jaccard + category_boost)

    def _score_travel_style(
        self,
        attraction_tags: List[str],
        category: str,
        travel_style: Optional[str],
    ) -> float:
        """Score based on travel style compatibility."""
        if not travel_style:
            return 0.5

        # Style-to-tag mapping: which attraction characteristics match each style
        style_keywords: Dict[str, List[str]] = {
            "backpacker": ["免费", "青年", "背包", "公共交通", "平价"],
            "budget": ["平价", "免费", "经济", "折扣", "便宜"],
            "luxury": ["五星", "豪华", "高端", "私人", "VIP", "精品"],
            "leisure": ["休闲", "公园", "散步", "咖啡馆", "慢节奏"],
            "adventure": ["徒步", "登山", "探险", "户外", "极限", "漂流"],
            "cultural": ["博物馆", "历史", "古迹", "文化", "遗产", "展览"],
            "family": ["亲子", "儿童", "乐园", "安全", "互动"],
            "romantic": ["浪漫", "夜景", "日落", "餐厅", "海滩", "SPA"],
            "photography": ["风景", "观景台", "日落", "花海", "地标"],
            "foodie": ["美食", "夜市", "小吃", "餐厅", "特色菜"],
            "shopping": ["商场", "逛街", "特产", "市场", "购物"],
            "roadtrip": ["自驾", "公路", "沿途", "风景道"],
            "hiking": ["徒步", "登山", "步道", "山峰", "森林"],
            "beach": ["海滩", "海岛", "海水", "潜水", "冲浪"],
        }

        keywords = style_keywords.get(travel_style, [])
        if not keywords:
            return 0.5

        all_tags = set(t.lower() for t in attraction_tags) | {category.lower()}
        matched = sum(1 for kw in keywords if any(kw.lower() in tag for tag in all_tags))
        return matched / len(keywords) if keywords else 0.5

    def _score_budget_match(
        self,
        price: float,
        budget_min: Optional[float],
        budget_max: Optional[float],
    ) -> float:
        """Score based on whether attraction price fits user budget."""
        if budget_min is None and budget_max is None:
            return 0.5  # No budget constraint

        if budget_max is not None and price > budget_max:
            # Over budget — penalize but don't zero out (still informative)
            penalty = max(0.0, 1.0 - (price - budget_max) / budget_max)
            return penalty * 0.3

        if budget_min is not None and price < budget_min * 0.1:
            # Suspiciously cheap — might be low quality
            return 0.4

        return 1.0  # Within budget

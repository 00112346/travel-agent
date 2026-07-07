"""Tests for the hybrid recommender system."""

from __future__ import annotations

import pytest
import numpy as np

from app.models import Attraction
from app.recommender.content import ContentRecommender
from app.recommender.constraints import ConstraintFilter
from app.recommender.engine import HybridRecommender


# ── Fixtures ──

@pytest.fixture
def sample_attractions() -> list[Attraction]:
    return [
        Attraction(id="a1", name="故宫", category="museum", location="北京",
                   price_range=60, rating=4.9, duration_hours=4.0,
                   tags=["文化", "历史", "博物馆", "地标"]),
        Attraction(id="a2", name="长城", category="landmark", location="北京",
                   price_range=40, rating=4.8, duration_hours=6.0,
                   tags=["徒步", "历史", "登山"]),
        Attraction(id="a3", name="王府井", category="street", location="北京",
                   price_range=0, rating=4.0, duration_hours=2.0,
                   tags=["美食", "逛街", "小吃", "夜市"]),
        Attraction(id="a4", name="颐和园", category="park", location="北京",
                   price_range=30, rating=4.6, duration_hours=3.0,
                   tags=["休闲", "公园", "散步"]),
        Attraction(id="a5", name="鸟巢", category="landmark", location="北京",
                   price_range=100, rating=4.3, duration_hours=2.0,
                   tags=["地标", "摄影", "户外"]),
    ]


@pytest.fixture
def content_recommender() -> ContentRecommender:
    return ContentRecommender()


# ── Content-Based Tests ──

class TestContentRecommender:
    """Test content-based recommendation scoring."""

    def test_score_interest_match(self, content_recommender, sample_attractions):
        """Attractions with matching interest tags should score higher."""
        score_museum = content_recommender.score_attraction(
            sample_attractions[0],  # 故宫 - has "博物馆" tag
            interests=["文化", "历史", "博物馆"],
            travel_style=None,
            budget_min=None,
            budget_max=None,
        )
        score_street = content_recommender.score_attraction(
            sample_attractions[2],  # 王府井 - no matching tags
            interests=["文化", "历史", "博物馆"],
            travel_style=None,
            budget_min=None,
            budget_max=None,
        )
        assert score_museum > score_street

    def test_score_budget_match(self, content_recommender, sample_attractions):
        """Attractions within budget should score higher."""
        score_within = content_recommender.score_attraction(
            sample_attractions[3],  # 颐和园 ¥30
            interests=[],
            travel_style=None,
            budget_min=None,
            budget_max=100,
        )
        score_over = content_recommender.score_attraction(
            sample_attractions[4],  # 鸟巢 ¥100
            interests=[],
            travel_style=None,
            budget_min=None,
            budget_max=50,
        )
        assert score_within >= score_over

    def test_recommend_ranking(self, content_recommender, sample_attractions):
        """Recommendations should be sorted by score descending."""
        results = content_recommender.recommend(
            attractions=sample_attractions,
            interests=["文化", "历史"],
            travel_style=None,
            budget_min=None,
            budget_max=200,
            top_k=3,
        )
        assert len(results) == 3
        assert results[0][1] >= results[1][1] >= results[2][1]

    def test_recommend_top_k(self, content_recommender, sample_attractions):
        """Should respect top_k limit."""
        results = content_recommender.recommend(
            attractions=sample_attractions,
            interests=[],
            travel_style=None,
            budget_min=None,
            budget_max=None,
            top_k=2,
        )
        assert len(results) == 2

    def test_no_interests_returns_neutral(self, content_recommender, sample_attractions):
        """Without interests, scores should be neutral (~0.5)."""
        score = content_recommender.score_attraction(
            sample_attractions[0],
            interests=[],
            travel_style=None,
            budget_min=None,
            budget_max=None,
        )
        assert 0.3 <= score <= 0.7


class TestConstraintFilter:
    """Test constraint-based filtering."""

    def test_budget_filter(self):
        filter_ = ConstraintFilter()
        scored = [
            (sample_a(0), 0.8),
            (sample_a(100), 0.7),
            (sample_a(200), 0.6),
        ]
        result = filter_.apply_constraints(scored, budget_max=150)
        assert len(result) == 2

    def test_minimum_score_filter(self):
        filter_ = ConstraintFilter(min_score=0.5)
        scored = [
            (sample_a(10), 0.8),
            (sample_a(10), 0.3),
            (sample_a(10), 0.1),
        ]
        result = filter_.apply_constraints(scored)
        assert len(result) == 1

    def test_no_filters_applied(self):
        filter_ = ConstraintFilter()
        scored = [
            (sample_a(10), 0.8),
            (sample_a(20), 0.6),
        ]
        result = filter_.apply_constraints(scored)
        assert len(result) == 2


def sample_a(price: float) -> Attraction:
    return Attraction(
        id=f"test_{price}", name="Test", category="park",
        location="北京", price_range=price, rating=4.0,
        duration_hours=1.0, tags=[],
    )


# ── Hybrid Recommender Tests ──

class TestHybridRecommender:
    """Test the hybrid recommendation pipeline."""

    def test_cold_start_recommendation(self, sample_attractions):
        """Cold-start users should get content-based recommendations."""
        recommender = HybridRecommender()
        results = recommender.recommend(
            attractions=sample_attractions,
            interests=["文化", "历史"],
            travel_style=None,
            budget_min=None,
            budget_max=200,
            top_k=3,
        )
        assert len(results) == 3
        # 故宫 should rank highest due to museum/history tags
        assert results[0].id == "a1"

    def test_budget_constraint_in_hybrid(self, sample_attractions):
        """Budget constraints should filter recommendations."""
        recommender = HybridRecommender()
        results = recommender.recommend(
            attractions=sample_attractions,
            interests=[],
            travel_style=None,
            budget_max=50,
            top_k=10,
        )
        for attr in results:
            assert attr.price_range <= 50

    def test_top_k_respected(self, sample_attractions):
        """Should return at most top_k results."""
        recommender = HybridRecommender()
        results = recommender.recommend(
            attractions=sample_attractions,
            interests=[],
            top_k=2,
        )
        assert len(results) <= 2

    def test_empty_attractions_list(self):
        recommender = HybridRecommender()
        results = recommender.recommend(
            attractions=[],
            interests=[],
            top_k=5,
        )
        assert results == []

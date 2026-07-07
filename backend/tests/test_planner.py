"""Tests for the planner engine."""

from __future__ import annotations

import pytest

from app.context.manager import ContextManager
from app.models import Attraction, IntentResult, IntentType, PlanningStage
from app.planner.engine import PlannerEngine


@pytest.fixture
def planner() -> PlannerEngine:
    p = PlannerEngine()
    # Register sample attractions
    p.register_attractions([
        Attraction(id="bjd_001", name="故宫博物院", category="museum", location="北京",
                   price_range=60, rating=4.9, duration_hours=4.0,
                   tags=["文化", "历史", "博物馆", "地标"]),
        Attraction(id="bjd_002", name="长城", category="landmark", location="北京",
                   price_range=40, rating=4.8, duration_hours=6.0,
                   tags=["徒步", "历史", "登山"]),
        Attraction(id="bjd_003", name="颐和园", category="park", location="北京",
                   price_range=30, rating=4.6, duration_hours=3.0,
                   tags=["休闲", "公园", "散步"]),
        Attraction(id="bjd_004", name="南锣鼓巷", category="street", location="北京",
                   price_range=0, rating=4.3, duration_hours=2.0,
                   tags=["美食", "逛街", "文化", "小吃"]),
        Attraction(id="bjd_005", name="天坛公园", category="park", location="北京",
                   price_range=15, rating=4.5, duration_hours=2.0,
                   tags=["休闲", "公园", "历史"]),
    ])
    return p


class TestPlannerDuration:
    """Test trip duration estimation."""

    def test_weekend_duration(self, planner):
        assert planner._estimate_duration("周末去北京玩", {}) == 2

    def test_three_day_duration(self, planner):
        assert planner._estimate_duration("北京三天两夜", {}) == 3

    def test_seven_day_duration(self, planner):
        assert planner._estimate_duration("去北京玩一周", {}) == 7

    def test_default_duration(self, planner):
        assert planner._estimate_duration("推荐北京景点", {}) == 3


class TestPlannerTransportNotes:
    """Test daily transport note generation."""

    def test_clustered_attractions(self, planner):
        attrs = [
            Attraction(id="a1", name="A", category="park", location="北京东城区",
                       price_range=0, rating=4.0, duration_hours=1.0, tags=[]),
            Attraction(id="a2", name="B", category="park", location="北京东城区",
                       price_range=0, rating=4.0, duration_hours=1.0, tags=[]),
        ]
        note = planner._generate_transport_note(0, attrs)
        assert "同一区域" in note

    def test_scattered_attractions(self, planner):
        attrs = [
            Attraction(id="a1", name="A", category="park", location="北京朝阳区",
                       price_range=0, rating=4.0, duration_hours=1.0, tags=[]),
            Attraction(id="a2", name="B", category="park", location="北京海淀区",
                       price_range=0, rating=4.0, duration_hours=1.0, tags=[]),
        ]
        note = planner._generate_transport_note(0, attrs)
        assert "地铁" in note or "打车" in note


class TestPlannerTips:
    """Test travel tip generation."""

    def test_budget_style_tips(self, planner):
        tips = planner._generate_tips("北京", "budget", 1)
        assert len(tips) >= 2
        assert any("学生证" in t or "折扣" in t for t in tips)

    def test_family_style_tips(self, planner):
        tips = planner._generate_tips("北京", "family", 3)
        assert any("休息" in t or "儿童" in t for t in tips)

    def test_group_tips(self, planner):
        tips = planner._generate_tips("北京", "leisure", 5)
        assert any("包车" in t or "商务" in t for t in tips)

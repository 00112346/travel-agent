"""Tests for the intent recognition engine (regex layer + entity extraction)."""

from __future__ import annotations

import pytest

from app.intent.engine import classify_via_regex, recognize_intent, determine_planning_stage
from app.intent.entities import (
    extract_all_entities,
    extract_location,
    extract_date,
    extract_budget,
    extract_people,
    extract_style,
    extract_activity,
)
from app.models import IntentType, PlanningStage


# ── Regex Pattern Tests ──

class TestRegexPatterns:
    """Test that regex patterns correctly match expected user messages."""

    def test_plan_trip(self):
        result = classify_via_regex("帮我规划一个北京3天的行程")
        assert result is not None
        assert result.intent == IntentType.PLAN_TRIP
        assert result.confidence >= 0.7

    def test_plan_trip_variants(self):
        for msg in [
            "制定上海旅行计划",
            "安排一下广州的出游路线",
            "规划杭州两日游",
        ]:
            result = classify_via_regex(msg)
            assert result is not None
            assert result.intent == IntentType.PLAN_TRIP

    def test_recommend_attraction(self):
        result = classify_via_regex("推荐一些成都好玩的景点")
        assert result is not None
        assert result.intent == IntentType.RECOMMEND_ATTRACTION

    def test_recommend_attraction_variants(self):
        for msg in [
            "上海有什么值得打卡的地方？",
            "推荐几个北京的景点",
        ]:
            result = classify_via_regex(msg)
            assert result is not None
            assert result.intent == IntentType.RECOMMEND_ATTRACTION

    def test_check_weather(self):
        result = classify_via_regex("北京下周天气怎么样")
        assert result is not None
        assert result.intent == IntentType.CHECK_WEATHER

    def test_book_hotel(self):
        result = classify_via_regex("推荐上海外滩附近的酒店")
        assert result is not None
        assert result.intent == IntentType.BOOK_HOTEL

    def test_transport_info(self):
        result = classify_via_regex("从北京到上海怎么交通方便")
        assert result is not None
        assert result.intent == IntentType.TRANSPORT_INFO

    def test_food_recommend(self):
        result = classify_via_regex("成都有什么特色美食推荐")
        assert result is not None
        assert result.intent == IntentType.FOOD_RECOMMEND

    def test_budget_calc(self):
        result = classify_via_regex("去三亚玩5天大概需要多少钱")
        assert result is not None
        assert result.intent == IntentType.BUDGET_CALC

    def test_modify_plan(self):
        result = classify_via_regex("把明天的行程改成下午")
        assert result is not None
        assert result.intent == IntentType.MODIFY_PLAN


# ── Entity Extraction Tests ──

class TestEntityExtraction:
    """Test entity extraction from user messages."""

    def test_extract_location_destination(self):
        assert extract_location("去北京旅游") == "北京"
        assert extract_location("东京有什么好玩的") == "东京"

    def test_extract_location_in_city(self):
        assert extract_location("上海有什么好玩的") == "上海"

    def test_extract_location_none(self):
        assert extract_location("今天天气不错") is None

    def test_extract_date_iso(self):
        result = extract_date("2024年7月10日出发")
        assert result is not None

    def test_extract_date_relative(self):
        result = extract_date("下周末去")
        assert result is not None

    def test_extract_date_none(self):
        assert extract_date("推荐个好地方") is None

    def test_extract_budget_simple(self):
        result = extract_budget("预算5000元")
        assert result is not None
        assert result >= 5000

    def test_extract_budget_range(self):
        result = extract_budget("预算3000-5000")
        assert result is not None

    def test_extract_budget_none(self):
        assert extract_budget("随便逛逛") is None

    def test_extract_people_number(self):
        assert extract_people("两个人去") == 2
        assert extract_people("3个人") == 3
        assert extract_people("一家五口") == 5

    def test_extract_people_keyword(self):
        assert extract_people("情侣出游") == 2
        assert extract_people("亲子旅行") == 3
        assert extract_people("全家出游") == 4

    def test_extract_people_none(self):
        assert extract_people("一个人去") is None

    def test_extract_style_backpacker(self):
        assert extract_style("穷游攻略") == "budget"
        assert extract_style("背包客路线") == "backpacker"

    def test_extract_style_luxury(self):
        assert extract_style("豪华五星级酒店") == "luxury"

    def test_extract_style_cultural(self):
        assert extract_style("人文历史之旅") == "cultural"

    def test_extract_style_family(self):
        assert extract_style("亲子游") == "family"
        assert extract_style("带娃出行") == "family"

    def test_extract_style_none(self):
        assert extract_style("随便") is None

    def test_extract_activity_hiking(self):
        assert extract_activity("想去爬山") == "爬山"

    def test_extract_activity_diving(self):
        assert extract_activity("想潜水") == "潜水"

    def test_extract_activity_none(self):
        assert extract_activity("随便逛逛") is None

    def test_extract_all_entities(self):
        entities = extract_all_entities("去北京旅游，预算5000，两个人，喜欢文化")
        assert entities["location"] == "北京"
        assert entities["budget"] is not None
        assert entities["style"] == "cultural"


# ── Planning Stage Tests ──

class TestPlanningStage:
    """Test planning stage determination."""

    def test_intent_recognized_high_confidence(self):
        from app.models import IntentResult
        result = IntentResult(
            intent=IntentType.PLAN_TRIP,
            confidence=0.9,
            entities={},
        )
        stage = determine_planning_stage(result, 0.9, False)
        assert stage == PlanningStage.INTENT_RECOGNIZED

    def test_need_clarification_low_confidence(self):
        from app.models import IntentResult
        result = IntentResult(
            intent=IntentType.PLAN_TRIP,
            confidence=0.3,
            entities={},
        )
        stage = determine_planning_stage(result, 0.3, True)
        assert stage == PlanningStage.NEED_CLARIFICATION

    def test_modify_plan_stage(self):
        from app.models import IntentResult
        result = IntentResult(
            intent=IntentType.MODIFY_PLAN,
            confidence=0.9,
            entities={},
        )
        stage = determine_planning_stage(result, 0.9, False)
        assert stage == PlanningStage.PLAN_MODIFYING


# ── Async Tests ──

@pytest.mark.asyncio
async def test_recognize_intent_async():
    """Test the full async intent recognition pipeline."""
    result = await recognize_intent("帮我规划一个北京3天的行程")
    assert result is not None
    assert result.intent == IntentType.PLAN_TRIP
    assert result.confidence >= 0.5

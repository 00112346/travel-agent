"""
8 high-frequency intent regex patterns for O(1) fast routing.

Each pattern tuple: (compiled_regex, IntentType, priority_rank)
Lower rank = higher priority (evaluated first).
"""

from __future__ import annotations

import re
from typing import NamedTuple

from app.models import IntentType


class IntentPattern(NamedTuple):
    regex: re.Pattern[str]
    intent: IntentType
    priority: int


# ── Pattern definitions ──

INTENT_PATTERNS: list[IntentPattern] = [
    # 1. PLAN_TRIP — general trip itinerary planning
    IntentPattern(
        regex=re.compile(
            r".*(计划|规划|安排|制定).*?(行程|路线|旅游|旅行|出游|出行)",
            re.IGNORECASE,
        ),
        intent=IntentType.PLAN_TRIP,
        priority=1,
    ),
    # 2. RECOMMEND_ATTRACTION — attraction / sightseeing recommendation
    IntentPattern(
        regex=re.compile(
            r".*(推荐|有什么.*好玩|景点|打卡|参观|游览|逛).*?(地方|景点|景区|博物馆|公园)",
            re.IGNORECASE,
        ),
        intent=IntentType.RECOMMEND_ATTRACTION,
        priority=2,
    ),
    # 3. CHECK_WEATHER — weather inquiry
    IntentPattern(
        regex=re.compile(
            r".*(天气|气温|下雨|温度|降温|升温|刮风|雾霾|紫外线)",
            re.IGNORECASE,
        ),
        intent=IntentType.CHECK_WEATHER,
        priority=3,
    ),
    # 4. BOOK_HOTEL — hotel / accommodation booking
    IntentPattern(
        regex=re.compile(
            r".*(预订|订酒店|住宿|宾馆|民宿|旅馆|酒店.*推荐|住.*哪里)",
            re.IGNORECASE,
        ),
        intent=IntentType.BOOK_HOTEL,
        priority=4,
    ),
    # 5. TRANSPORT_INFO — transportation / transit information
    IntentPattern(
        regex=re.compile(
            r".*(交通|地铁|公交|打车|高铁|飞机|航班|怎么去|怎么走|出行方式|到达)",
            re.IGNORECASE,
        ),
        intent=IntentType.TRANSPORT_INFO,
        priority=5,
    ),
    # 6. FOOD_RECOMMEND — food / restaurant recommendation
    IntentPattern(
        regex=re.compile(
            r".*(美食|餐厅|吃|特色菜|小吃|餐馆|夜市|必吃|好吃|舌尖上的)",
            re.IGNORECASE,
        ),
        intent=IntentType.FOOD_RECOMMEND,
        priority=6,
    ),
    # 7. BUDGET_CALC — budget / cost estimation
    IntentPattern(
        regex=re.compile(
            r".*(预算|多少钱|花费|贵不贵|费用|开销|大概.*钱|要花.*多少)",
            re.IGNORECASE,
        ),
        intent=IntentType.BUDGET_CALC,
        priority=7,
    ),
    # 8. MODIFY_PLAN — modify existing itinerary
    IntentPattern(
        regex=re.compile(
            r".*(改|调整|换|删|添加|增加|去掉|修改).*?(行程|计划|安排|路线|方案)",
            re.IGNORECASE,
        ),
        intent=IntentType.MODIFY_PLAN,
        priority=8,
    ),
]

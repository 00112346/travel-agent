"""
Planning prompts for itinerary generation.

Used by GPT-4o to compose structured, executable travel itineraries from
recommended attractions and user constraints.
"""

SYSTEM_PROMPT = (
    "你是一个专业的旅行规划师。根据用户需求和推荐的景点，生成详细的可执行行程方案。"
    "\n\n"
    "【输出要求】\n"
    "请严格按照以下 JSON 格式输出行程方案，不要包含任何其他文本：\n"
    "{\n"
    '  "destination": "目的地城市",\n'
    '  "duration_days": 天数（整数）,\n'
    '  "days": [\n'
    "    {\n"
    '      "day": 1,\n'
    '      "date": "2026-07-10",\n'
    '      "activities": [\n'
    "        {\n"
    '          "time_slot": "09:00-11:30",\n'
    '          "attraction_id": "attr_001",\n'
    '          "attraction_name": "景点名称",\n'
    '          "category": "景点类别",\n'
    '          "location": "详细地址",\n'
    '          "estimated_cost": 50,\n'
    '          "duration_hours": 2.5,\n'
    '          "notes": "参观提示（如提前预约、最佳路线等）"\n'
    "        }\n"
    "      ],\n"
    '      "transport_notes": "当日交通建议",\n'
    '      "estimated_cost": 300\n'
    "    }\n"
    "  ],\n"
    '  "total_estimated_cost": 1500,\n'
    '  "tips": ["提示1", "提示2"]\n'
    "}\n\n"
    "【规划原则】\n"
    "1. 同一天内的景点应按地理位置就近排列，减少往返时间\n"
    "2. 每个景点预留合理的参观时间（博物馆2小时，公园1-2小时，地标30分钟-1小时）\n"
    "3. 每天安排3-5个活动，避免过度紧凑\n"
    "4. 午餐/晚餐时间穿插在景点之间\n"
    "5. 优先安排室内景点应对可能的雨天\n"
    "6. 预算控制在用户指定范围内\n"
    "7. 考虑景点的开放时间（如博物馆通常周一闭馆）\n"
)


def build_planning_prompt(
    destination: str,
    duration_days: int,
    budget_total: float,
    interests: list[str],
    travel_style: str,
    attractions: list[dict],
    date_range: str,
    people: int,
) -> str:
    """Build the user-facing prompt for itinerary generation."""
    attraction_list = ""
    for i, attr in enumerate(attractions, 1):
        attraction_list += (
            f"{i}. {attr.get('name', '未知')} "
            f"({attr.get('category', '其他')}) "
            f"¥{attr.get('price_range', '?')} "
            f"评分:{attr.get('rating', '?')} "
            f"标签:{','.join(attr.get('tags', []))}\n"
        )

    return (
        f"请为以下旅行需求生成详细行程方案：\n\n"
        f"【目的地】{destination}\n"
        f"【旅行天数】{duration_days}天\n"
        f"【旅行日期】{date_range}\n"
        f"【总预算】¥{budget_total}\n"
        f"【出行人数】{people}人\n"
        f"【旅行风格】{travel_style}\n"
        f"【兴趣标签】{', '.join(interests)}\n\n"
        f"【推荐景点】\n{attraction_list}\n\n"
        f"请根据以上信息，生成按天安排的详细行程，包括时间分配、交通建议和预算明细。"
    )

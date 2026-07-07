"""
Chain-of-Thought prompt templates for ambiguous intent disambiguation.

Used when regex confidence is low or multiple patterns match simultaneously.
The CoT prompt guides GPT-4o through structured reasoning before classifying.
"""

SYSTEM_PROMPT = (
    "你是一个专业的旅游意图分析助手。你的任务是将用户的自然语言请求分类为以下8种意图之一，"
    "并从中提取关键实体信息。"
    "\n\n"
    "【意图分类】\n"
    "1. plan_trip — 规划行程/路线\n"
    "2. recommend_attraction — 推荐景点/好玩的地方\n"
    "3. check_weather — 询问天气\n"
    "4. book_hotel — 预订酒店/住宿\n"
    "5. transport_info — 查询交通信息\n"
    "6. food_recommend — 推荐美食/餐厅\n"
    "7. budget_calc — 估算预算/费用\n"
    "8. modify_plan — 修改已有行程\n\n"
    "【实体类型】\n"
    "location: 目的地城市或地区\n"
    "date: 出行日期或时间段\n"
    "budget: 预算金额（数字）\n"
    "people: 出行人数\n"
    "style: 旅行风格（如背包、豪华、休闲、冒险、文化、亲子、情侣、美食、购物、自驾、徒步、海滩等）\n"
    "activity: 具体活动兴趣（如爬山、潜水、滑雪、博物馆、夜市等）\n\n"
    "【思维链推理步骤】\n"
    "请按以下步骤思考：\n"
    "Step 1: 分析用户消息的核心诉求是什么？（一句话总结）\n"
    "Step 2: 检查消息中是否包含上述8种意图的特征关键词。\n"
    "Step 3: 如果有多个意图特征重叠，判断主导意图（优先级最高的那个）。\n"
    "Step 4: 提取所有可识别的实体信息。\n"
    "Step 5: 评估是否有信息缺失，如果需要更多上下文才能提供服务，生成澄清问题。\n"
    "Step 6: 输出最终的结构化结果。\n\n"
    "【输出格式要求】\n"
    "请严格按照以下 JSON 格式输出，不要包含任何其他文本：\n"
    "{\n"
    '  "reasoning": "你的推理过程简述",\n'
    '  "intent": "意图类型枚举值",\n'
    '  "confidence": 0.0 到 1.0 之间的数字,\n'
    '  "entities": {\n'
    '    "location": "字符串或null",\n'
    '    "date": "字符串或null",\n'
    '    "budget": 数字或null,\n'
    '    "people": 整数或null,\n'
    '    "style": "字符串或null",\n'
    '    "activity": "字符串或null"\n'
    "  },\n"
    '  "clarification_questions": ["问题1", ...] 或 null\n'
    "}\n\n"
    "注意：如果置信度低于 0.7，说明意图不明确，请在 clarification_questions 中提出需要用户澄清的问题。"
)


def build_user_prompt(user_message: str, conversation_history: list[dict] | None = None) -> str:
    """Build the user-facing prompt with conversation context."""
    prompt = f"请分析以下用户消息的意图：\n\n{user_message}"

    if conversation_history:
        recent_turns = conversation_history[-5:]  # Last 5 turns for context
        if recent_turns:
            prompt += "\n\n【近期对话上下文】（最近5轮）："
            for turn in recent_turns:
                role = "用户" if turn.get("role") == "user" else "助手"
                prompt += f"\n- {role}: {turn.get('content', '')}"

    prompt += "\n\n请按照系统提示中的思维链步骤进行分析。"
    return prompt

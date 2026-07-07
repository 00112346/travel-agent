"""
Entity extraction patterns for pulling structured data from user messages.

Extracts 6 entity types: location, date, budget, people, style, activity.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional


def extract_location(text: str) -> Optional[str]:
    """Extract destination/city names from user message."""
    # Patterns: "去北京", "东京旅游", "上海有什么好玩的"
    patterns = [
        r"(?:去|到|往|前往|想去|打算去)([一-龥]{2,8})",
        r"([一-龥]{2,6})(?:旅游|旅行|游玩|出差|逛逛|打卡)",
        r"(?:在|位于)([一-龥]{2,6})",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return m.group(1)
    return None


def extract_date(text: str) -> Optional[str]:
    """Extract date references from user message."""
    patterns = [
        r"(?:在|从|到|出发|返回)?(\d{4}[年\-]\d{1,2}[月\-]\d{1,2}日?)",
        r"(?:下|本|这)(?:周|个月|周末)",
        r"(\d{1,2}月\d{1,2}日)",
        r"(?:几号|什么时候|哪天|何时)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return m.group(1)
    return None


def extract_budget(text: str) -> Optional[float]:
    """Extract budget amount from user message."""
    patterns = [
        r"(?:预算|花费|最多|不超过|愿意花)(\d+(?:万|千)?(?:到|-)\d+(?:万|千)?)",
        r"(\d+(?:万|千))(?:元|块|rmb)",
        r"(\d+)\s*(?:元|块|rmb|cny)",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            amount_str = m.group(1)
            # Handle ranges like "3000-5000" or "1万到2万"
            amount_str = amount_str.replace("万", "").replace("千", "")
            try:
                return float(amount_str)
            except ValueError:
                pass
    return None


def extract_people(text: str) -> Optional[int]:
    """Extract number of travelers from user message."""
    patterns = [
        r"(\d+)\s*(?:人|位|个|对|情侣|家人|朋友)",
        r"(?:单人|双人|三人|四人|五人|六人|全家|亲子)",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            word = m.group(0)
            if "单人" in word:
                return 1
            if "双人" in word:
                return 2
            if "三人" in word:
                return 3
            if "四人" in word:
                return 4
            if "五人" in word:
                return 5
            if "六人" in word:
                return 6
            if "情侣" in word:
                return 2
            if "全家" in word:
                return 4
            if "亲子" in word:
                return 3
            return int(m.group(1))
    return None


def extract_style(text: str) -> Optional[str]:
    """Extract travel style preference from user message."""
    styles = {
        "背包": "backpacker",
        "穷游": "budget",
        "豪华": "luxury",
        "高端": "luxury",
        "休闲": "leisure",
        "放松": "leisure",
        "冒险": "adventure",
        "探险": "adventure",
        "文化": "cultural",
        "人文": "cultural",
        "历史": "cultural",
        "亲子": "family",
        "带娃": "family",
        "儿童": "family",
        "情侣": "romantic",
        "蜜月": "romantic",
        "浪漫": "romantic",
        "摄影": "photography",
        "美食": "foodie",
        "购物": "shopping",
        "自驾": "roadtrip",
        "徒步": "hiking",
        "登山": "hiking",
        "海滩": "beach",
        "海边": "beach",
        "海岛": "beach",
    }
    for keyword, style in styles.items():
        if keyword in text:
            return style
    return None


def extract_activity(text: str) -> Optional[str]:
    """Extract specific activity interest from user message."""
    activities = [
        "爬山", "游泳", "潜水", "滑雪", "冲浪", "骑行", "露营",
        "温泉", "泡汤", "看海", "逛街", "博物馆", "美术馆",
        "听音乐会", "看演出", "逛夜市", "吃美食", "拍照",
    ]
    for activity in activities:
        if activity in text:
            return activity
    return None


def extract_all_entities(text: str) -> Dict[str, Any]:
    """Extract all 6 entity types from a user message."""
    return {
        "location": extract_location(text),
        "date": extract_date(text),
        "budget": extract_budget(text),
        "people": extract_people(text),
        "style": extract_style(text),
        "activity": extract_activity(text),
    }

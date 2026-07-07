"""
Seed data for the Travel Agent system.

Populates Neo4j with sample attractions, user profiles, interests,
and behavioral ratings for testing and demonstration.
"""

from __future__ import annotations

import logging

from app.graph.repositories import AttractionRepository, BehaviorRepository

logger = logging.getLogger(__name__)

# ── Sample Attractions ──

SAMPLE_ATTRACTIONS = [
    # Beijing
    {"id": "bjd_001", "name": "故宫博物院", "category": "museum", "location": "北京",
     "price": 60, "rating": 4.9, "duration": 4.0, "tags": ["文化", "历史", "博物馆", "地标"]},
    {"id": "bjd_002", "name": "长城", "category": "landmark", "location": "北京",
     "price": 40, "rating": 4.8, "duration": 6.0, "tags": ["徒步", "历史", "登山", "地标"]},
    {"id": "bjd_003", "name": "颐和园", "category": "park", "location": "北京",
     "price": 30, "rating": 4.6, "duration": 3.0, "tags": ["休闲", "公园", "散步", "文化"]},
    {"id": "bjd_004", "name": "天坛公园", "category": "park", "location": "北京",
     "price": 15, "rating": 4.5, "duration": 2.0, "tags": ["休闲", "公园", "历史", "散步"]},
    {"id": "bjd_005", "name": "南锣鼓巷", "category": "street", "location": "北京",
     "price": 0, "rating": 4.3, "duration": 2.0, "tags": ["美食", "逛街", "文化", "小吃"]},
    {"id": "bjd_006", "name": "雍和宫", "category": "temple", "location": "北京",
     "price": 25, "rating": 4.5, "duration": 1.5, "tags": ["文化", "历史", "宗教"]},
    {"id": "bjd_007", "name": "798艺术区", "category": "museum", "location": "北京",
     "price": 0, "rating": 4.4, "duration": 3.0, "tags": ["艺术", "博物馆", "摄影", "文化"]},
    {"id": "bjd_008", "name": "什刹海", "category": "landmark", "location": "北京",
     "price": 0, "rating": 4.3, "duration": 2.0, "tags": ["休闲", "夜景", "散步", "浪漫"]},

    # Shanghai
    {"id": "shd_001", "name": "外滩", "category": "landmark", "location": "上海",
     "price": 0, "rating": 4.8, "duration": 2.0, "tags": ["夜景", "地标", "浪漫", "摄影"]},
    {"id": "shd_002", "name": "迪士尼乐园", "category": "park", "location": "上海",
     "price": 475, "rating": 4.6, "duration": 8.0, "tags": ["亲子", "乐园", "互动"]},
    {"id": "shd_003", "name": "豫园", "category": "park", "location": "上海",
     "price": 40, "rating": 4.4, "duration": 2.0, "tags": ["文化", "历史", "小吃"]},
    {"id": "shd_004", "name": "上海博物馆", "category": "museum", "location": "上海",
     "price": 0, "rating": 4.7, "duration": 3.0, "tags": ["博物馆", "文化", "历史"]},
    {"id": "shd_005", "name": "南京路步行街", "category": "street", "location": "上海",
     "price": 0, "rating": 4.3, "duration": 2.0, "tags": ["逛街", "购物", "美食", "夜市"]},
    {"id": "shd_006", "name": "田子坊", "category": "street", "location": "上海",
     "price": 0, "rating": 4.2, "duration": 2.0, "tags": ["艺术", "逛街", "咖啡"]},

    # Chengdu
    {"id": "cd_001", "name": "大熊猫繁育研究基地", "category": "park", "location": "成都",
     "price": 55, "rating": 4.7, "duration": 4.0, "tags": ["亲子", "互动", "动物"]},
    {"id": "cd_002", "name": "武侯祠", "category": "temple", "location": "成都",
     "price": 50, "rating": 4.5, "duration": 2.0, "tags": ["文化", "历史"]},
    {"id": "cd_003", "name": "锦里古街", "category": "street", "location": "成都",
     "price": 0, "rating": 4.3, "duration": 2.0, "tags": ["美食", "小吃", "逛街", "夜市"]},
    {"id": "cd_004", "name": "宽窄巷子", "category": "street", "location": "成都",
     "price": 0, "rating": 4.4, "duration": 2.0, "tags": ["文化", "美食", "逛街"]},
    {"id": "cd_005", "name": "青城山", "category": "landmark", "location": "成都",
     "price": 80, "rating": 4.6, "duration": 5.0, "tags": ["徒步", "登山", "户外", "自然"]},
    {"id": "cd_006", "name": "都江堰", "category": "landmark", "location": "成都",
     "price": 80, "rating": 4.7, "duration": 4.0, "tags": ["历史", "文化", "户外"]},

    # Hangzhou
    {"id": "hz_001", "name": "西湖", "category": "park", "location": "杭州",
     "price": 0, "rating": 4.9, "duration": 4.0, "tags": ["休闲", "散步", "浪漫", "摄影", "自然"]},
    {"id": "hz_002", "name": "灵隐寺", "category": "temple", "location": "杭州",
     "price": 75, "rating": 4.6, "duration": 2.0, "tags": ["文化", "历史", "宗教"]},
    {"id": "hz_003", "name": "宋城", "category": "park", "location": "杭州",
     "price": 300, "rating": 4.3, "duration": 5.0, "tags": ["娱乐", "文化", "演出"]},
    {"id": "hz_004", "name": "龙井村", "category": "landmark", "location": "杭州",
     "price": 0, "rating": 4.2, "duration": 2.0, "tags": ["休闲", "自然", "散步"]},

    # Xi'an
    {"id": "xa_001", "name": "兵马俑", "category": "museum", "location": "西安",
     "price": 120, "rating": 4.8, "duration": 3.0, "tags": ["历史", "文化", "博物馆"]},
    {"id": "xa_002", "name": "大雁塔", "category": "temple", "location": "西安",
     "price": 25, "rating": 4.5, "duration": 2.0, "tags": ["文化", "历史", "夜景"]},
    {"id": "xa_003", "name": "回民街", "category": "street", "location": "西安",
     "price": 0, "rating": 4.4, "duration": 2.0, "tags": ["美食", "小吃", "夜市"]},
    {"id": "xa_004", "name": "华清宫", "category": "landmark", "location": "西安",
     "price": 160, "rating": 4.5, "duration": 3.0, "tags": ["历史", "文化", "温泉"]},

    # Sanya
    {"id": "sy_001", "name": "亚龙湾", "category": "beach", "location": "三亚",
     "price": 0, "rating": 4.7, "duration": 4.0, "tags": ["海滩", "游泳", "潜水", "冲浪", "浪漫"]},
    {"id": "sy_002", "name": "天涯海角", "category": "landmark", "location": "三亚",
     "price": 42, "rating": 4.2, "duration": 2.0, "tags": ["海滩", "摄影", "浪漫"]},
    {"id": "sy_003", "name": "南山文化旅游区", "category": "temple", "location": "三亚",
     "price": 129, "rating": 4.5, "duration": 3.0, "tags": ["文化", "历史", "宗教"]},
    {"id": "sy_004", "name": "蜈支洲岛", "category": "beach", "location": "三亚",
     "price": 138, "rating": 4.6, "duration": 5.0, "tags": ["海滩", "潜水", "游泳", "海岛"]},
]

# ── Sample Users ──

SAMPLE_USERS = [
    {
        "user_id": "user_demo_01",
        "name": "小明",
        "email": "xiaoming@example.com",
        "interests": ["文化", "历史", "博物馆"],
        "styles": ["cultural"],
        "ratings": {
            "bjd_001": 5, "bjd_002": 4, "bjd_003": 4, "bjd_006": 5,
            "shd_004": 4, "xa_001": 5, "xa_002": 4,
        },
    },
    {
        "user_id": "user_demo_02",
        "name": "小红",
        "email": "xiaohong@example.com",
        "interests": ["美食", "逛街", "摄影"],
        "styles": ["foodie", "shopping"],
        "ratings": {
            "bjd_005": 4, "bjd_008": 3, "shd_005": 5, "shd_006": 4,
            "cd_003": 5, "cd_004": 4, "xa_003": 5,
            "hz_001": 4, "sy_001": 3,
        },
    },
    {
        "user_id": "user_demo_03",
        "name": "大壮",
        "email": "dazhuang@example.com",
        "interests": ["徒步", "户外", "自然"],
        "styles": ["adventure", "hiking"],
        "ratings": {
            "bjd_002": 5, "cd_005": 5, "cd_006": 4,
            "hz_004": 3, "sy_004": 4, "shd_002": 2,
        },
    },
    {
        "user_id": "user_demo_04",
        "name": "莉莉",
        "email": "lili@example.com",
        "interests": ["亲子", "乐园", "动物"],
        "styles": ["family"],
        "ratings": {
            "shd_002": 5, "cd_001": 5, "hz_003": 4,
            "bjd_003": 3, "sy_001": 4,
        },
    },
    {
        "user_id": "user_demo_05",
        "name": "阿杰",
        "email": "ajie@example.com",
        "interests": ["海滩", "潜水", "浪漫"],
        "styles": ["romantic", "beach"],
        "ratings": {
            "sy_001": 5, "sy_002": 4, "sy_004": 5, "sy_003": 3,
            "shd_001": 4, "hz_001": 4, "bjd_008": 3,
        },
    },
]


def seed_attractations() -> int:
    """Seed the attraction catalog into Neo4j. Returns count of attractions seeded."""
    count = 0
    for attr_data in SAMPLE_ATTRACTIONS:
        try:
            AttractionRepository.create_attraction(
                attraction_id=attr_data["id"],
                name=attr_data["name"],
                category=attr_data["category"],
                location=attr_data["location"],
                price=attr_data["price"],
                rating=attr_data["rating"],
                duration=attr_data["duration"],
                tags=attr_data["tags"],
            )
            count += 1
        except Exception as e:
            logger.warning("Failed to seed attraction %s: %s", attr_data["id"], e)
    logger.info("Seeded %d attractions", count)
    return count


def seed_users() -> int:
    """Seed demo users with interests and ratings into Neo4j. Returns count."""
    count = 0
    for user_data in SAMPLE_USERS:
        try:
            from app.graph.repositories import UserRepository
            UserRepository.create_or_update_user(
                user_id=user_data["user_id"],
                name=user_data["name"],
                email=user_data["email"],
            )
            for interest in user_data["interests"]:
                UserRepository.add_interest(user_data["user_id"], tag=interest, weight=1.0)
            for style in user_data["styles"]:
                UserRepository.add_travel_style(user_data["user_id"], style=style, weight=1.0)

            for attr_id, score in user_data["ratings"].items():
                BehaviorRepository.rate_attraction(
                    user_id=user_data["user_id"],
                    attraction_id=attr_id,
                    score=score,
                )
            count += 1
        except Exception as e:
            logger.warning("Failed to seed user %s: %s", user_data["user_id"], e)

    logger.info("Seeded %d users with ratings", count)
    return count


def seed_all() -> dict:
    """Run all seeding operations. Returns counts."""
    attractions = seed_attractations()
    users = seed_users()
    return {"attractions": attractions, "users": users}

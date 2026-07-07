"""
Planner engine — orchestrates the end-to-end trip planning pipeline.

Flow:
  1. Receive intent + entities from IntentEngine
  2. If clarification needed, generate questions via ContextManager
  3. Query Recommender for attraction candidates
  4. Compose structured itinerary via GPT-4o
  5. Return executable plan through ContextManager
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from app.context.manager import ContextManager
from app.intent.engine import recognize_intent
from app.models import (
    Attraction,
    ChatResponse,
    IntentResult,
    ItineraryDay,
    ItineraryPlan,
    PlanningStage,
)
from app.recommender.engine import HybridRecommender

logger = logging.getLogger(__name__)


class PlannerEngine:
    """Orchestrates the trip planning pipeline from user message to executable itinerary."""

    def __init__(self, recommender: Optional[HybridRecommender] = None):
        self.recommender = recommender or HybridRecommender()
        # Seed attraction database for demo/testing
        self._attraction_db: List[Attraction] = []

    def register_attractions(self, attractions: List[Attraction]) -> None:
        """Register candidate attractions in the planner's database."""
        self._attraction_db = attractions

    async def plan(
        self,
        user_message: str,
        context: ContextManager,
        intent_result: Optional[IntentResult] = None,
    ) -> ChatResponse:
        """Execute the full planning pipeline.

        1. Recognize intent (if not pre-computed)
        2. Check if we have enough info → clarify or proceed
        3. Recommend attractions
        4. Generate itinerary
        """
        # ── Step 1: Intent Recognition ──
        if intent_result is None:
            intent_result = await recognize_intent(
                user_message,
                context.get_conversation_history(),
            )

        context.record_intent(intent_result)
        context.merge_entities(intent_result.entities.model_dump() if hasattr(intent_result.entities, 'model_dump') else dict(intent_result.entities))
        context.set_stage(PlanningStage.INTENT_RECOGNIZED)

        # ── Step 2: Check for required clarification ──
        if intent_result.clarification_questions:
            context.set_stage(PlanningStage.NEED_CLARIFICATION)
            questions = "\n".join(f"• {q}" for q in intent_result.clarification_questions)
            return ChatResponse(
                session_id=context.session_id,
                intent=intent_result,
                stage=context.get_stage(),
                message=f"我需要更多信息才能为您规划最佳行程：\n\n{questions}",
            )

        # ── Step 3: Extract planning parameters ──
        entities = context.extracted_entities
        destination = entities.get("location", "未知目的地")
        budget = entities.get("budget", 0)
        people = entities.get("people", 1)
        travel_style = entities.get("style", None)

        # Determine trip duration from context or default
        duration_days = self._estimate_duration(user_message, entities)

        # ── Step 4: Get recommendations ──
        recommendations = self._get_recommendations(
            destination=destination,
            interests=context.user_preferences.get("interests", []),
            travel_style=travel_style,
            budget_min=0,
            budget_max=float(budget) if budget else None,
            duration_days=duration_days,
        )

        # ── Step 5: Generate itinerary ──
        plan = self._generate_itinerary(
            destination=destination,
            duration_days=duration_days,
            recommendations=recommendations,
            budget=budget,
            people=people,
            travel_style=travel_style,
            date_range=entities.get("date", ""),
        )

        context.set_stage(PlanningStage.PLAN_DELIVERED)
        context.update_preference("frequent_destinations", destination)

        return ChatResponse(
            session_id=context.session_id,
            intent=intent_result,
            stage=context.get_stage(),
            message=self._format_response(plan, recommendations),
            plan=plan,
            recommendations=recommendations,
        )

    def _estimate_duration(self, message: str, entities: dict) -> int:
        """Estimate trip duration from user message and extracted entities."""
        # Check for explicit duration mentions
        duration_keywords = {
            "周末": 2,
            "三天": 3,
            "四天": 4,
            "五天": 5,
            "一周": 7,
            "七天": 7,
            "十天": 10,
            "半个月": 15,
        }
        for keyword, days in duration_keywords.items():
            if keyword in message:
                return days

        # Default to 3 days for short trips, 5 for longer
        return 3

    def _get_recommendations(
        self,
        destination: str,
        interests: list[str],
        travel_style: Optional[str],
        budget_min: float,
        budget_max: Optional[float],
        duration_days: int,
    ) -> list[Attraction]:
        """Query the recommender for destination-appropriate attractions."""
        # Filter attractions by destination (simple substring match for MVP)
        destination_attrs = [
            a for a in self._attraction_db
            if destination in a.location or destination in a.name
        ]

        if not destination_attrs:
            # Fallback: return all attractions if destination not found
            destination_attrs = self._attraction_db[:20]

        # Run hybrid recommendation
        scored = self.recommender.content_recommender.recommend(
            attractions=destination_attrs,
            interests=interests,
            travel_style=travel_style,
            budget_min=budget_min,
            budget_max=budget_max,
            top_k=min(duration_days * 5, len(destination_attrs)),
        )

        return [attr for attr, _ in scored]

    def _generate_itinerary(
        self,
        destination: str,
        duration_days: int,
        recommendations: list[Attraction],
        budget: float,
        people: int,
        travel_style: Optional[str],
        date_range: str,
    ) -> ItineraryPlan:
        """Distribute recommended attractions across days into a structured itinerary."""
        # Distribute attractions evenly across days
        attrs_per_day = max(3, len(recommendations) // duration_days)
        days: list[ItineraryDay] = []

        base_date = datetime.now()
        if date_range:
            try:
                # Try to parse date from extracted entity
                date_str = date_range.replace("年", "-").replace("月", "-").replace("日", "")
                base_date = datetime.fromisoformat(date_str.strip())
            except (ValueError, AttributeError):
                pass

        total_cost = 0.0

        for day_idx in range(duration_days):
            day_start = day_idx * attrs_per_day
            day_end = day_start + attrs_per_day
            day_attrs = recommendations[day_start:day_end]

            day_cost = sum(a.price_range for a in day_attrs) * people
            total_cost += day_cost

            days.append(ItineraryDay(
                day=day_idx + 1,
                date=(base_date + timedelta(days=day_idx)).strftime("%Y-%m-%d"),
                activities=day_attrs,
                transport_notes=self._generate_transport_note(day_idx, day_attrs),
                estimated_cost=round(day_cost, 2),
            ))

        tips = self._generate_tips(destination, travel_style, people)

        return ItineraryPlan(
            plan_id=f"plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            destination=destination,
            duration_days=duration_days,
            days=days,
            total_estimated_cost=round(total_cost, 2),
            tips=tips,
        )

    def _generate_transport_note(self, day_idx: int, attractions: list[Attraction]) -> str:
        """Generate daily transport advice based on attraction clustering."""
        if not attractions:
            return "建议乘坐地铁或公交出行"

        # If all attractions are in the same area
        locations = set(a.location[:4] for a in attractions)
        if len(locations) <= 2:
            return "当日景点集中在同一区域，建议步行或短途打车"

        return "当日景点分布在多个区域，建议上午乘地铁，下午打车衔接"

    def _generate_tips(self, destination: str, style: Optional[str], people: int) -> list[str]:
        """Generate practical travel tips."""
        tips = [
            f"建议在出发前通过官方渠道确认{destination}各景点的开放时间和门票政策。",
        ]

        if style == "budget" or style == "backpacker":
            tips.append("善用学生证、老年证等优惠证件，部分景点有折扣。")
            tips.append("选择公共交通而非打车，可大幅降低出行成本。")
        elif style == "luxury":
            tips.append("建议提前预订VIP通道和专属导游服务。")
        elif style == "family":
            tips.append("行程安排宜松不宜紧，每天留足休息时间。")
            tips.append("随身携带儿童常用药品和防晒用品。")

        if people >= 4:
            tips.append("多人出行建议包车或租用商务车，更方便灵活。")

        return tips

    def _format_response(self, plan: ItineraryPlan, recommendations: list[Attraction]) -> str:
        """Format the itinerary plan into a user-friendly text response."""
        lines = [
            f"🗺️ 为您规划的 **{plan.destination} {plan.duration_days}天行程** 如下：\n",
            f"💰 预计总花费：¥{plan.total_estimated_cost:,.0f}",
            "",
        ]

        for day in plan.days:
            lines.append(f"\n--- 📅 **第{day.day}天** ({day.date}) ---")
            if day.estimated_cost:
                lines.append(f"  当日预算：¥{day.estimated_cost:,.0f}")

            for i, activity in enumerate(day.activities, 1):
                lines.append(
                    f"  {i}. 🏛️ **{activity.name}** — ¥{activity.price_range} "
                    f"（{activity.category}，评分 {activity.rating}）"
                )
                if activity.duration_hours:
                    lines.append(f"     建议停留：{activity.duration_hours}小时")

            if day.transport_notes:
                lines.append(f"  🚗 {day.transport_notes}")

        if plan.tips:
            lines.append("\n💡 **旅行提示：**")
            for tip in plan.tips:
                lines.append(f"  • {tip}")

        return "\n".join(lines)

"""
Dual-layer intent recognition engine.

Layer 1: Regex-based fast routing — O(1) lookup against 8 high-frequency intents.
Layer 2: GPT-4o Function Calling fallback — for ambiguous or overlapping requests.

Flow:
  1. Run all regex patterns against the user message
  2. If exactly one pattern matches with high confidence → return immediately
  3. If zero matches, multiple matches, or low confidence → route to GPT-4o
  4. GPT-4o returns structured JSON with intent, confidence, entities, and optional clarification questions
"""

from __future__ import annotations

import json
import logging
import re
from typing import Dict, List, Optional, Tuple

from app.intent.entities import extract_all_entities
from app.intent.patterns import INTENT_PATTERNS, IntentPattern
from app.intent.prompts import SYSTEM_PROMPT, build_user_prompt
from app.llm.function_calling import call_chat_completion
from app.models import Entity, IntentResult, IntentType, PlanningStage

logger = logging.getLogger(__name__)


def _regex_match(user_message: str) -> Optional[Tuple[IntentPattern, float]]:
    """Try regex patterns against the user message.

    Returns the best-matching (pattern, confidence) or None if no clear match.
    Confidence is based on pattern priority and match specificity.
    """
    matches: List[Tuple[IntentPattern, float]] = []

    for pattern in INTENT_PATTERNS:
        if pattern.regex.search(user_message):
            # Higher priority (lower rank) → higher base confidence
            base_confidence = 1.0 - (pattern.priority - 1) * 0.08
            # Bonus for longer keyword matches (more specific intent)
            keyword_count = len(pattern.regex.pattern.split("|"))
            specificity_bonus = min(0.1, keyword_count * 0.02)
            confidence = min(1.0, base_confidence + specificity_bonus)
            matches.append((pattern, confidence))

    if not matches:
        return None

    # Sort by confidence descending
    matches.sort(key=lambda x: x[1], reverse=True)
    best = matches[0]

    # If only one match and confidence >= threshold, accept it
    if len(matches) == 1 and best[1] >= 0.7:
        return best

    # Multiple matches: if the gap between top and second is large enough,
    # still accept the top match
    if len(matches) >= 2 and best[1] - matches[1][1] >= 0.15:
        return best

    return None  # Ambiguous — let LLM decide


def classify_via_regex(user_message: str) -> Optional[IntentResult]:
    """Layer 1: Fast regex-based intent classification.

    Returns IntentResult if a clear match is found, None if ambiguous.
    """
    match = _regex_match(user_message)
    if match is None:
        return None

    pattern, confidence = match
    entities_dict = extract_all_entities(user_message)

    return IntentResult(
        intent=pattern.intent,
        confidence=round(confidence, 2),
        entities=Entity(**{k: v for k, v in entities_dict.items() if v is not None}),
    )


async def classify_via_llm(
    user_message: str,
    conversation_history: Optional[List[Dict[str, Any]]] = None,
) -> IntentResult:
    """Layer 2: GPT-4o Function Calling for ambiguous intent classification.

    Uses Chain-of-Thought prompting to reason through intent, extract entities,
    and generate clarification questions when needed.
    """
    prompt = build_user_prompt(user_message, conversation_history)

    response = await call_chat_completion(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=prompt,
        temperature=0.0,  # Deterministic for classification
        max_tokens=1000,
    )

    # Parse the JSON response from GPT-4o
    content = response.choices[0].message.content
    try:
        data = json.loads(content)
    except (json.JSONDecodeError, TypeError):
        logger.warning("GPT-4o did not return valid JSON for intent classification")
        # Fallback: treat as plan_trip with low confidence
        return IntentResult(
            intent=IntentType.PLAN_TRIP,
            confidence=0.3,
            entities={"raw_message": user_message},
        )

    # Map LLM intent string to enum
    intent_map = {v.value: v for v in IntentType}
    intent_str = data.get("intent", "plan_trip")
    intent = intent_map.get(intent_str, IntentType.PLAN_TRIP)

    confidence = data.get("confidence", 0.5)
    entities_raw = data.get("entities", {})
    clarification = data.get("clarification_questions")

    # Validate confidence is in range
    if not isinstance(confidence, (int, float)):
        confidence = 0.5
    confidence = float(max(0.0, min(1.0, confidence)))

    return IntentResult(
        intent=intent,
        confidence=round(confidence, 2),
        entities=entities_raw if entities_raw else {},
        clarification_questions=clarification,
    )


async def recognize_intent(
    user_message: str,
    conversation_history: Optional[List[Dict[str, Any]]] = None,
) -> IntentResult:
    """Main entry point: dual-layer intent recognition pipeline.

    1. Try regex fast path
    2. If ambiguous, fall back to GPT-4o
    3. Return structured IntentResult
    """
    # Layer 1: Regex
    regex_result = classify_via_regex(user_message)
    if regex_result is not None:
        logger.info(
            "Intent recognized via regex: %s (confidence=%.2f)",
            regex_result.intent.value,
            regex_result.confidence,
        )
        return regex_result

    # Layer 2: LLM fallback
    logger.info("Regex ambiguous, falling back to GPT-4o for intent classification")
    llm_result = await classify_via_llm(user_message, conversation_history)

    # If LLM also has low confidence, flag for clarification
    if llm_result.confidence < 0.5 and not llm_result.clarification_questions:
        llm_result.clarification_questions = [
            "请问您主要想做什么呢？我可以帮您：规划行程、推荐景点、查询天气、预订酒店、推荐美食、估算预算等。"
        ]

    return llm_result


def determine_planning_stage(
    intent: IntentResult,
    confidence: float,
    has_clarification: bool,
) -> PlanningStage:
    """Map intent classification result to a planning stage.

    Determines the next step in the planning pipeline based on what we know.
    """
    if has_clarification or confidence < 0.5:
        return PlanningStage.NEED_CLARIFICATION
    if intent.intent.value == "modify_plan":
        return PlanningStage.PLAN_MODIFYING
    if intent.intent.value in ("plan_trip", "recommend_attraction", "budget_calc"):
        return PlanningStage.INTENT_RECOGNIZED
    # Other intents (weather, hotel, transport, food) are handled directly
    return PlanningStage.INTENT_RECOGNIZED

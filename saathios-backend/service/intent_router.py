from enum import Enum
import logging
from clients.groq_client import groq_client

logger = logging.getLogger(__name__)


class Intent(str, Enum):
    KNOWLEDGE = "knowledge"
    PERFORMANCE = "performance"
    ONBOARDING = "onboarding"
    OFFBOARDING = "offboarding"
    RECRUITMENT = "recruitment"


# Define keywords as sets for O(1) lookup efficiency
_INTENT_KEYWORDS = {
    Intent.PERFORMANCE: {
        "promotion", "performance", "review", "skill gap",
        "goal", "skills", "strengths", "development", "appraisal", "rating"
    },
    Intent.ONBOARDING: {
        "onboarding", "new joiner", "joining", "orientation",
        "id card", "access card", "office access", "building access", "tasks",
        "welcome", "induction", "setup"
    },
    Intent.OFFBOARDING: {
        "offboarding", "exit", "resignation", "last working day",
        "knowledge transfer", "handover", "asset return", "access revoke", "exit clearance",
        "farewell", "separation"
    },
    Intent.RECRUITMENT: {
        "candidate", "resume", "interview", "hiring", "recruitment",
        "job", "application", "shortlist"
    }
}


def _match_keywords(query: str) -> tuple[Intent, float]:
    """Match query against keywords and return intent with confidence score."""
    q = query.lower().strip()
    
    # Count matches for each intent
    intent_matches = {}
    for intent, keywords in _INTENT_KEYWORDS.items():
        matches = sum(1 for keyword in keywords if keyword in q)
        if matches > 0:
            intent_matches[intent] = matches
    
    if not intent_matches:
        # No keywords matched
        logger.debug("No keywords matched, returning default with low confidence")
        return Intent.KNOWLEDGE, 0.0
    
    # Get intent with most matches
    best_intent = max(intent_matches, key=intent_matches.get)
    match_count = intent_matches[best_intent]
    
    # Confidence: more matches = higher confidence (capped at 0.8)
    confidence = min(0.8, 0.5 + (match_count * 0.15))
    
    logger.debug(f"Keyword match: {best_intent} with {match_count} matches, confidence={confidence:.2f}")
    return best_intent, confidence


def _classify_with_llm(query: str) -> Intent:
    """Use LLM for intent classification when keywords aren't confident."""
    
    prompt = f"""Classify this HR employee query into ONE of these intents:
- knowledge: General HR policies, benefits, payroll, leave, etc.
- performance: Performance reviews, promotion, skill gaps, goals
- onboarding: New employee setup, access, tasks, orientation
- offboarding: Exit process, knowledge transfer, asset return
- recruitment: Hiring, interviews, candidates

Query: {query}

Return ONLY the intent name (lowercase):"""
    
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=10
        )
        
        intent_str = response.choices[0].message.content.strip().lower()
        
        try:
            classified_intent = Intent(intent_str)
            logger.debug(f"LLM classified as: {classified_intent}")
            return classified_intent
        except ValueError:
            logger.warning(f"LLM returned invalid intent: {intent_str}, defaulting to KNOWLEDGE")
            return Intent.KNOWLEDGE
            
    except Exception as e:
        logger.error(f"LLM classification failed: {str(e)}, defaulting to KNOWLEDGE")
        return Intent.KNOWLEDGE


def route_intent(query: str, use_llm_fallback: bool = True) -> tuple[Intent, float]:
    """
    Route query to appropriate agent based on intent detection.
    
    Returns:
        tuple: (Intent, confidence_score)
    """
    
    # Security: Input validation
    if not query or not isinstance(query, str):
        logger.warning("Invalid query received in route_intent")
        return Intent.KNOWLEDGE, 0.0
    
    # Security: Length limit (prevent DoS)
    if len(query) > 5000:
        logger.warning(f"Query exceeds max length: {len(query)} chars")
        return Intent.KNOWLEDGE, 0.0
    
    # Try keyword matching first (fast, cheap)
    intent, confidence = _match_keywords(query)
    
    # If confidence is high, return early (avoid LLM cost)
    if confidence >= 0.8:
        logger.info(f"High confidence keyword match: {intent} (confidence={confidence:.2f})")
        return intent, confidence
    
    # Low confidence? Use LLM as refinement
    if use_llm_fallback and confidence < 0.5:
        logger.info(f"Low confidence ({confidence:.2f}), using LLM for classification")
        intent = _classify_with_llm(query)
        confidence = 0.9  # LLM is more reliable than keywords
    
    logger.info(f"Final intent: {intent} (confidence={confidence:.2f})")
    return intent, confidence
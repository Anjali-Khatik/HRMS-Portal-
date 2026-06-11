from enum import Enum

class Intent(str, Enum):
    KNOWLEDGE = "knowledge"
    PERFORMANCE = "performance"
    ONBOARDING = "onboarding"
    OFFBOARDING = "offboarding"
    RECRUITMENT = "recruitment"


def route_intent(query: str) -> Intent:

    q = query.lower()

    performance_keywords = [
        "promotion",
        "performance",
        "review",
        "skill gap",
        "goal",
        "skills",
        "stregths"
    ]

    onboarding_keywords = [
    "onboarding",
    "new joiner",
    "joining",
    "orientation",
    "id card",
    "access card",
    "office access",
    "building access",
    "tasks"
]

    offboarding_keywords = [
    "offboarding",
    "exit",
    "resignation",
    "last working day",
    "knowledge transfer",
    "handover",
    "asset return",
    "access revoke",
    "exit clearance"
]

    recruitment_keywords = [
        "candidate",
        "resume",
        "interview",
        "hiring"
    ]

    if any(k in q for k in performance_keywords):
        return Intent.PERFORMANCE

    if any(k in q for k in onboarding_keywords):
        return Intent.ONBOARDING

    if any(k in q for k in offboarding_keywords):
        return Intent.OFFBOARDING

    if any(k in q for k in recruitment_keywords):
        return Intent.RECRUITMENT

    return Intent.KNOWLEDGE
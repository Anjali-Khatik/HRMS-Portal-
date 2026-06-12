from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agents.knowledge_agent import KnowledgeAgent
from agents.performance_agent import PerformanceAgent
from agents.onboarding_agent import OnboardingAgent
from agents.offboarding_agent import OffboardingAgent
from agents.recruitment_agent import RecruitmentAgent
from service.intent_router import route_intent, Intent
from models.schema import ChatRequest
from clients.supabase_client import supabase

knowledge_agent = KnowledgeAgent()
offboarding_agent = OffboardingAgent()


# Create app
app = FastAPI(title="HR Copilot API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/chat")
def chat(request: ChatRequest):
    recruitment_agent = RecruitmentAgent(candidate_id=request.candidate_id, job_id=request.job_id)
    intent, confidence = route_intent(request.query)

    if intent == Intent.PERFORMANCE:
        if not request.employee_id:
            return {
                "agent": "performance",
                "answer": "Employee ID is required for performance requests."
            }
        performance_agent = PerformanceAgent(employee_id=request.employee_id)
        return performance_agent.handle(request.query)

    elif intent == Intent.ONBOARDING:
        if not request.employee_id:
            return {
                "agent": "onboarding",
                "answer": "Employee ID is required for onboarding requests."
            }
        onboarding_agent = OnboardingAgent(employee_id=request.employee_id)
        return onboarding_agent.handle(request.query)

    elif intent == Intent.OFFBOARDING:
        return offboarding_agent.handle(request.query)

    elif intent == Intent.RECRUITMENT:
        if not request.candidate_id or not request.job_id:
            return {
                "agent": "recruitment",
                "answer": "Candidate ID and job ID are required for recruitment requests."
            }
        return recruitment_agent.handle(request.query)

    return knowledge_agent.handle(request.query)

@app.get("/recruitment/candidates")
def get_candidates():

    response = (
        supabase.table("candidates")
        .select("*")
        .execute()
    )

    return response.data

@app.get("/recruitment/candidate/{candidate_id}")
def get_candidate_insights(candidate_id: str):
    recruitment_agent = RecruitmentAgent(candidate_id=candidate_id, job_id=None)
    result = recruitment_agent.get_candidate_insights(
        candidate_id
    )

    return result

@app.get("/dashboard")
def get_dashboard():

    candidates = (
        supabase.table("candidates")
        .select("*", count="exact")
        .execute()
    )

    onboarding = (
    supabase.table("employees")
    .select("*", count="exact")
    .eq("status", "ONBOARDING")
    .execute()
    )

    offboarding = (
    supabase.table("employees")
    .select("*", count="exact")
    .eq("status", "EXITING")
    .execute()
)

    reviews = (
        supabase.table("performance_reviews")
        .select("*")
        .execute()
    )

    promotion_ready = sum(
        1
        for r in reviews.data
        if r["promotion_readiness"] == "HIGH"
    )

    return {
        "candidate_count":
            candidates.count,

        "onboarding_count":
            onboarding.count,

        "offboarding_count":
            offboarding.count,

        "promotion_ready":
            promotion_ready
    }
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

@app.get("/performance/employees")
def get_employees():

    reviews = (
        supabase.table("performance_reviews")
        .select("employee_id")
        .execute()
    )

    reviewed_employee_ids = {
        review["employee_id"]
        for review in reviews.data
    }

    employees = (
        supabase.table("employees")
        .select("*")
        .execute()
    )

    result = []

    for employee in employees.data:

        # Only employees having reviews
        if employee["id"] not in reviewed_employee_ids:
            continue

        user = (
            supabase.table("users")
            .select("name,designation,role")
            .eq("id", employee["user_id"])
            .single()
            .execute()
        )

        if not user.data:
            continue

        # Only EMPLOYEE users
        if user.data["role"] != "EMPLOYEE":
            continue

        result.append({
            "id": employee["id"],
            "user_id": employee["user_id"],
            "name": user.data["name"],
            "designation": user.data["designation"],
            "role": employee["role"]
        })

    return result
@app.get("/performance/review/{employee_name}")
def get_performance_by_name(
    employee_name: str
):

    user = (
        supabase.table("users")
        .select("*")
        .ilike(
            "name",
            f"%{employee_name}%"
        )
        .limit(1)
        .execute()
    )

    if not user.data:
        return {
            "error": "Employee not found"
        }

    user_id = user.data[0]["id"]

    employee = (
        supabase.table("employees")
        .select("*")
        .eq("user_id", user_id)
        .limit(1)
        .execute()
    )

    if not employee.data:
        return {
            "error": "Employee record not found"
        }

    employee_id = employee.data[0]["id"]

    review = (
        supabase.table("performance_reviews")
        .select("*")
        .eq(
            "employee_id",
            employee_id
        )
        .order(
            "created_at",
            desc=True
        )
        .limit(1)
        .execute()
    )

    if not review.data:
        return {
            "error": "No review found"
        }

    return {
        "employee": {
            "id": employee_id,
            "name": user.data[0]["name"],
            "designation": user.data[0]["designation"],
            "role": employee.data[0]["role"]
        },
        "review": review.data[0]
    }

@app.get("/performance/dashboard")
def get_performance_dashboard():

    reviews = (
        supabase.table("performance_reviews")
        .select("*")
        .execute()
    )

    total_reviews = len(reviews.data)

    promotion_ready = sum(
        1
        for review in reviews.data
        if str(
            review.get(
                "promotion_readiness",
                ""
            )
        ).isdigit()
        and int(
            review["promotion_readiness"]
        ) >= 80
    )

    return {
        "employee_count":
        total_reviews,

        "promotion_ready":
        promotion_ready,

        "top_performers":
        5,

        "retention_risk":
        2
    }

@app.get("/onboarding/employees")
def get_onboarding_employees():

    tasks = (
        supabase.table("onboarding_tasks")
        .select("employee_id")
        .execute()
    )

    onboarding_employee_ids = {
        task["employee_id"]
        for task in tasks.data
    }

    employees = (
        supabase.table("employees")
        .select("*")
        .execute()
    )

    result = []

    for employee in employees.data:

        if employee["id"] not in onboarding_employee_ids:
            continue

        user = (
            supabase.table("users")
            .select("name,designation,role")
            .eq("id", employee["user_id"])
            .single()
            .execute()
        )

        if not user.data:
            continue

        if user.data["role"] != "EMPLOYEE":
            continue

        result.append({
            "id": employee["id"],
            "name": user.data["name"],
            "designation": user.data["designation"]
        })

    return result

@app.get("/onboarding/employee/{employee_id}")
def get_onboarding(employee_id: str):

    employee = (
        supabase.table("employees")
        .select("*")
        .eq("id", employee_id)
        .single()
        .execute()
    )

    tasks = (
        supabase.table("onboarding_tasks")
        .select("*")
        .eq("employee_id", employee_id)
        .execute()
    )

    return {
        "employee": employee.data,
        "tasks": tasks.data
    }

# ==========================
# OFFBOARDING EMPLOYEES
# ==========================

@app.get("/offboarding/employees")
def get_offboarding_employees():

    employees = (
        supabase.table("employees")
        .select("""
            id,
            status,
            user_id,
            users:user_id (
                name,
                email,
                designation
            )
        """)
        .execute()
    )

    return employees.data

# ==========================
# OFFBOARDING TASKS
# ==========================

@app.get("/offboarding/{employee_id}")
def get_offboarding(employee_id: str):

    tasks = (
        supabase.table("offboarding_tasks")
        .select("*")
        .eq("employee_id", employee_id)
        .order("created_at")
        .execute()
    )

    return tasks.data

@app.get("/offboarding/{employee_id}")
def get_offboarding(employee_id: str):

    tasks = (
        supabase.table("offboarding_tasks")
        .select("*")
        .eq("employee_id", employee_id)
        .execute()
    )

    return tasks.data
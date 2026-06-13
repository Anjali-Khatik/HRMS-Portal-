from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional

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

app = FastAPI(title="HR Copilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# HELPER: Enforce RBAC security validations based on request header
def get_authenticated_user(x_user_id: Optional[str] = Header(None)):
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Missing X-User-Id authentication header.")
    
    # Fetch the acting user's metadata profile
    user_res = supabase.table("users").select("id, name, role").eq("id", x_user_id).single().execute()
    if not user_res.data:
        raise HTTPException(status_code=403, detail="Invalid user profile reference code.")
    
    user_data = user_res.data
    
    # Fetch structural relationship information if they are mapped as an employee record
    emp_res = supabase.table("employees").select("id, status, manager_id").eq("user_id", x_user_id).execute()
    user_data["employee_id"] = emp_res.data[0]["id"] if emp_res.data else None
    user_data["employee_status"] = emp_res.data[0]["status"] if emp_res.data else None
    
    return user_data

@app.get("/system/users")
def get_all_system_users():
    # Fetch all real users from your database to populate the switcher dynamically
    response = (
        supabase.table("users")
        .select("id, name, role, designation")
        .order("name")
        .execute()
    )
    return response.data

@app.post("/chat")
def chat(request: ChatRequest, current_user: dict = Header(None)):
    # Legacy fall-through for chat operations
    recruitment_agent = RecruitmentAgent(candidate_id=request.candidate_id, job_id=request.job_id)
    intent, confidence = route_intent(request.query)

    if intent == Intent.PERFORMANCE:
        if not request.employee_id:
            return {"agent": "performance", "answer": "Employee ID is required for performance requests."}
        performance_agent = PerformanceAgent(employee_id=request.employee_id)
        return performance_agent.handle(request.query)

    elif intent == Intent.ONBOARDING:
        if not request.employee_id:
            return {"agent": "onboarding", "answer": "Employee ID is required for onboarding requests."}
        onboarding_agent = OnboardingAgent(employee_id=request.employee_id)
        return onboarding_agent.handle(request.query)

    elif intent == Intent.OFFBOARDING:
        return offboarding_agent.handle(request.query)

    elif intent == Intent.RECRUITMENT:
        if not request.candidate_id or not request.job_id:
            return {"agent": "recruitment", "answer": "Candidate ID and job ID are required requests."}
        return recruitment_agent.handle(request.query)

    return knowledge_agent.handle(request.query)


@app.get("/recruitment/candidates")
def get_candidates(x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    if user["role"] != "HR":
        raise HTTPException(status_code=403, detail="Access Denied: Only HR can view recruitment files.")
        
    response = supabase.table("candidates").select("*").execute()
    return response.data


@app.get("/recruitment/candidate/{candidate_id}")
def get_candidate_insights(candidate_id: str, x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    if user["role"] != "HR":
        raise HTTPException(status_code=403, detail="Access Denied: Unprivileged profile view request.")
        
    recruitment_agent = RecruitmentAgent(candidate_id=candidate_id, job_id=None)
    return recruitment_agent.get_candidate_insights(candidate_id)


@app.get("/performance/employees")
def get_employees(x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    # 1. Gather reviewed employee targets
    reviews = supabase.table("performance_reviews").select("employee_id").execute()
    reviewed_employee_ids = {review["employee_id"] for review in reviews.data}

    # 2. Scope basic employees table query structure
    query = supabase.table("employees").select("*")
    
    if user["role"] == "EMPLOYEE":
        if user["employee_status"] != "ACTIVE":
            raise HTTPException(status_code=403, detail="Your status does not permit Performance Hub access.")
        query = query.eq("id", user["employee_id"])
    elif user["role"] == "MANAGER":
        query = query.eq("manager_id", user["id"])
        
    employees = query.execute()
    result = []

    for employee in employees.data:
        if user["role"] in ["HR", "MANAGER"] and employee["id"] not in reviewed_employee_ids:
            continue

        user_info = supabase.table("users").select("name,designation,role").eq("id", employee["user_id"]).single().execute()
        if not user_info.data or user_info.data["role"] != "EMPLOYEE":
            continue

        result.append({
            "id": employee["id"],
            "user_id": employee["user_id"],
            "name": user_info.data["name"],
            "designation": user_info.data["designation"],
            "role": employee["role"]
        })
    return result

# Update inside main.py

@app.get("/performance/review/{employee_name}")
def get_performance_by_name(employee_name: str, x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    target_user = supabase.table("users").select("*").ilike("name", f"%{employee_name}%").limit(1).execute()
    if not target_user.data:
        return {"error": "Employee profile matching name entry not found"}

    target_user_id = target_user.data[0]["id"]
    employee = supabase.table("employees").select("*").eq("user_id", target_user_id).limit(1).execute()
    if not employee.data:
        return {"error": "Employee structural history record missing"}

    emp_rec = employee.data[0]
    
    # RBAC Validation Layer Check
    if user["role"] == "EMPLOYEE" and user["id"] != target_user_id:
        raise HTTPException(status_code=403, detail="Unauthorized target record view.")
    elif user["role"] == "MANAGER" and emp_rec["manager_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="This employee is not inside your team scope.")

    review = supabase.table("performance_reviews").select("*").eq("employee_id", emp_rec["id"]).order("created_at", desc=True).limit(1).execute()
    if not review.data:
        return {"error": "No processing cycle reviews found"}

    # 🧠 Run the data record through the AI Performance Agent
    performance_agent = PerformanceAgent(employee_id=emp_rec["id"])
    intelligence_payload = performance_agent.generate_reward_intelligence(review.data[0], target_user.data[0])

    return {
        "employee": {
            "id": emp_rec["id"],
            "name": target_user.data[0]["name"],
            "designation": target_user.data[0]["designation"],
            "role": emp_rec["role"]
        },
        "review": review.data[0],
        "intelligence": intelligence_payload
    }

@app.get("/onboarding/employees")
def get_onboarding_employees(x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    query = supabase.table("employees").select("*").eq("status", "ONBOARDING")
    if user["role"] == "EMPLOYEE":
        if user["employee_status"] != "ONBOARDING":
            raise HTTPException(status_code=403, detail="Access Denied: Not your active deployment scope.")
        query = query.eq("id", user["employee_id"])
    elif user["role"] == "MANAGER":
        query = query.eq("manager_id", user["id"])
        
    employees = query.execute()
    result = []

    for employee in employees.data:
        user_info = supabase.table("users").select("name,designation,role").eq("id", employee["user_id"]).single().execute()
        if not user_info.data or user_info.data["role"] != "EMPLOYEE":
            continue

        result.append({
            "id": employee["id"],
            "name": user_info.data["name"],
            "designation": user_info.data["designation"]
        })
    return result

@app.get("/onboarding/employee/{employee_id}")
def get_onboarding(employee_id: str, x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    employee = supabase.table("employees").select("*").eq("id", employee_id).single().execute()
    if not employee.data:
        raise HTTPException(status_code=404, detail="Employee mapping file missing.")
        
    # Security check validation logic parameters
    if user["role"] == "EMPLOYEE" and user["employee_id"] != employee_id:
        raise HTTPException(status_code=403, detail="Unauthorized metrics pull request.")
    elif user["role"] == "MANAGER" and employee.data["manager_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Target user does not report to you.")

    tasks = supabase.table("onboarding_tasks").select("*").eq("employee_id", employee_id).execute()
    return {"employee": employee.data, "tasks": tasks.data}


@app.get("/offboarding/employees")
def get_offboarding_employees(x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    query = supabase.table("employees").select("id, status, user_id, users:user_id (name, email, designation)").eq("status", "EXITING")
    
    if user["role"] == "EMPLOYEE":
        if user["employee_status"] != "EXITING":
            raise HTTPException(status_code=403, detail="Access Denied: Offboarding terminal inaccessible.")
        query = query.eq("id", user["employee_id"])
    elif user["role"] == "MANAGER":
        query = query.eq("manager_id", user["id"])
        
    employees = query.execute()
    return employees.data


@app.get("/offboarding/{employee_id}")
def get_offboarding(employee_id: str, x_user_id: Optional[str] = Header(None)):
    user = get_authenticated_user(x_user_id)
    
    employee = supabase.table("employees").select("id, manager_id").eq("id", employee_id).single().execute()
    if user["role"] == "EMPLOYEE" and user["employee_id"] != employee_id:
        raise HTTPException(status_code=403, detail="Unauthorized data access block request.")
    elif user["role"] == "MANAGER" and employee.data["manager_id"] != user["id"]:
        raise HTTPException(status_code=403, detail="Access Denied: Report alignment exception.")

    tasks = supabase.table("offboarding_tasks").select("*").eq("employee_id", employee_id).order("created_at").execute()
    return tasks.data
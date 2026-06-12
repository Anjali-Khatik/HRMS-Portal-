from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class OnboardingAgent(BaseAgent):

    def __init__(self, employee_id: str | None = None):
        """Initialize with optional employee context."""
        if employee_id is not None and (not isinstance(employee_id, str) or not employee_id.strip()):
            raise ValueError("Invalid employee_id: must be a non-empty string")
        self.employee_id = employee_id

    def get_tasks(self):
        """Fetch onboarding tasks for the employee."""
        response = (
            supabase.table("onboarding_tasks")
            .select("*")
            .eq("employee_id", self.employee_id)
            .execute()
        )
        return response.data

    def get_access_for_role(self, role: str):
        """Fetch access permissions from database based on role."""
        try:
            response = (
                supabase.table("role_access_matrix")
                .select("*")
                .eq("role", role)
                .execute()
            )
            if response.data:
                return response.data[0].get("tools", [])
        except Exception:
            pass
        return []

    def get_employee_role(self):
        """Fetch employee role from employees table."""
        try:
            response = (
                supabase.table("employees")
                .select("role")
                .eq("id", self.employee_id)
                .single()
                .execute()
            )
            return response.data.get("role")
        except Exception:
            return None

    def determine_mode(self, query: str) -> str:
        """Determine user intent from query. Token-optimized with dict-based matching."""
        q = query.lower()
        
        mode_keywords = {
            "progress": ["pending", "progress", "status"],
            "plan": ["plan", "30-60-90"],
            "access": ["access", "tools", "permissions"],
            "workplace_access": ["id card", "access card", "office access", "building access"],
            "risk": ["risk", "delay"]
        }
        
        for mode, keywords in mode_keywords.items():
            if any(kw in q for kw in keywords):
                return mode
        
        return "progress"

    def build_task_summary(self, tasks: list) -> dict:
        """Build task summary grouped by status. Token-optimized."""
        summary = {"completed": [], "in_progress": [], "pending": []}
        
        for task in tasks:
            status = task.get("status", "").upper()
            name = task.get("task_name", "")
            
            if status == "COMPLETED":
                summary["completed"].append(name)
            elif status == "IN_PROGRESS":
                summary["in_progress"].append(name)
            else:
                summary["pending"].append(name)
        
        return summary

    def calculate_risk(self, tasks: list) -> str:
        """Calculate onboarding risk score."""
        score = sum(
            20 if task.get("status") != "COMPLETED" else (10 if task.get("status") == "IN_PROGRESS" else 0)
            for task in tasks
        )
        return "LOW" if score <= 20 else ("MEDIUM" if score <= 50 else "HIGH")

    def generate_plan(self, query: str) -> str:
        """Generate personalized onboarding plan. Token-optimized prompt."""
        prompt = f"""Create a concise onboarding plan with Day 1, Week 1, and Month 1 activities.
Employee context: {query}
Keep it practical and actionable."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=500
        )
        
        return response.choices[0].message.content

    def _format_tasks(self, tasks: list, icon: str = "•") -> str:
        """Helper to format task lists."""
        return "\n".join(f"{icon} {task}" for task in tasks) if tasks else "None"

    def handle(self, query: str, employee_id: str | None = None) -> dict:
        """Handle onboarding queries with dynamic access control."""

        if not query or not isinstance(query, str):
            return {
                "agent": "onboarding",
                "answer": "I'd be happy to help with your onboarding! Ask about progress, access, or plans."
            }

        # ✅ Set employee_id if passed
        if employee_id is not None:
            self.employee_id = employee_id

        if not self.employee_id:
            return {
                "agent": "onboarding",
                "answer": "Employee ID is required for onboarding requests."
            }

        mode = self.determine_mode(query)
        tasks = self.get_tasks()

        if not tasks:
            return {
                "agent": "onboarding",
                "mode": mode,
                "answer": "Welcome! I don't see any onboarding tasks yet. Let's get you started!"
            }

        summary = self.build_task_summary(tasks)

        # ✅ ---------- PROGRESS ----------
        if mode == "progress":
            answer = f"""Here's your onboarding progress:

    ✅ Completed:
    {self._format_tasks(summary['completed'], '✓')}

    🔄 In Progress:
    {self._format_tasks(summary['in_progress'], '•')}

    ⏳ Pending:
    {self._format_tasks(summary['pending'], '○')}

    You're doing great—keep going!"""

        # ✅ ---------- ACCESS (NEW DYNAMIC LOGIC) ----------
        elif mode == "access":
            role = self.get_employee_role()

            if not role:
                return {
                    "agent": "onboarding",
                    "mode": mode,
                    "answer": "I couldn't determine your role yet. Please contact HR for access setup."
                }

            tools = self.get_access_for_role(role)

            if tools:
                tool_list = "\n".join(f"• {tool}" for tool in tools)

                answer = f"""🔐 Your access setup ({role}):

    ✅ Assigned Tools:
    {tool_list}

    ⏳ Pending Access:
    • Based on your onboarding tasks

    If anything is missing, raise a request with your manager."""
            else:
                answer = f"""No access configuration found for role: {role}

    Please contact IT/HR for setup."""

        # ✅ ---------- WORKPLACE ACCESS ----------
        elif mode == "workplace_access":
            answer = f"""🏢 Office access status:

    ✅ Completed:
    {self._format_tasks(summary['completed'], '✓')}

    ⏳ Pending:
    {self._format_tasks(summary['pending'], '○')}

    Complete pending steps to unlock full office access."""

        # ✅ ---------- RISK ----------
        elif mode == "risk":
            risk = self.calculate_risk(tasks)
            risk_emoji = "🟢" if risk == "LOW" else ("🟡" if risk == "MEDIUM" else "🔴")

            answer = f"""{risk_emoji} Onboarding Risk: {risk}

    Progress:
    • {len(summary['completed'])} completed
    • {len(summary['in_progress'])} in progress
    • {len(summary['pending'])} pending

    {"You're on track!" if risk == "LOW" else "Let's focus on pending items."}"""

        # ✅ ---------- PLAN ----------
        elif mode == "plan":
            answer = self.generate_plan(query)

        # ✅ ---------- DEFAULT ----------
        else:
            answer = "I can help with onboarding progress, access, risks, or plans. What would you like?"

        return {
            "agent": "onboarding",
            "mode": mode,
            "answer": answer
        }

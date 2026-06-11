from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class OnboardingAgent(BaseAgent):

    # Amit Verma (ONBOARDING employee)
    DEMO_EMPLOYEE_ID = "dcac4c60-1a0b-4c35-b071-d7d28bcac016"

    ACCESS_MATRIX = {
        "Software Engineer": [
            "GitHub",
            "Jira",
            "Slack",
            "AWS Read Access"
        ],
        "HR": [
            "HRMS",
            "Payroll System",
            "Slack"
        ],
        "Sales": [
            "CRM",
            "Slack",
            "Email"
        ]
    }

    def get_tasks(self):

        response = (
            supabase.table("onboarding_tasks")
            .select("*")
            .eq("employee_id", self.DEMO_EMPLOYEE_ID)
            .execute()
        )

        return response.data

    def determine_mode(self, query):

        q = query.lower()

        if any(word in q for word in [
            "pending",
            "progress",
            "status",
            "onboarding status"
        ]):
            return "progress"

        elif any(word in q for word in [
            "plan",
            "onboarding plan",
            "30-60-90"
        ]):
            return "plan"

        elif any(word in q for word in [
            "access",
            "tools",
            "permissions"
        ]):
            return "access"

        elif any(word in q for word in [
            "id card",
            "access card",
            "office access",
            "building access"
        ]):
            return "workplace_access"

        elif any(word in q for word in [
            "risk",
            "delay",
            "onboarding risk"
        ]):
            return "risk"

        return "progress"

    def build_task_summary(self, tasks):

        completed = []
        in_progress = []
        pending = []

        for task in tasks:

            status = task["status"]

            if status == "COMPLETED":
                completed.append(task["task_name"])

            elif status == "IN_PROGRESS":
                in_progress.append(task["task_name"])

            else:
                pending.append(task["task_name"])

        return {
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending
        }

    def calculate_risk(self, tasks):

        score = 0

        for task in tasks:

            if task["status"] == "IN_PROGRESS":
                score += 10

            elif task["status"] != "COMPLETED":
                score += 20

        if score <= 20:
            return "LOW"

        elif score <= 50:
            return "MEDIUM"

        return "HIGH"

    def generate_plan(self, query):

        prompt = f"""
You are an AI Onboarding Concierge.

Generate a personalized onboarding plan.

Include:

1. Day 1 Activities
2. Week 1 Activities
3. Month 1 Activities

Employee Query:

{query}

Keep the response practical and concise.
"""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3
        )

        return response.choices[0].message.content

    def handle(self, query: str):

        mode = self.determine_mode(query)

        tasks = self.get_tasks()

        if not tasks:
            return {
                "agent": "onboarding",
                "answer": "No onboarding tasks found."
            }

        summary = self.build_task_summary(tasks)

        if mode == "progress":

            answer = f"""
Completed:
{chr(10).join(['✓ ' + x for x in summary['completed']])}

In Progress:
{chr(10).join(['• ' + x for x in summary['in_progress']])}

Pending:
{chr(10).join(['• ' + x for x in summary['pending']])}
"""

        elif mode == "access":

            answer = """
Recommended Access:

• GitHub
• Jira
• Slack
• AWS Read Access

Approval Required:
• Production Access
"""

        elif mode == "workplace_access":

            pending_items = []

            for task in summary["pending"]:
                pending_items.append(task)

            answer = f"""
Office Access Status: PARTIALLY READY

Completed:
{chr(10).join(['✓ ' + x for x in summary['completed']])}

Pending:
{chr(10).join(['• ' + x for x in pending_items])}

Recommendation:
Complete pending onboarding tasks before office access is fully enabled.
"""

        elif mode == "risk":

            risk = self.calculate_risk(tasks)

            answer = f"""
Onboarding Risk Assessment

Risk Level: {risk}

Completed Tasks: {len(summary['completed'])}
In Progress Tasks: {len(summary['in_progress'])}
Pending Tasks: {len(summary['pending'])}

Recommendation:
Prioritize pending onboarding tasks to reduce onboarding delays.
"""

        elif mode == "plan":

            answer = self.generate_plan(query)

        else:

            answer = "Unable to determine onboarding request."

        return {
            "agent": "onboarding",
            "mode": mode,
            "answer": answer
        }
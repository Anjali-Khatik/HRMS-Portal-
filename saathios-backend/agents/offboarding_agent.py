from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class OffboardingAgent(BaseAgent):

    DEMO_EMPLOYEE_ID = "95816c39-1501-429f-84d0-e27a8a0c91a9"

    def get_tasks(self):

        response = (
            supabase.table("offboarding_tasks")
            .select("*")
            .eq("employee_id", self.DEMO_EMPLOYEE_ID)
            .execute()
        )

        return response.data

    def determine_mode(self, query):

        q = query.lower()

        if any(word in q for word in [
            "knowledge transfer",
            "kt",
            "handover"
        ]):
            return "knowledge_transfer"

        elif any(word in q for word in [
            "asset",
            "return laptop",
            "return id",
            "return card"
        ]):
            return "asset_recovery"

        elif any(word in q for word in [
            "access revoke",
            "revoke",
            "remove access",
            "disable access"
        ]):
            return "access_revocation"

        elif any(word in q for word in [
            "risk",
            "clearance",
            "exit risk"
        ]):
            return "risk"

        return "exit_concierge"

    def build_summary(self, tasks):

        completed = []
        in_progress = []
        pending = []

        for task in tasks:

            if task["status"] == "COMPLETED":
                completed.append(task["task_name"])

            elif task["status"] == "IN_PROGRESS":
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
                score += 15

            elif task["status"] == "PENDING":
                score += 30

        if score <= 20:
            return "LOW"

        elif score <= 60:
            return "MEDIUM"

        return "HIGH"

    def generate_kt_plan(self):

        prompt = """
You are an AI Knowledge Transfer Assistant.

Generate a professional knowledge transfer checklist for a software engineer leaving the company.

Include:

1. Active projects
2. System ownership
3. Documentation
4. Pending tasks
5. Key stakeholders
6. Production responsibilities

Keep it concise.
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

        tasks = self.get_tasks()

        if not tasks:
            return {
                "agent": "offboarding",
                "answer": "No offboarding tasks found."
            }

        mode = self.determine_mode(query)

        summary = self.build_summary(tasks)

        if mode == "exit_concierge":

            answer = f"""
Before your last working day:

Completed:
{chr(10).join(['✓ ' + x for x in summary['completed']])}

In Progress:
{chr(10).join(['• ' + x for x in summary['in_progress']])}

Pending:
{chr(10).join(['• ' + x for x in summary['pending']])}

Please complete all pending activities before final clearance.
"""

        elif mode == "knowledge_transfer":

            answer = self.generate_kt_plan()

        elif mode == "asset_recovery":

            asset_tasks = [
                t["task_name"]
                for t in tasks
                if t["category"] == "ASSET"
            ]

            answer = f"""
Assets to Return:

{chr(10).join(['• ' + x for x in asset_tasks])}

Please return all company assets before your final working day.
"""

        elif mode == "access_revocation":

            answer = """
Recommended Access Revocation:

Immediately Revoke:
• GitHub
• Jira
• Slack
• AWS Access
• VPN Access

Manager Review Required:
• Production Access
• Database Access

Ensure revocation occurs on the employee's last working day.
"""

        elif mode == "risk":

            risk = self.calculate_risk(tasks)

            answer = f"""
Exit Risk Assessment

Risk Level: {risk}

Completed Tasks: {len(summary['completed'])}
In Progress Tasks: {len(summary['in_progress'])}
Pending Tasks: {len(summary['pending'])}

Recommendations:

• Complete knowledge transfer
• Return all assets
• Finish remaining clearance activities

Final clearance should not proceed until all critical tasks are completed.
"""

        else:

            answer = "Unable to process offboarding request."

        return {
            "agent": "offboarding",
            "mode": mode,
            "answer": answer
        }
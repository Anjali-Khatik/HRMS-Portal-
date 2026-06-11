from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class PerformanceAgent(BaseAgent):

    # Demo Employee (Anjali)
    DEMO_EMPLOYEE_ID = "9de005b3-520f-4cd9-9e35-1bc4be0162b4"

    def get_latest_review(self):

        response = (
            supabase.table("performance_reviews")
            .select("*")
            .eq("employee_id", self.DEMO_EMPLOYEE_ID)
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def build_performance_context(self, review):

        return f"""
Review Cycle:
{review.get('review_cycle', '')}

Feedback:
{review.get('feedback', '')}

Goals:
{review.get('goals', '')}

Generated Review:
{review.get('generated_review', '')}

Promotion Readiness:
{review.get('promotion_readiness', '')}

Skill Gap Analysis:
{review.get('skill_gap_analysis', '')}
"""

    def determine_mode(self, query):

        q = query.lower()

        if any(word in q for word in [
            "promotion",
            "promotion ready",
            "promotion readiness"
        ]):
            return "promotion"

        elif any(word in q for word in [
            "strength",
            "strengths",
            "best at"
        ]):
            return "strength"

        elif any(word in q for word in [
            "skill",
            "improve",
            "gap",
            "learn"
        ]):
            return "skill_gap"

        elif any(word in q for word in [
            "goal",
            "quarter",
            "objective"
        ]):
            return "goals"

        return "general"

    def build_prompt(self, mode, context, query):

        if mode == "promotion":

            instruction = """
Generate:

1. Promotion Readiness Score (0-100)
2. Promotion Assessment
3. Key Strengths
4. Missing Areas
5. Recommended Actions

Be specific.
"""

        elif mode == "strength":

            instruction = """
Generate:

1. Top Strengths
2. Supporting Evidence
3. How These Strengths Can Be Leveraged

Be concise.
"""

        elif mode == "skill_gap":

            instruction = """
Generate:

1. Skill Gap Analysis
2. Missing Skills
3. Learning Recommendations
4. Career Impact

Be specific.
"""

        elif mode == "goals":

            instruction = """
Generate:

1. Recommended Goals For Next Quarter
2. Technical Goals
3. Leadership Goals
4. Growth Recommendations
"""

        else:

            instruction = """
Generate:

1. Promotion Readiness Score
2. Performance Summary
3. Strengths
4. Skill Gaps
5. Recommended Goals
6. Career Growth Suggestions
"""

        return f"""
You are SaathiOS Performance Copilot.

You are helping an employee understand
their performance and growth opportunities.

Use ONLY the provided review information.

Do not invent facts.

{instruction}

PERFORMANCE DATA:

{context}

EMPLOYEE QUESTION:

{query}
"""

    def handle(self, query: str):

        review = self.get_latest_review()

        if not review:

            return {
                "agent": "performance",
                "answer": "No performance review found."
            }

        context = self.build_performance_context(review)

        mode = self.determine_mode(query)

        prompt = self.build_prompt(
            mode,
            context,
            query
        )

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": """
You are an expert Performance Management AI Copilot.

Your job is to provide:
- Promotion insights
- Goal recommendations
- Skill gap analysis
- Career coaching

Only use provided data.
"""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2
        )

        return {
            "agent": "performance",
            "mode": mode,
            "review_cycle": review["review_cycle"],
            "promotion_readiness": review["promotion_readiness"],
            "skill_gap_analysis": review["skill_gap_analysis"],
            "answer": response.choices[0].message.content
        }
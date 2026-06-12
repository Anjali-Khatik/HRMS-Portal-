from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class PerformanceAgent(BaseAgent):

    def __init__(self, employee_id: str | None = None):
        """Initialize with optional employee context."""
        if employee_id is not None and (not isinstance(employee_id, str) or not employee_id.strip()):
            raise ValueError("Invalid employee_id: must be a non-empty string")
        self.employee_id = employee_id

    def get_latest_review(self):
        """Fetch latest performance review for the employee."""
        response = (
            supabase.table("performance_reviews")
            .select("*")
            .eq("employee_id", self.employee_id)
            .order("created_at", desc=True)
            .limit(1)
            .execute()
        )
        return response.data[0] if response.data else None

    def build_performance_context(self, review: dict) -> str:
        """Build concise performance context."""
        return f"""Review Cycle: {review.get('review_cycle', '')}
Feedback: {review.get('feedback', '')}
Goals: {review.get('goals', '')}
Review: {review.get('generated_review', '')}
Promotion Readiness: {review.get('promotion_readiness', '')}
Skill Gaps: {review.get('skill_gap_analysis', '')}"""

    def determine_mode(self, query: str) -> str:
        """Determine user intent. Token-optimized."""
        q = query.lower()
        
        mode_keywords = {
            "promotion": ["promotion", "promotion ready", "promotion readiness"],
            "strength": ["strength", "strengths", "best at"],
            "skill_gap": ["skill", "improve", "gap", "learn"],
            "goals": ["goal", "quarter", "objective"]
        }
        
        for mode, keywords in mode_keywords.items():
            if any(kw in q for kw in keywords):
                return mode
        
        return "general"

    def build_prompt(self, mode: str, context: str, query: str) -> str:
        """Build token-optimized prompt. """
        instructions = {
            "promotion": "Score (0-100), assessment, strengths, gaps, actions",
            "strength": "Top strengths with evidence and leverage opportunities",
            "skill_gap": "Skill gaps, missing skills, learning path, career impact",
            "goals": "Recommended goals for next quarter: technical and leadership",
            "general": "Readiness score, summary, strengths, gaps, goals"
        }
        
        instruction = instructions.get(mode, instructions["general"])
        
        return f"""Analyze and provide: {instruction}

Data:
{context}

Question: {query}

Be concise and use only provided data."""

    def handle(self, query: str, employee_id: str | None = None) -> dict:
        """Handle performance queries with AI-native responses."""
        if not query or not isinstance(query, str):
            return {
                "agent": "performance",
                "answer": "I'm here to help you grow! Ask me about your promotion readiness, strengths, skill gaps, or goals for the next quarter."
            }

        if employee_id is not None:
            self.employee_id = employee_id

        if not self.employee_id:
            return {
                "agent": "performance",
                "answer": "Employee ID is required for performance requests."
            }

        review = self.get_latest_review()

        if not review:
            return {
                "agent": "performance",
                "mode": "general",
                "answer": "📋 I don't see a recent performance review yet. Once your review is available, I can help you with insights on promotion readiness, strengths, skill development, and career goals."
            }

        context = self.build_performance_context(review)
        mode = self.determine_mode(query)
        prompt = self.build_prompt(mode, context, query)

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=600
        )

        answer = response.choices[0].message.content
        
        # Add personalized encouragement based on mode
        if mode == "promotion":
            answer += "\n\n💡 Focus on these areas to strengthen your promotion readiness!"
        elif mode == "strength":
            answer += "\n\n✨ These strengths are your competitive advantage—keep leveraging them!"
        elif mode == "skill_gap":
            answer += "\n\n🚀 Investing in these skills will accelerate your career growth!"
        elif mode == "goals":
            answer += "\n\n📈 These goals will set you up for success this quarter!"

        return {
            "agent": "performance",
            "mode": mode,
            "review_cycle": review.get("review_cycle"),
            "promotion_readiness": review.get("promotion_readiness"),
            "skill_gap_analysis": review.get("skill_gap_analysis"),
            "answer": answer
        }
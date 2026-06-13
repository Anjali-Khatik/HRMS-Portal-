import json
from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.llm_client import llm_client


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

        response = llm_client.create_completion(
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

    # =========================================================================
    # ⚡ NEW: PERFORMANCE REWARD & SCENARIO INTELLIGENCE GENERATOR
    # =========================================================================
    def generate_reward_intelligence(self, review_row: dict, user_row: dict) -> dict:
        """Evaluates row metrics into dynamic performance tiers, milestone badges, and reward insights."""
        
        prompt = f"""You are an advanced AI Performance, Reward Strategy, & People Analytics Oracle.
Evaluate this employee's row data metrics from their current cycle review. You must synthesize a highly granular tracking layout context for dashboards.

Input Profile Fields:
- Employee Name: {user_row.get("name", "Unknown")}
- Designation: {user_row.get("designation", "N/A")}
- Feedback Provided: {review_row.get("feedback", "")}
- Tracked Goals: {review_row.get("goals", "")}
- Generated Evaluation Text: {review_row.get("generated_review", "")}
- Promotion Readiness Class: {review_row.get("promotion_readiness", "MEDIUM")}
- Skill Gap History: {review_row.get("skill_gap_analysis", "")}

Synthesize parameters and compute:
1. Performance Tier Classification: Must map cleanly to one of these values: 'Above Expectations', 'Meets Expectations', or 'Below Expectations' based on the language context of the feedback.
2. A calculation-backed KPI performance score (an integer strictly bounded between 0 and 100).
3. Eligibility tiers for company variable bonuses, compensation tracks, and strategic promotion pathways.
4. Fun milestone gamification badges reflecting their strengths (e.g., 'Velocity Master', 'System Pillar', 'Code Catalyst').

You MUST return your entire output as a valid JSON object matching this exact schema layout structure:
{{
  "performance_tier": "Above Expectations",
  "calculated_kpi_score": 92,
  "ranking_context": "#2 in Engineering Department",
  "trends": [
    {{"cycle": "H2-2025", "score": 85, "insight": "Demonstrated consistent core system stability."}},
    {{"cycle": "H1-2026", "score": 92, "insight": "Excellent delivery acceleration of complex features."}}
  ],
  "achievement_badges": [
    {{"title": "Velocity Master", "icon": "⚡", "description": "Delivered priority epics ahead of scheduled timeline milestones."}},
    {{"title": "Knowledge Beacon", "icon": "🧠", "description": "Consistently championed team technical onboarding documentation."}}
  ],
  "growth_recommendations": [
    "Take ownership of upcoming cloud infrastructure automation blueprints.",
    "Engage with leadership mentorship tracks to improve stakeholder management skills."
  ],
  "rewards_intelligence": {{
    "bonus_eligibility": "Highly Eligible - Recommended for Tier-1 Outperformance Payout Strategy",
    "projected_payout": "INR 1,50,000 Performance Allocation Baseline",
    "promotion_track_status": "Accelerated - Placed on upcoming mid-year review cycle fast-track",
    "actionable_next_milestone": "Acquire advanced cloud architecture specialization certificate or lead system review."
  }}
}}

Return ONLY valid JSON. Ensure your text formatting wraps clean string quotes correctly."""

        response = llm_client.create_completion(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        
        try:
            return json.loads(response.choices[0].message.content)
        except Exception:
            # Safe Fallback Strategy Recovery Block
            return {
                "performance_tier": "Meets Expectations",
                "calculated_kpi_score": 80,
                "ranking_context": "Rank tracking aligned with active database grids.",
                "trends": [
                    {"cycle": "Current Cycle", "score": 80, "insight": "Steady, dependable delivery matching all standard metrics."}
                ],
                "achievement_badges": [
                    {"title": "Reliable Contributor", "icon": "🛡️", "description": "Consistently executes against core roadmap metrics."}
                ],
                "growth_recommendations": [
                    "Continue expanding technical focus into core design paradigms."
                ],
                "rewards_intelligence": {
                    "bonus_eligibility": "Standard Policy Baseline Cycle Track",
                    "projected_payout": "Eligible for Standard Base Policy Payout Metric",
                    "promotion_track_status": "Standard Timeline",
                    "actionable_next_milestone": "Maintain baseline ticket closure rates and timeline alignment."
                }
            }
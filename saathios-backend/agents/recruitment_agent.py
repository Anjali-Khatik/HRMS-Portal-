import json
from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class RecruitmentAgent(BaseAgent):

    def __init__(self, candidate_id: str | None = None, job_id: str | None = None):
        """Initialize with optional recruitment context. SECURITY: No hardcoded IDs."""
        if candidate_id is not None and not isinstance(candidate_id, str):
            raise ValueError("Invalid candidate_id: must be a string")
        if job_id is not None and not isinstance(job_id, str):
            raise ValueError("Invalid job_id: must be a string")
        self.candidate_id = candidate_id
        self.job_id = job_id

    def get_candidate(self, candidate_id: str = None):
        """Fetch candidate by ID. Accepts explicit ID or uses instance ID."""
        cid = candidate_id or self.candidate_id
        if not cid:
            return None
        
        response = (
            supabase.table("candidates")
            .select("*")
            .eq("id", cid)
            .single()
            .execute()
        )
        return response.data if response.data else None
    
    def get_job(self, job_id: str = None):
        """Fetch job by ID. Accepts explicit ID or uses instance ID."""
        jid = job_id or self.job_id
        if not jid:
            return None
        
        response = (
            supabase.table("job_requisitions")
            .select("*")
            .eq("id", jid)
            .single()
            .execute()
        )
        return response.data if response.data else None
    
    def determine_mode(self, query: str) -> str:
        """Determine recruitment task from query. Token-optimized."""
        q = query.lower()
        
        mode_keywords = {
            "jd_generator": ["job description", "jd", "generate jd"],
            "screening": ["screen", "resume", "candidate fit"],
            "ranking": ["rank", "ranking"],
            "interview_questions": ["interview questions", "questions"],
            "hiring_recommendation": ["hire", "recommendation", "should we hire"]
        }
        
        for mode, keywords in mode_keywords.items():
            if any(kw in q for kw in keywords):
                return mode
        
        return "screening"
    
    def generate_jd(self, query: str) -> str:
        """Generate job description. """
        prompt = f"""Generate professional JD for: {query}
Include: responsibilities, required/preferred skills, experience, benefits.
Be concise."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=600
        )
        return response.choices[0].message.content
    
    def screen_candidate(self, candidate: dict, job: dict) -> str:
        """Screen candidate against job. """
        if not candidate or not job:
            return "Unable to screen: missing candidate or job data"
        
        prompt = f"""Screen candidate for JD.
JD: {job.get('generated_jd', '')}
Resume: {candidate.get('resume_text', '')}
Experience: {candidate.get('experience_years', 0)} years
Provide: match score (0-100), strengths, missing skills, recommendation.
Be concise."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=500
        )
        return response.choices[0].message.content
    
    def generate_interview_questions(self, candidate: dict, job: dict) -> str:
        """Generate interview questions."""
        if not candidate or not job:
            return "Unable to generate: missing candidate or job data"
        
        prompt = f"""Generate interview questions for this role.
JD: {job.get('generated_jd', '')}
Candidate: {candidate.get('resume_text', '')}
Include: technical, system design, behavioral questions.
Be specific."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=500
        )
        return response.choices[0].message.content
    
    def hiring_recommendation(self, candidate: dict, job: dict) -> str:
        """Generate hiring recommendation."""
        if not candidate or not job:
            return "Unable to recommend: missing candidate or job data"
        
        prompt = f"""Hiring recommendation for this candidate.
JD: {job.get('generated_jd', '')}
Candidate: {candidate.get('resume_text', '')}
Experience: {candidate.get('experience_years', 0)} years
Provide: hire/no-hire, confidence, strengths, concerns, recommendation.
Be clear."""

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=500
        )
        return response.choices[0].message.content
    
    def rank_candidates(self, job_id: str = None) -> list:
        jid = job_id or self.job_id

        # Fetch job details
        job = (
            supabase.table("jobs")
            .select("*")
            .eq("id", jid)
            .single()
            .execute()
        ).data

        if not job:
            return []

        required_skills = [s.lower() for s in job.get("required_skills", [])]
        preferred_skills = [s.lower() for s in job.get("preferred_skills", [])]

        # Fetch candidates
        candidates = (
            supabase.table("candidates")
            .select("*")
            .execute()
        ).data

        rankings = []

        for c in candidates:
            score = 0
            resume_text = (c.get("resume_text") or "").lower()

            # ✅ Required skills (higher weight)
            for skill in required_skills:
                if skill in resume_text:
                    score += 20

            # ✅ Preferred skills (lower weight)
            for skill in preferred_skills:
                if skill in resume_text:
                    score += 10

            # ✅ Experience scoring
            score += min(c.get("experience_years", 0) * 2, 20)

            rankings.append({
                "name": c.get("name", "Unknown"),
                "score": score,
                "experience": c.get("experience_years", 0)
            })

        rankings.sort(key=lambda x: x["score"], reverse=True)
        return rankings
    
    def handle(self, query: str, candidate_id: str | None = None, job_id: str | None = None) -> dict:
        """Handle recruitment queries with AI-native responses."""
        if not query or not isinstance(query, str):
            return {
                "agent": "recruitment",
                "answer": "👋 I can help with hiring! Ask me about job descriptions, candidate screening, interview questions, or hiring recommendations."
            }

        if candidate_id is not None:
            self.candidate_id = candidate_id
        if job_id is not None:
            self.job_id = job_id

        if not self.candidate_id or not self.job_id:
            return {
                "agent": "recruitment",
                "answer": "Candidate ID and job ID are required for recruitment requests."
            }
        
        mode = self.determine_mode(query)
        candidate = self.get_candidate(self.candidate_id)
        job = self.get_job(self.job_id)

        if mode == "jd_generator":
            answer = self.generate_jd(query)
            answer += "\n\n📋 Ready to use this for recruitment!"

        elif mode == "screening":
            if not candidate or not job:
                answer = "⚠️ Need candidate and job data to screen. Please provide candidate and job IDs."
            else:
                answer = self.screen_candidate(candidate, job)
                answer += "\n\n✅ Screening complete! Review the scores to decide next steps."

        elif mode == "interview_questions":
            if not candidate or not job:
                answer = "⚠️ Need candidate and job data to generate questions."
            else:
                answer = self.generate_interview_questions(candidate, job)
                answer += "\n\n🎤 Use these questions to assess fit and technical depth!"

        elif mode == "hiring_recommendation":
            if not candidate or not job:
                answer = "⚠️ Need candidate and job data for recommendation."
            else:
                answer = self.hiring_recommendation(candidate, job)
                answer += "\n\n🎯 Final decision: Review strengths and concerns carefully!"

        elif mode == "ranking":
            rankings = self.rank_candidates()
            
            if not rankings:
                answer = "📊 No candidates found to rank."
            else:
                answer = "🏆 Candidate Rankings by Match\n\n"
                for idx, cand in enumerate(rankings, start=1):
                    answer += f"{idx}. {cand['name']} - Score: {cand['score']} ({cand['experience']} yrs)\n"
                answer += "\n💡 Top candidates should be prioritized for interviews!"

        else:
            answer = "I didn't understand that request. Try asking about job descriptions, screening, interview questions, or rankings."

        return {
            "agent": "recruitment",
            "mode": mode,
            "answer": answer
        }

    def get_matching_job(self, role: str):
        """Find the closest matching job using AI."""

        jobs_response = (
            supabase.table("job_requisitions")
            .select("*")
            .execute()
        )

        jobs = jobs_response.data

        if not jobs:
            return None

        job_titles = [
            job.get("title", "")
            for job in jobs
        ]

        prompt = f"""
    You are an HR recruiter.

    Candidate Applied Role:
    {role}

    Available Job Titles:
    {job_titles}

    Return ONLY valid JSON:

    {{
    "matched_title": "best matching title"
    }}
    """

        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            response_format={
                "type": "json_object"
            }
        )

        result = json.loads(
            completion.choices[0]
            .message.content
        )

        matched_title = result.get(
            "matched_title"
        )

        return next(
            (
                job
                for job in jobs
                if job.get("title")
                == matched_title
            ),
            None
        )

    def get_candidate_insights(self, candidate_id: str):
        """Get AI-generated insights for a candidate."""
        candidate = self.get_candidate(candidate_id)

        if not candidate:
            return {"error": "Candidate not found"}

        job = self.get_matching_job(candidate.get("applied_role", ""))
        jd = job.get("generated_jd", "") if job else ""

        prompt = f"""Analyze candidate for role. Return ONLY valid JSON with: match_score (0-100), hiring_decision (HIRE/PASS/MAYBE), confidence (0-100), strengths (list), skill_gaps (list), risks (list), recommendation (text), interview_questions (list), skill_matrix (list of {{skill, status: MATCH|PARTIAL|MISSING}}).

Candidate: {candidate.get("resume_text", "")}
Role: {candidate.get("applied_role", "")}
JD: {jd}

Be concise."""

        response = (
            groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=800,
                response_format={"type": "json_object"}
            )
        )

        content = response.choices[0].message.content

        try:
            insights = json.loads(content)
        except Exception as e:
            insights = {
                "match_score": 0,
                "strengths": [],
                "skill_gaps": [],
                "recommendation": content,
                "interview_questions": []
            }

        return {
    "candidate": candidate,
    "job": {
        "title": job.get("title") if job else None,
        "jd": job.get("generated_jd") if job else None
    },
    "insights": insights
}
    
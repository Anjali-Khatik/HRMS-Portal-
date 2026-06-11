import json
from agents.base_agent import BaseAgent
from clients.supabase_client import supabase
from clients.groq_client import groq_client


class RecruitmentAgent(BaseAgent):

    DEMO_CANDIDATE_ID = "77e45c3f-8cc7-4bec-854c-df26b9422043"

    DEMO_JOB_ID = "21d524f5-0c74-4234-8c5a-2674fac65e91"

    def get_candidate(self):

        response = (
            supabase.table("candidates")
            .select("*")
            .eq("id", self.DEMO_CANDIDATE_ID)
            .single()
            .execute()
        )

        return response.data
    
    def get_job(self):

        response = (
            supabase.table("job_requisitions")
            .select("*")
            .eq("id", self.DEMO_JOB_ID)
            .single()
            .execute()
        )

        return response.data
    
    def determine_mode(self, query):

        q = query.lower()

        if any(word in q for word in [
            "job description",
            "jd",
            "generate jd"
        ]):
            return "jd_generator"

        elif any(word in q for word in [
            "screen",
            "resume",
            "candidate fit"
        ]):
            return "screening"

        elif any(word in q for word in [
            "rank",
            "ranking"
        ]):
            return "ranking"

        elif any(word in q for word in [
            "interview questions",
            "questions"
        ]):
            return "interview_questions"

        elif any(word in q for word in [
            "hire",
            "recommendation",
            "should we hire"
        ]):
            return "hiring_recommendation"

        return "screening"
    
    def generate_jd(self, query):

        prompt = f"""
    You are an AI Recruitment Copilot.

    Generate a professional job description.

    Role:
    {query}

    Include:

    1. Responsibilities
    2. Required Skills
    3. Preferred Skills
    4. Experience
    5. Benefits
    """

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
    
    def screen_candidate(self, candidate, job):

        prompt = f"""
    You are an AI Resume Screening Assistant.

    Job Description:

    {job['generated_jd']}

    Candidate Resume:

    {candidate['resume_text']}

    Experience:
    {candidate['experience_years']} years

    Generate:

    1. Match Score (0-100)
    2. Strengths
    3. Missing Skills
    4. Recommendation
    """

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
    
    def generate_interview_questions(self, candidate, job):

        prompt = f"""
    Generate interview questions for this role.

    Job:

    {job['generated_jd']}

    Candidate Skills:

    {candidate['resume_text']}

    Generate:

    1. Technical Questions
    2. System Design Questions
    3. Behavioral Questions
    """

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
    
    def hiring_recommendation(self, candidate, job):

        prompt = f"""
    You are an AI Hiring Manager.

    Job Description:

    {job['generated_jd']}

    Candidate:

    {candidate['resume_text']}

    Experience:
    {candidate['experience_years']} years

    Provide:

    1. Hire / No Hire
    2. Confidence
    3. Strengths
    4. Concerns
    5. Final Recommendation
    """

        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.choices[0].message.content
    
    def rank_candidates(self):

        candidates = (
            supabase.table("candidates")
            .select("*")
            .execute()
        ).data

        rankings = []

        for c in candidates:

            score = 50

            skills = c["resume_text"].lower()

            if "python" in skills:
                score += 20

            if "fastapi" in skills:
                score += 10

            if "genai" in skills:
                score += 10

            score += min(c["experience_years"] * 2, 10)

            rankings.append({
                "name": c["name"],
                "score": score
            })

        rankings.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return rankings
    
    def handle(self, query):

        mode = self.determine_mode(query)

        candidate = self.get_candidate()
        job = self.get_job()

        if mode == "jd_generator":

            answer = self.generate_jd(query)

        elif mode == "screening":

            answer = self.screen_candidate(
                candidate,
                job
            )

        elif mode == "interview_questions":

            answer = self.generate_interview_questions(
                candidate,
                job
            )

        elif mode == "hiring_recommendation":

            answer = self.hiring_recommendation(
                candidate,
                job
            )

        elif mode == "ranking":

            rankings = self.rank_candidates()

            answer = "Candidate Rankings\n\n"

            for idx, candidate in enumerate(rankings, start=1):
                answer += (
                    f"{idx}. "
                    f"{candidate['name']} "
                    f"({candidate['score']})\n"
                )

        else:

            answer = "Unable to process request."

        return {
            "agent": "recruitment",
            "mode": mode,
            "answer": answer
        }

    def get_candidate(self, candidate_id):

        response = (
            supabase.table("candidates")
            .select("*")
            .eq("id", candidate_id)
            .single()
            .execute()
        )

        return response.data

    def get_matching_job(self, role):

        response = (
            supabase.table("job_requisitions")
            .select("*")
            .eq("title", role)
            .limit(1)
            .execute()
        )

        if not response.data:
            return None

        return response.data[0]

    def get_candidate_insights(self, candidate_id):

        candidate = self.get_candidate(
            candidate_id
        )

        if not candidate:
            return {
                "error": "Candidate not found"
            }

        job = self.get_matching_job(
            candidate["applied_role"]
        )

        jd = ""

        if job:
            jd = job["generated_jd"]

        prompt = f"""
You are an AI Recruitment Copilot.

Candidate Resume:
{candidate["resume_text"]}

Applied Role:
{candidate["applied_role"]}

Job Description:
{jd}

Return ONLY valid JSON.

{{
  "match_score": 0,
  "hiring_decision": "",
  "confidence": 0,
  "summary": [],
  "strengths": [],
  "skill_gaps": [],
  "hiring_risks": [],
  "recommendation": "",
  "interview_questions": [],
  "skill_match_matrix": [
    {{
      "skill": "",
      "status": "MATCH | PARTIAL | MISSING"
    }}
  ]
}}
"""

        response = (
            groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
        )

        content = response.choices[0].message.content

        print("RAW RESPONSE:")
        print(content)

        try:
            insights = json.loads(content)

        except Exception as e:

            print("JSON ERROR:", e)
            print("RAW CONTENT:", content)

            insights = {
                "match_score": 0,
                "strengths": [],
                "skill_gaps": [],
                "recommendation": content,
                "interview_questions": []
            }

        return {
            "candidate": candidate,
            "insights": insights
        }
    
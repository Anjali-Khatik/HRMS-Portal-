export interface SkillMatch {
  skill: string;
  status: string;
}

export interface RecruitmentInsight {
  match_score: number;
  hiring_decision: string;
  confidence: number;
  summary: string[];
  strengths: string[];
  skill_gaps: string[];
  hiring_risks: string[];
  recommendation: string;
  interview_questions: string[];
  skill_match_matrix: SkillMatch[];
}
export interface SkillMatch {
  skill: string;
  status: string;
}

export interface RecruitmentInsight {
  match_score: number;
  hiring_decision: string;
  confidence: number;

  strengths: string[];
  skill_gaps: string[];
  risks: string[];

  recommendation: string;

  interview_questions: string[];

  skill_matrix: {
    skill: string;
    status: string;
  }[];
}

export interface JobInfo {
  title: string;
  jd?: string;
}
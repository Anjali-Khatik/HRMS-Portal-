export interface SkillMatch {
  skill: string;
  status: string;
}

export interface OptionAData {
  experience_match: string;
  skills_match: string;
  expected_ctc: string;
  hiring_risk: string;
  productivity_score: string;
  roi_analysis: string;
}

export interface OptionBData {
  lower_experience_candidates: string;
  skills_match_percentage: string;
  missing_skills: string[];
  recommended_training: string;
  training_metrics: string;
  expected_ctc: string;
  estimated_savings: string;
  productivity_impact: string;
  confidence_score: string;
  roi_analysis: string;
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
  skill_matrix: SkillMatch[];
  
  option_a?: OptionAData;
  option_b?: OptionBData;
  additional_workforce_optimization?: {
    senior_vs_junior_analysis: string;
  };
}

export interface JobInfo {
  title: string;
  jd?: string;
  max_ctc?: number;
  expected_experience?: number;
}
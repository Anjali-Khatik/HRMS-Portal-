export interface PerformanceReview {

  review_cycle: string;

  feedback: string;

  goals: string;

  generated_review: string;

  promotion_readiness: string;

  skill_gap_analysis: string;
}

// Location: types/performance.ts

export interface PerformanceReview {
  id: string;
  employee_id: string;
  review_cycle: string;
  feedback: string;
  goals: string;
  generated_review: string;
  promotion_readiness: string;
  skill_gap_analysis: string;
  created_at: string;
}

export interface IntelligenceReport {
  performance_tier: "Above Expectations" | "Meets Expectations" | "Below Expectations";
  calculated_kpi_score: number; // 0 - 100 benchmark
  ranking_context: string;      // e.g., "#2 in Engineering Dept"
  trends: {
    cycle: string;
    score: number;
    insight: string;
  }[];
  achievement_badges: {
    title: string;
    icon: string;
    description: string;
  }[];
  growth_recommendations: string[];
  rewards_intelligence: {
    bonus_eligibility: string;
    projected_payout: string;
    promotion_track_status: string;
    actionable_next_milestone: string;
  };
}

export interface IntegratedPerformanceData {
  employee: {
    id: string;
    name: string;
    designation: string;
    role: string | null;
  };
  review: PerformanceReview;
  intelligence: IntelligenceReport; // 🧠 AI-Generated layer
}
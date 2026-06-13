"use client";
import { useEffect, useState } from "react";
import CandidateCard from "@/components/recruitment/CandidateCard";
import MatchScoreCard from "@/components/recruitment/MatchScoreCard";
import HiringDecisionCard from "@/components/recruitment/HiringDecisionCard";
import SummaryCard from "@/components/recruitment/SummaryCard";
import SkillMatrix from "@/components/recruitment/SkillMatrix";
import RiskCard from "@/components/recruitment/RiskCard";
import InterviewQuestions from "@/components/recruitment/InterviewQuestions";
import CandidateContextCard from "@/components/recruitment/CandidateContextCard";
import { getCandidates, getCandidateInsights } from "@/services/api";
import { Candidate } from "@/types/candidate";
import { RecruitmentInsight, JobInfo } from "@/types/recruitment";

export default function RecruitmentPage() {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [selectedCandidate, setSelectedCandidate] = useState<Candidate | null>(null);
  const [insight, setInsight] = useState<RecruitmentInsight | null>(null);
  const [loading, setLoading] = useState(false);
  const [jobInfo, setJobInfo] = useState<JobInfo | null>(null);
  const [accessError, setAccessError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await getCandidates();
        setCandidates(data);
      } catch (error){
        setAccessError("🔒 Security Restriction: Only HR can view recruitment files.");
      }
    }
    load();
  }, []);

  useEffect(() => {
    async function loadInsight() {
      if (!selectedCandidate) { setInsight(null); return; }
      setLoading(true);
      try {
        const data = await getCandidateInsights(selectedCandidate.id);
        setInsight(data.insights as RecruitmentInsight);
        setJobInfo(data.job);
      } catch (error) {
        console.error("Failed to load insights:", error);
      } finally { setLoading(false); }
    }
    loadInsight();
  }, [selectedCandidate]);

  if (accessError) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center p-8">
        <div className="bg-white p-8 rounded-2xl shadow-xl max-w-md text-center border border-red-200">
          <div className="text-4xl mb-4">⛔</div>
          <h2 className="text-xl font-bold text-slate-900 mb-2">Access Denied</h2>
          <p className="text-slate-600">{accessError}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-sky-50 p-8">
      <h1 className="text-4xl font-bold mb-2 text-sky-900">🎯 Recruitment Intelligence</h1>
      <p className="text-sky-700 mb-8">AI-Powered Candidate Intelligence</p>
      <div className="grid grid-cols-3 gap-6">
        <div>
          <h2 className="font-bold text-lg mb-4 text-sky-900">Candidates ({candidates.length})</h2>
          <div className="space-y-3">
            {candidates.map((candidate) => (
              <CandidateCard
                key={candidate.id}
                candidate={candidate}
                selected={selectedCandidate?.id === candidate.id}
                onSelect={() => setSelectedCandidate(candidate)}
              />
            ))}
          </div>
        </div>
        <div className="col-span-2 space-y-6">
          {!selectedCandidate && (
            <div className="bg-white rounded-2xl shadow-md p-10 border border-sky-100">
              <h2 className="text-2xl font-bold text-sky-900">Select a Candidate</h2>
              <p className="mt-3 text-slate-600">Choose a candidate from the left panel to generate AI insights.</p>
            </div>
          )}
          {loading && (
            <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">
              <div className="text-lg">🤖 Generating AI Recruitment Insights...</div>
            </div>
          )}
          
          {!loading && selectedCandidate && insight && (
            <>
              <CandidateContextCard 
                candidateName={selectedCandidate.name} 
                appliedRole={selectedCandidate.applied_role} 
                jobTitle={jobInfo?.title} 
              />
              
              <div className="bg-white rounded-2xl shadow-sm p-5 border border-sky-100 grid grid-cols-2 gap-6">
                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Experience Breakdown</h4>
                  <div className="flex items-baseline gap-2">
                    <span className="text-2xl font-extrabold text-slate-800">
                      {selectedCandidate.experience_years} Yrs
                    </span>
                    <span className="text-xs text-slate-500">
                      vs {jobInfo?.expected_experience ?? 0} Yrs Required
                    </span>
                  </div>
                </div>

                <div>
                  <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider mb-2">Compensation Profile</h4>
                  <div className="flex items-baseline gap-2">
                    <span className="text-2xl font-extrabold text-slate-800">
                      {(selectedCandidate as any).expected_ctc?.toLocaleString('en-IN')}
                    </span>
                    <span className="text-xs text-slate-500">
                      Budget: ₹{jobInfo?.max_ctc?.toLocaleString('en-IN')}
                    </span>
                  </div>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <MatchScoreCard score={insight.match_score ?? 0} />
                <HiringDecisionCard 
                  decision={insight.hiring_decision ?? "Pending"} 
                  confidence={insight.confidence ?? 0} 
                />
              </div>

              <SummaryCard summary={insight.recommendation} />

              {/* ========================================================= */}
              {/* 📊 MANDATORY DUAL SIDE-BY-SIDE RECOMMENDATION MATRIX CARD */}
              {/* ========================================================= */}
              <div className="bg-white rounded-2xl shadow-md border border-slate-200 overflow-hidden">
                <div className="bg-gradient-to-r from-sky-900 to-indigo-950 p-4 text-white">
                  <h3 className="text-lg font-bold">📊 Strategic Hiring & Workforce Optimization Matrix</h3>
                  <p className="text-xs text-sky-200">Side-by-side assessment comparing traditional matching against cost-effective talent alternatives.</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-slate-200">
                  {/* Option A Column */}
                  <div className="p-6 bg-slate-50/50 space-y-4">
                    <div className="flex items-center gap-2 pb-2 border-b border-slate-200">
                      <span className="text-xl">📋</span>
                      <h4 className="font-bold text-slate-800 text-base">Option A – Exact Requirement Match</h4>
                    </div>
                    {insight.option_a ? (
                      <div className="space-y-3 text-sm">
                        <div>
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Experience Match</span>
                          <p className="text-slate-700 font-medium">{insight.option_a.experience_match}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Skills Match</span>
                          <p className="text-slate-700 font-medium">{insight.option_a.skills_match}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Expected CTC</span>
                          <p className="text-slate-900 font-bold text-emerald-700">{insight.option_a.expected_ctc}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Hiring Risk</span>
                          <p className="text-red-700 font-medium bg-red-50 px-2 py-0.5 rounded inline-block text-xs border border-red-100">{insight.option_a.hiring_risk}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Productivity Score</span>
                          <p className="text-slate-800 font-bold">{insight.option_a.productivity_score}</p>
                        </div>
                        <div className="pt-2 border-t border-slate-100">
                          <span className="text-xs font-semibold text-slate-400 uppercase block">Strategy ROI Analysis</span>
                          <p className="text-slate-600 text-xs italic mt-0.5">{insight.option_a.roi_analysis}</p>
                        </div>
                      </div>
                    ) : (
                      <p className="text-xs text-slate-400 italic">No Exact Match details generated.</p>
                    )}
                  </div>

                  {/* Option B Column */}
                  <div className="p-6 bg-indigo-50/20 space-y-4">
                    <div className="flex items-center gap-2 pb-2 border-b border-indigo-100">
                      <span className="text-xl">⚡</span>
                      <h4 className="font-bold text-indigo-900 text-base">Option B – Cost-Optimized Alternative</h4>
                    </div>
                    {insight.option_b ? (
                      <div className="space-y-3 text-sm">
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Lower Experience Candidate(s)</span>
                          <p className="text-indigo-9es font-medium text-slate-700">{insight.option_b.lower_experience_candidates}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Skills Match %</span>
                          <p className="text-indigo-800 font-bold">{insight.option_b.skills_match_percentage}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Missing Skills (if any)</span>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {insight.option_b.missing_skills && insight.option_b.missing_skills.length > 0 ? (
                              insight.option_b.missing_skills.map((skill, sIdx) => (
                                <span key={sIdx} className="bg-amber-50 text-amber-800 border border-amber-200 text-[10px] px-1.5 py-0.5 rounded font-medium">
                                  {skill}
                                </span>
                              ))
                            ) : (
                              <span className="text-slate-500 text-xs italic">None</span>
                            )}
                          </div>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Recommended Training & Metrics</span>
                          <p className="text-slate-700 text-xs">{insight.option_b.recommended_training}</p>
                          <p className="text-[11px] font-mono text-slate-500 mt-0.5 bg-white p-1 rounded border border-slate-100">{insight.option_b.training_metrics}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Expected CTC</span>
                          <p className="text-slate-700 font-semibold">{insight.option_b.expected_ctc}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Estimated Savings</span>
                          <p className="text-emerald-700 font-extrabold text-sm bg-emerald-50 border border-emerald-200 px-2 py-0.5 rounded inline-block">
                            {insight.option_b.estimated_savings}
                          </p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Productivity Impact & Timeline Analysis</span>
                          <p className="text-slate-600 text-xs leading-relaxed">{insight.option_b.productivity_impact}</p>
                        </div>
                        <div>
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Confidence Score</span>
                          <p className="text-indigo-700 font-bold">{insight.option_b.confidence_score}</p>
                        </div>
                        <div className="pt-2 border-t border-indigo-100">
                          <span className="text-xs font-semibold text-indigo-400 uppercase block">Strategy ROI Analysis</span>
                          <p className="text-slate-600 text-xs italic mt-0.5">{insight.option_b.roi_analysis}</p>
                        </div>
                      </div>
                    ) : (
                      <p className="text-xs text-slate-400 italic">No Optimization alternative generated.</p>
                    )}
                  </div>
                </div>

                {/* Additional Multi-Resource Workforce Optimization Block */}
                {insight.additional_workforce_optimization && (
                  <div className="bg-slate-900 text-slate-100 p-5 border-t border-slate-700 space-y-2">
                    <h4 className="text-xs font-bold text-amber-400 uppercase tracking-widest flex items-center gap-1.5">
                      ⚙️ Additional Multi-Resource Workforce Optimization Assessment
                    </h4>
                    <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/50 p-3 rounded-xl border border-slate-800">
                      {insight.additional_workforce_optimization.senior_vs_junior_analysis}
                    </p>
                  </div>
                )}
              </div>
              {/* ========================================================= */}

              <SkillMatrix matrix={insight.skill_matrix} />
              <RiskCard risks={insight.risks} />
              <InterviewQuestions questions={insight.interview_questions ?? []} />
            </>
          )}
        </div>
      </div>
    </div>
  );
}
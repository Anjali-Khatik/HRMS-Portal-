// Location: app/performance/page.tsx
"use client";

import { useEffect, useState } from "react";
import EmployeeCard from "@/components/performance/EmployeeCard";
import { getEmployees, getPerformanceReview } from "@/services/api";
import { Employee } from "@/types/employee";
import { IntegratedPerformanceData } from "@/types/performance";

export default function PerformancePage() {
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [selectedEmployee, setSelectedEmployee] = useState<Employee | null>(null);
  const [dataPayload, setDataPayload] = useState<IntegratedPerformanceData | null>(null);
  const [loading, setLoading] = useState(false);
  const [accessError, setAccessError] = useState<string | null>(null);

  useEffect(() => {
    async function loadEmployees() {
      try {
        const data = await getEmployees();
        setEmployees(data);
        if (data.length === 1) {
          setSelectedEmployee(data[0]);
        }
      } catch (error) {
        setAccessError("🔒 Security Restriction: Your active profile cannot view Performance evaluation data.");
      }
    }
    loadEmployees();
  }, []);

  useEffect(() => {
    async function loadReview() {
      if (!selectedEmployee) return;
      setLoading(true);
      try {
        const data = await getPerformanceReview(selectedEmployee.name);
        setDataPayload(data);
      } catch (error) {
        console.error("Error loading performance data:", error);
      } finally {
        setLoading(false);
      }
    }
    loadReview();
  }, [selectedEmployee]);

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

  const review = dataPayload?.review;
  const intelligence = dataPayload?.intelligence;

  return (
    <div className="min-h-screen bg-slate-50 p-8">
      <h1 className="text-4xl font-bold text-slate-900 mb-2">📈 Performance & Reward Intelligence</h1>
      <p className="text-slate-600 mb-8">Real-time dynamic tracking and AI incentive forecasting portal context.</p>

      <div className="grid grid-cols-4 gap-6">
        {/* Sidebar */}
        <div className="col-span-1">
          <h2 className="font-bold text-lg mb-4 text-slate-800">
            {employees.length === 1 ? "Your Profile" : "Team Directory"}
          </h2>
          <div className="space-y-3">
            {employees.map((employee) => (
              <EmployeeCard
                key={employee.id}
                employee={employee}
                selected={selectedEmployee?.id === employee.id}
                onSelect={() => setSelectedEmployee(employee)}
              />
            ))}
          </div>
        </div>

        {/* Dashboard Panels */}
        <div className="col-span-3 space-y-6">
          {!selectedEmployee && (
            <div className="bg-white rounded-2xl shadow p-10 text-center text-slate-500">
              Select an employee from the directory list to display live reward evaluations.
            </div>
          )}

          {loading && (
            <div className="bg-white rounded-2xl shadow p-10 text-center text-lg animate-pulse text-slate-600">
              🤖 Syncing data records and structuring metrics...
            </div>
          )}

          {!loading && selectedEmployee && intelligence && review && (
            <>
              {/* Top Summary Banner Row */}
              <div className="grid grid-cols-3 gap-4">
                <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">Performance Tier</span>
                  <div className={`text-lg font-bold ${
                    intelligence.performance_tier === "Above Expectations" ? "text-emerald-600" :
                    intelligence.performance_tier === "Meets Expectations" ? "text-sky-600" : "text-amber-600"
                  }`}>
                    🌟 {intelligence.performance_tier}
                  </div>
                </div>

                <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">Dynamic KPI Score</span>
                  <div className="text-2xl font-black text-slate-800 font-mono">
                    {intelligence.calculated_kpi_score} <span className="text-xs text-slate-400 font-normal">/ 100</span>
                  </div>
                </div>

                <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">Internal Ranking</span>
                  <div className="text-base font-bold text-indigo-600 mt-1">
                    🏆 {intelligence.ranking_context}
                  </div>
                </div>
              </div>

              {/* Central Split Section */}
              <div className="grid grid-cols-3 gap-6">
                {/* Left Side: Standard Core Reviews Review Details */}
                <div className="col-span-1 space-y-4">
                  <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100 space-y-3">
                    <h3 className="font-bold text-slate-800 text-sm border-b pb-2">Manager Raw Input</h3>
                    <div>
                      <span className="text-[10px] uppercase tracking-wider font-bold text-slate-400">Feedback</span>
                      <p className="text-xs text-slate-600 mt-0.5">{review.feedback}</p>
                    </div>
                    <div>
                      <span className="text-[10px] uppercase tracking-wider font-bold text-slate-400">Target Core Goals</span>
                      <p className="text-xs text-slate-600 mt-0.5 font-medium text-indigo-600">🎯 {review.goals}</p>
                    </div>
                  </div>

                  {/* Gamified Achievement Badges section */}
                  <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
                    <h3 className="font-bold text-slate-800 text-sm border-b pb-2 mb-3">Earned Milestone Badges</h3>
                    <div className="space-y-3">
                      {intelligence.achievement_badges?.map((badge, idx) => (
                        <div key={idx} className="flex items-center gap-3 bg-slate-50 p-2.5 rounded-xl border border-slate-100">
                          <span className="text-2xl bg-white shadow-sm p-1 rounded-lg">{badge.icon}</span>
                          <div>
                            <h4 className="text-xs font-bold text-slate-800">{badge.title}</h4>
                            <p className="text-[10px] text-slate-500 mt-0.5 leading-tight">{badge.description}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Right Side: Advanced AI Incentive & Reward Analytics Panel */}
                <div className="col-span-2 space-y-4">
                  <div className="bg-gradient-to-br from-indigo-900 to-slate-900 text-white rounded-2xl p-6 shadow-md space-y-4">
                    <h3 className="text-sm font-bold uppercase tracking-wider text-indigo-300 border-b border-indigo-800 pb-2">
                      💰 Compensation & Rewards Intelligence Hub
                    </h3>
                    
                    <div className="grid grid-cols-2 gap-4 text-xs">
                      <div className="bg-white/5 rounded-xl p-3 border border-white/10">
                        <span className="text-indigo-300 block font-medium mb-1">Bonus Allocation Forecast</span>
                        <span className="text-slate-100 font-bold text-sm">{intelligence.rewards_intelligence.bonus_eligibility}</span>
                      </div>
                      <div className="bg-white/5 rounded-xl p-3 border border-white/10">
                        <span className="text-indigo-300 block font-medium mb-1">Projected Payout Baseline</span>
                        <span className="text-emerald-400 font-mono font-bold text-sm">{intelligence.rewards_intelligence.projected_payout}</span>
                      </div>
                    </div>

                    <div className="text-xs space-y-2 pt-2">
                      <div>
                        <span className="text-indigo-300 block font-medium">Career Promotion Track Status</span>
                        <p className="text-slate-200 font-medium mt-0.5">📈 {intelligence.rewards_intelligence.promotion_track_status}</p>
                      </div>
                      <div className="bg-indigo-950/60 p-3 rounded-xl border border-indigo-500/20 mt-2">
                        <span className="text-indigo-400 font-bold block uppercase text-[10px] tracking-wider">Actionable Next Milestone</span>
                        <p className="text-slate-200 mt-0.5 font-medium">{intelligence.rewards_intelligence.actionable_next_milestone}</p>
                      </div>
                    </div>
                  </div>

                  {/* AI Recommendations Track list options */}
                  <div className="bg-white rounded-2xl p-5 shadow-sm border border-slate-100">
                    <h3 className="font-bold text-slate-800 text-sm border-b pb-2 mb-3">🤖 AI Performance Improvement Roadmap</h3>
                    <ul className="space-y-2">
                      {intelligence.growth_recommendations?.map((rec, rIdx) => (
                        <li key={rIdx} className="text-xs text-slate-600 flex items-start gap-2 leading-relaxed">
                          <span className="text-emerald-500 font-bold font-mono">✓</span>
                          {rec}
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
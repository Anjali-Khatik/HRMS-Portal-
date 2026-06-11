"use client";

import { useEffect, useState } from "react";

import CandidateCard from "@/components/recruitment/CandidateCard";
import { RecruitmentInsight } from "@/types/recruitment";

import { getCandidates } from "@/services/api";
import { getCandidateInsights } from "@/services/api";

import { Candidate } from "@/types/candidate";

import MatchScoreCard from "@/components/recruitment/MatchScoreCard";
import HiringDecisionCard from "@/components/recruitment/HiringDecisionCard";
import SummaryCard from "@/components/recruitment/SummaryCard";
import SkillMatrix from "@/components/recruitment/SkillMatrix";
import RiskCard from "@/components/recruitment/RiskCard";
import InterviewQuestions from "@/components/recruitment/InterviewQuestions";

export default function RecruitmentPage() {

  const [candidates, setCandidates] =
    useState<Candidate[]>([]);

  const [selectedCandidate, setSelectedCandidate] =
    useState<Candidate | null>(null);

  const [insight, setInsight] =
    useState<RecruitmentInsight | null>(null);

  const [loading, setLoading] =
    useState(false);

  useEffect(() => {

    async function load() {

      const data: Candidate[] =
        await getCandidates();

      setCandidates(data);

      if (data.length > 0) {
        setSelectedCandidate(data[0]);
      }
    }

    load();

  }, []);

  useEffect(() => {

    async function loadInsight() {

      if (!selectedCandidate)
        return;

      setLoading(true);

      try {

        const data =
          await getCandidateInsights(
            selectedCandidate.id
          );

        setInsight(
          data.insights as RecruitmentInsight
        );

      } catch (error) {

        console.error(error);

      } finally {

        setLoading(false);

      }

    }

    loadInsight();

  }, [selectedCandidate]);

  useEffect(() => {
  console.log("Selected Candidate:", selectedCandidate);
  console.log("Insight:", insight);
}, [selectedCandidate, insight]);

  return (
    <div className="min-h-screen bg-sky-50 p-8">

      <h1 className="text-4xl font-bold mb-2 text-sky-900">
        🎯 Recruitment Intelligence
      </h1>
      <p className="text-sky-700 mb-8">
  AI-Powered Candidate Intelligence
</p>

      <div className="grid grid-cols-3 gap-6">

        {/* Candidate List */}

        <div className="space-y-3">

          {candidates.map((candidate) => (

            <CandidateCard
              key={candidate.id}
              candidate={candidate}
              selected={
                selectedCandidate?.id === candidate.id
              }
              onSelect={() =>
                setSelectedCandidate(candidate)
              }
            />

          ))}

        </div>

        {/* AI Insights Panel */}

        <div className="col-span-2 space-y-6">

          {loading && (

            <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

              <div className="text-lg">
                🤖 Generating AI Recruitment Insights...
              </div>

            </div>

          )}

          {!loading && insight && (

            <>

              <div className="grid grid-cols-2 gap-4">

                <MatchScoreCard
                  score={insight.match_score}
                />

                <HiringDecisionCard
                  decision={insight.hiring_decision}
                  confidence={insight.confidence}
                />

              </div>

              <SummaryCard
                summary={insight.summary}
              />

              <SkillMatrix
                matrix={insight.skill_match_matrix}
              />

              <RiskCard
                risks={insight.hiring_risks}
              />

              <InterviewQuestions
                questions={insight.interview_questions}
              />

            </>

          )}

        </div>

      </div>

    </div>
  );
}
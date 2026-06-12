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

import {
getCandidates,
getCandidateInsights,
} from "@/services/api";

import { Candidate } from "@/types/candidate";
import { RecruitmentInsight, JobInfo} from "@/types/recruitment";

export default function RecruitmentPage() {

const [candidates, setCandidates] =
useState<Candidate[]>([]);

const [selectedCandidate, setSelectedCandidate] =
useState<Candidate | null>(null);

const [insight, setInsight] =
useState<RecruitmentInsight | null>(null);

const [loading, setLoading] =
useState(false);

const [jobInfo, setJobInfo] =
  useState<JobInfo | null>(null);

useEffect(() => {

async function load() {

  try {

    const data: Candidate[] =
      await getCandidates();

    setCandidates(data);

  } catch (error) {

    console.error(
      "Failed to load candidates:",
      error
    );

  }

}

load();


}, []);

useEffect(() => {

async function loadInsight() {

  if (!selectedCandidate) {

    setInsight(null);
    return;

  }

  setLoading(true);

  try {

    const data =
      await getCandidateInsights(
        selectedCandidate.id
      );

    setInsight(
      data.insights as RecruitmentInsight
    );

    setJobInfo(data.job);

  } catch (error) {

    console.error(
      "Failed to load insights:",
      error
    );

  } finally {

    setLoading(false);

  }

}

loadInsight();


}, [selectedCandidate]);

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

    <div>

      <h2 className="font-bold text-lg mb-4 text-sky-900">
        Candidates ({candidates.length})
      </h2>

      <div className="space-y-3">

        {candidates.map((candidate) => (

          <CandidateCard
            key={candidate.id}
            candidate={candidate}
            selected={
              selectedCandidate?.id ===
              candidate.id
            }
            onSelect={() =>
              setSelectedCandidate(
                candidate
              )
            }
          />

        ))}

      </div>

    </div>

    {/* AI Insights */}

    <div className="col-span-2 space-y-6">

      {!selectedCandidate && (

        <div className="bg-white rounded-2xl shadow-md p-10 border border-sky-100">

          <h2 className="text-2xl font-bold text-sky-900">
            Select a Candidate
          </h2>

          <p className="mt-3 text-slate-600">
            Choose a candidate from the left panel
            to generate AI hiring insights.
          </p>

        </div>

      )}

      {loading && (

        <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

          <div className="text-lg">
            🤖 Generating AI Recruitment Insights...
          </div>

        </div>

      )}

      {!loading &&
        selectedCandidate &&
        insight && (

        <>
        <div className="grid grid-cols-2 gap-4">
          <CandidateContextCard
              candidateName={selectedCandidate.name}
              appliedRole={
                selectedCandidate.applied_role
              }
              jobTitle={jobInfo?.title}
            />
        </div>
          <div className="grid grid-cols-2 gap-4">

            <MatchScoreCard
              score={
                insight.match_score ?? 0
              }
            />

            <HiringDecisionCard
              decision={
                insight.hiring_decision ??
                "Pending"
              }
              confidence={
                insight.confidence ?? 0
              }
            />

          </div>

          <SummaryCard
  summary={insight.recommendation}
/>

          <SkillMatrix
            matrix={insight.skill_matrix}
          />

          <RiskCard
            risks={insight.risks}
          />

          <InterviewQuestions
            questions={
              insight.interview_questions ??
              []
            }
          />

        </>

      )}

    </div>

  </div>

</div>


);

}

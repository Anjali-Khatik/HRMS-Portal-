import { Candidate } from "@/types/candidate";
import { RecruitmentInsight } from "@/types/recruitment";

interface Props {
  candidate: Candidate | null;
  insight: RecruitmentInsight | null;
}

export default function CandidateInsights({
  candidate,
  insight,
}: Props) {

  if (!candidate) {
    return <div>Select a candidate</div>;
  }

  return (
    <div className="bg-zinc-900 rounded-xl p-6">

      <h2 className="text-2xl font-bold mb-6">
        Candidate Intelligence
      </h2>

      <div className="mb-6">

        <div className="text-5xl font-bold">
          {insight?.match_score ?? "--"}%
        </div>

        <div className="text-zinc-400">
          Match Score
        </div>

      </div>

      <div className="mb-6">

        <h3 className="font-semibold mb-2">
          Strengths
        </h3>

        {insight?.strengths?.map(
          (item) => (
            <div key={item}>
              ✅ {item}
            </div>
          )
        )}

      </div>

      <div className="mb-6">

        <h3 className="font-semibold mb-2">
          Skill Gaps
        </h3>

        {insight?.skill_gaps?.map(
          (item) => (
            <div key={item}>
              ❌ {item}
            </div>
          )
        )}

      </div>

      <div className="mb-6">

        <h3 className="font-semibold mb-2">
          Recommendation
        </h3>

        <p>
          {insight?.recommendation}
        </p>

      </div>

      <div>

        <h3 className="font-semibold mb-2">
          Interview Questions
        </h3>

        {insight?.interview_questions?.map(
          (q, index) => (
            <div key={index}>
              {index + 1}. {q}
            </div>
          )
        )}

      </div>

    </div>
  );
}
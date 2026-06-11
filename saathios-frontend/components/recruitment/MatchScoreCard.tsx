interface Props {
  score: number;
}

export default function MatchScoreCard({
  score,
}: Props) {
  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <div className="text-sky-600 font-medium">
        Match Score
      </div>

      <div className="text-5xl font-bold text-sky-900 mt-2">
        {score}%
      </div>

    </div>
  );
}
interface Props {
  decision: string;
  confidence: number;
}

export default function HiringDecisionCard({
  decision,
  confidence,
}: Props) {
  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-semibold mb-4 text-sky-600 ">
        AI Hiring Decision
      </h3>

      <div className="text-2xl font-bold text-green-600 mt-2">
        {decision}
      </div>

      <div className="mt-2 text-slate-600">
        Confidence: {confidence}%
      </div>

    </div>
  );
}
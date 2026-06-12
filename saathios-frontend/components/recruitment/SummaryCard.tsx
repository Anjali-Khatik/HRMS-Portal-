interface Props {
  summary?: string;
}

export default function SummaryCard({
  summary,
}: Props) {

  return (
    <div className="bg-white rounded-2xl p-6 shadow">

      <h3 className="font-bold text-lg mb-4">
        AI Recommendation
      </h3>

      <p>{summary}</p>

    </div>
  );
}
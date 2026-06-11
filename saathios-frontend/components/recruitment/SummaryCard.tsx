interface Props {
  summary: string[];
}

export default function SummaryCard({
  summary,
}: Props) {

  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-semibold mb-4 text-sky-600 ">
        AI Summary
      </h3>

      {summary?.map((item) => (
        <div key={item}>
          • {item}
        </div>
      ))}

    </div>
  );
}
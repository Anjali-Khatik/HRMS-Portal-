interface MetricCardProps {
  title: string;
  value: number | string;
  icon: string;
}

export default function MetricCard({
  title,
  value,
  icon,
}: MetricCardProps) {
  return (
    <div className="bg-white rounded-2xl p-6 shadow">
      <div className="text-3xl">{icon}</div>

      <h3 className="text-slate-500 mt-2">
        {title}
      </h3>

      <div className="text-3xl font-bold mt-2">
        {value}
      </div>
    </div>
  );
}
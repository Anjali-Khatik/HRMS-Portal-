interface Props {
  title: string;
  value: number;
  icon: string;
}

export default function MetricCard({
  title,
  value,
  icon,
}: Props) {

  return (
    <div className="bg-white p-6 rounded-2xl shadow border border-sky-100">

      <div className="text-3xl">
        {icon}
      </div>

      <div className="text-slate-500 mt-3">
        {title}
      </div>

      <div className="text-4xl font-bold text-sky-900 mt-2">
        {value}
      </div>

    </div>
  );
}
import Link from "next/link";

interface ModuleCardProps {
  title: string;
  description: string;
  icon: string;
  href: string;
}

export default function ModuleCard({
  title,
  description,
  icon,
  href,
}: ModuleCardProps) {
  return (
    <Link href={href}>
      <div
        className="
          bg-white
          rounded-2xl
          p-6
          shadow-md
          hover:shadow-xl
          hover:-translate-y-1
          transition-all
          cursor-pointer
          border
          border-sky-100
        "
      >
        <div className="text-4xl mb-4">
          {icon}
        </div>

        <h3 className="text-xl font-semibold text-slate-800">
          {title}
        </h3>

        <p className="text-slate-500 mt-2">
          {description}
        </p>
      </div>
    </Link>
  );
}
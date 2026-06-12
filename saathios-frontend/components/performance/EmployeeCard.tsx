import { Employee } from "@/types/employee";

interface Props {
  employee: Employee;
  selected: boolean;
  onSelect: () => void;
}

export default function EmployeeCard({
  employee,
  selected,
  onSelect,
}: Props) {
  return (
    <div
      onClick={onSelect}
      className={`
        cursor-pointer
        p-4
        rounded-xl
        border
        transition-all

        ${
          selected
            ? "bg-sky-100 border-sky-500"
            : "bg-white border-slate-200 hover:border-sky-300"
        }
      `}
    >
      <h3 className="font-semibold text-sky-900">
        {employee.name}
      </h3>

      <p className="text-sm text-slate-600">
        {employee.designation}
      </p>
    </div>
  );
}
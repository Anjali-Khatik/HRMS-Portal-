interface Props {

  employee: {
    id: string;
    name: string;
    designation: string;
  };

  selected: boolean;

  onSelect: () => void;
}

export default function EmployeeCard({
  employee,
  selected,
  onSelect
}: Props) {

  return (

    <div
      onClick={onSelect}
      className={`
        cursor-pointer
        rounded-2xl
        p-4
        shadow
        border
        transition

        ${
          selected
            ? "bg-sky-100 border-sky-500"
            : "bg-white border-slate-200"
        }
      `}
    >

      <div className="font-bold">
        {employee.name}
      </div>

      <div className="text-sm text-slate-500">
        {employee.designation}
      </div>

    </div>

  );

}
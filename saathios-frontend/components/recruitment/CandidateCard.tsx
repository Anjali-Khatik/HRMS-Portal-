import { Candidate } from "@/types/candidate";

interface Props {
  candidate: Candidate;
  selected: boolean;
  onSelect: () => void;
}

export default function CandidateCard({
  candidate,
  selected,
  onSelect,
}: Props) {
  return (
    <div
  className={`
    p-5
    rounded-2xl
    cursor-pointer
    transition
    bg-white
    shadow-sm
    hover:shadow-lg
    border
    ${
      selected
      ? "border-sky-500"
      : "border-slate-200"
    }
  `}
>
    <button
      onClick={onSelect}
      className={`
      w-full
      text-left
      p-4
      rounded-xl
      border
      ${
        selected
          ? "bg-sky-100 border-sky-500"
          : "bg-white border-slate-200 hover:bg-sky-50"
      }
      `}
    >
      <h3 className="font-semibold">
        {candidate.name}
      </h3>

      <p className="text-sm text-zinc-400">
        {candidate.applied_role}
      </p>

      <p className="text-xs text-zinc-500 mt-1">
        {candidate.experience_years} years
      </p>
    </button>
    </div>
  );
}
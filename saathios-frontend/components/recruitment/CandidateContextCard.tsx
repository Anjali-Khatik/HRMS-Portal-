interface Props {
  candidateName?: string;
  appliedRole?: string;
  jobTitle?: string;
}

export default function CandidateContextCard({
  candidateName,
  appliedRole,
  jobTitle,
}: Props) {
  return (

    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-bold text-lg text-sky-900 mb-4">
        🎯 Evaluation Context
      </h3>

      <div className="space-y-2">

        <div>
          <span className="font-semibold">
            Candidate:
          </span>{" "}
          {candidateName}
        </div>

        <div>
          <span className="font-semibold">
            Applied Role:
          </span>{" "}
          {appliedRole}
        </div>

        <div>
          <span className="font-semibold">
            JD Matched:
          </span>{" "}
          {jobTitle}
        </div>

      </div>

    </div>

  );
}
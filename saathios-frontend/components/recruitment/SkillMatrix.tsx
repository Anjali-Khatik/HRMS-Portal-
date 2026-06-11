interface Skill {
  skill: string;
  status: string;
}

interface Props {
  matrix: Skill[];
}

export default function SkillMatrix({
  matrix,
}: Props) {

  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-semibold mb-4 text-sky-600 ">
        JD Match Matrix
      </h3>

      {matrix?.map((item) => (

        <div
          key={item.skill}
          className="flex justify-between py-2"
        >

          <span>
            {item.skill}
          </span>

          <span>
            {item.status === "MATCH"
              ? "✅"
              : item.status === "PARTIAL"
              ? "🟡"
              : "❌"}
          </span>

        </div>

      ))}

    </div>
  );
}
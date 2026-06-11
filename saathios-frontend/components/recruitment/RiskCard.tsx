interface Props {
  risks: string[];
}

export default function RiskCard({
  risks,
}: Props) {

  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-semibold mb-4 text-sky-600 ">
        Hiring Risks
      </h3>

      {risks?.map((risk) => (

        <div key={risk}>
          ⚠ {risk}
        </div>

      ))}

    </div>
  );
}
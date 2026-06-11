interface Props {
  questions: string[];
}

export default function InterviewQuestions({
  questions,
}: Props) {

  return (
    <div className="bg-white rounded-2xl shadow-md p-6 border border-sky-100">

      <h3 className="font-semibold mb-4 text-sky-600 ">
        🎤 AI Interview Copilot
      </h3>

      {questions.length === 0 ? (

        <div className="text-zinc-400">
          No interview questions generated.
        </div>

      ) : (

        <div className="space-y-3">

          {questions.map(
            (question, index) => (

              <div
                key={index}
                className="border border-zinc-700 rounded-lg p-3"
              >
                <span className="font-semibold">
                  Q{index + 1}.
                </span>{" "}
                {question}
              </div>

            )
          )}

        </div>

      )}

    </div>
  );
}
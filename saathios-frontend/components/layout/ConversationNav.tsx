interface Message {
  role: "user" | "assistant";
  content: string;
}

interface Props {
  messages: Message[];
}

export default function ConversationNav({
  messages,
}: Props) {

  const userQuestions = messages.filter(
    (m) => m.role === "user"
  );

  return (
    <div className="w-72 border-l border-zinc-800 bg-zinc-950 p-4">

      <h2 className="text-lg font-semibold mb-4">
        Conversation
      </h2>

      <div className="space-y-2">

        {userQuestions.map((msg, index) => (

          <button
            key={index}
            className="
              w-full
              text-left
              text-sm
              p-2
              rounded
              hover:bg-zinc-800
              truncate
            "
            onClick={() => {
              const element =
                document.getElementById(
                  `msg-${index}`
                );

              element?.scrollIntoView({
                behavior: "smooth",
              });
            }}
          >
            {msg.content}
          </button>

        ))}

      </div>

    </div>
  );
}
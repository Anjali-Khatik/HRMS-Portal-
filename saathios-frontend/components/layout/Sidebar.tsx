interface SidebarProps {
  onPromptClick: (prompt: string) => void;
  onNewChat: () => void;
}

const agents = [
  {
    icon: "📚",
    title: "Knowledge Agent",
    description: "Answers HR policies and documents",
    prompts: [
      "What is leave policy?",
      "Explain reimbursement policy"
    ]
  },
  {
    icon: "📈",
    title: "Performance Agent",
    description: "Reviews, goals and promotions",
    prompts: [
      "Am I promotion ready?",
      "What are my skill gaps?"
    ]
  },
  {
    icon: "🚀",
    title: "Onboarding Agent",
    description: "New employee onboarding journey",
    prompts: [
      "Generate onboarding plan",
      "What onboarding tasks remain?"
    ]
  },
  {
    icon: "👋",
    title: "Offboarding Agent",
    description: "Exit workflow and asset return",
    prompts: [
      "What assets should I return?",
      "Show pending offboarding tasks"
    ]
  },
  {
    icon: "🎯",
    title: "Recruitment Agent",
    description: "Candidate screening and hiring",
    prompts: [
      "Rank candidates",
      "Generate interview questions"
    ]
  }
];

export default function Sidebar({
  onPromptClick,
  onNewChat,
}: SidebarProps) {
  return (
    <div className="w-80 h-screen overflow-y-auto border-r border-zinc-800 bg-white p-5">

      {/* Header */}

      <h1 className="text-2xl font-bold mb-6 ttext-sky-900">
        🤖 SaathiOS
      </h1>

      {/* New Chat */}

      <button
        onClick={onNewChat}
        className="
          w-full
          bg-blue-600
          hover:bg-blue-700
          rounded-xl
          p-3
          mb-6
          text-white
          font-medium
        "
      >
        + New Chat
      </button>

      {/* Agent Cards */}

      <div className="space-y-4">

        {agents.map((agent) => (
          <div
            key={agent.title}
            className="
              rounded-xl
              border
              border-zinc-800
              bg-zinc-900
              p-4
            "
          >
            <div className="flex items-start gap-3">

              <div className="text-2xl">
                {agent.icon}
              </div>

              <div>
                <h3 className="font-semibold text-white">
                  {agent.title}
                </h3>

                <p className="text-xs text-zinc-400 mt-1">
                  {agent.description}
                </p>
              </div>

            </div>

            {/* Suggested Actions */}

            <div className="mt-4 space-y-2">

              {agent.prompts.map((prompt) => (
                <button
                  key={prompt}
                  onClick={() => onPromptClick(prompt)}
                  className="
                    w-full
                    text-left
                    text-xs
                    p-2
                    rounded-lg
                    bg-zinc-800
                    hover:bg-zinc-700
                    text-zinc-200
                  "
                >
                  {prompt}
                </button>
              ))}

            </div>

          </div>
        ))}

      </div>

      {/* System Status */}

      <div className="mt-8 border-t border-zinc-800 pt-4">

        <h3 className="text-sm text-zinc-400 mb-3">
          System Status
        </h3>

        {agents.map((agent) => (
          <div
            key={agent.title}
            className="flex items-center gap-2 mb-2 text-sm text-zinc-300"
          >
            <span className="text-green-500">
              ●
            </span>

            <span>
              {agent.title}
            </span>
          </div>
        ))}

      </div>

    </div>
  );
}